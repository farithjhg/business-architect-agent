# LangGraph Agentic AI - Business Architect Agent
# Requisitos: pip install langgraph langchain-openai langchain-core

from typing import TypedDict, Annotated, Sequence, Optional
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
import operator
import json
import os
from dotenv import load_dotenv
import logging
import ssl
import httpx

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('business_architect_agent.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
# ============================================================================
# 1. DEFINICION DEL ESTADO DEL AGENTE
# ============================================================================

class AgentState(TypedDict):
    """Estado compartido entre todos los nodos del agente"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    current_phase: str
    business_idea: dict
    phase1_plan: dict
    phase2_plan: dict
    phase3_plan: dict
    analysis_complete: bool
    final_output: dict


# ============================================================================
# 2. CONFIGURACION DEL LLM
# ============================================================================

# LLM will be configured per-instance in BusinessArchitectAgent class
# This allows for flexible configuration from UI or CLI


# ============================================================================
# 3. PROMPTS DEL SISTEMA PARA CADA NODO
# ============================================================================

SYSTEM_PROMPT_BASE = """Eres un Arquitecto de Negocios Digitales experto en 'Bootstrapping' y Automatizacion con IA.

RESTRICCIONES CRITICAS:
- Inicio en $0 (Modo Supervivencia)
- Estrategias Faceless (sin mostrar cara)
- Especificar herramientas gratuitas vs premium con timing exacto de upgrade
"""

BUSINESS_IDEA_PROMPT = """Analiza el mercado actual y genera LA MEJOR idea de negocio que cumpla:

1. Puede iniciarse con $0
2. Puede operarse de forma anonima/faceless
3. Tiene alta demanda en 2024-2025
4. Permite automatizacion con IA
5. Escala a $1M con un solo operador

Responde en JSON:
{{
    "titulo": "Nombre del negocio",
    "descripcion": "Que es y como funciona (2-3 lineas)",
    "por_que_funciona": ["razon 1", "razon 2", "razon 3"],
    "mercado_objetivo": "Descripcion del cliente ideal",
    "viabilidad_score": 9
}}"""

PHASE1_PROMPT = """Disena FASE 1: $0 a $1,000 (Capitalizacion).

Para la idea de negocio: {business_idea}

Crea un plan ULTRA ESPECIFICO para los primeros 7 dias.

Responde en JSON:
{{
    "que_vendo": "Descripcion exacta del producto/servicio",
    "precio": "$X por Y",
    "plan_dia_1_7": [
        {{
            "dia": "Dia 1",
            "tareas": ["Tarea especifica 1", "Tarea especifica 2"],
            "tiempo_estimado": "X horas"
        }}
    ],
    "herramientas_gratis": ["Herramienta 1", "Herramienta 2"],
    "primer_cliente_estrategia": "Como conseguir el primer cliente en 48h"
}}"""

PHASE2_PROMPT = """Disena FASE 2: $1,000 a $10,000 (Sistematizacion).

Idea de negocio: {business_idea}
Capital disponible: $1,000

Enfoque: AUTOMATIZACION con workflows de IA.

Responde en JSON:
{{
    "reinversion": [
        {{
            "herramienta": "Nombre exacto",
            "costo": "$X/mes",
            "cuando_pagar": "Trigger especifico (ej: despues de 5 clientes)",
            "que_automatiza": "Proceso especifico"
        }}
    ],
    "workflow_automatizacion": {{
        "descripcion": "Vision general del sistema",
        "flujo": [
            "Herramienta A captura leads",
            "Zapier/Make envia a OpenAI API",
            "OpenAI procesa y responde",
            "Gmail/Slack notifica"
        ],
        "tiempo_ahorrado": "X horas/semana"
    }},
    "kpis": {{
        "clientes_objetivo": 50,
        "ticket_promedio": "$200",
        "margen": "80%"
    }}
}}"""

PHASE3_PROMPT = """Disena FASE 3: $10,000 a $1,000,000 (Escalado).

Contexto completo:
- Idea: {business_idea}
- Fase 1 completada: {phase1}
- Fase 2 completada: {phase2}

Enfoque: ESCALAR sin perder control como solopreneur.

Responde en JSON:
{{
    "estrategia_trafico": {{
        "tipo": "Organico / Pagado / Hibrido",
        "canales": ["Canal 1", "Canal 2"],
        "presupuesto_inicial": "$X",
        "roi_esperado": "X:1",
        "detalles": "Estrategia especifica"
    }},
    "cuello_botella": {{
        "problema": "El problema exacto que impedira llegar a $1M",
        "cuando_aparece": "En que punto ($X o X clientes)",
        "solucion_anticipada": "Que hacer ANTES de que ocurra",
        "herramientas_necesarias": ["Tool 1", "Tool 2"]
    }},
    "roadmap_100k_a_1m": [
        {{
            "hito": "$100K",
            "accion": "Contratar VA para X"
        }},
        {{
            "hito": "$500K",
            "accion": "Implementar sistema Y"
        }}
    ]
}}"""

SYNTHESIS_PROMPT = """Sintetiza TODO el plan en un documento ejecutivo coherente.

Datos disponibles:
- Idea: {business_idea}
- Fase 1: {phase1}
- Fase 2: {phase2}
- Fase 3: {phase3}

Genera un resumen ejecutivo que conecte todas las fases de forma logica.
Incluye timeline estimado y advertencias criticas.

Responde en JSON:
{{
    "resumen_ejecutivo": "Parrafo convincente del plan completo",
    "timeline_total": "X meses desde $0 a $1M",
    "inversion_total_requerida": "$X",
    "advertencias_criticas": ["Advertencia 1", "Advertencia 2"],
    "probabilidad_exito": "X% con ejecucion perfecta"
}}"""


# ============================================================================
# 3.5. BUSINESS ARCHITECT AGENT CLASS
# ============================================================================

class BusinessArchitectAgent:
    """Business Architect Agent with configurable parameters and progress tracking"""
    
    def __init__(self,
                 api_key: str,
                 model: str = "gpt-4-turbo-preview",
                 temperature: float = 0.7,
                 max_tokens: int = 4000,
                 timeout: int = 300,
                 enable_ssl_verification: bool = True,
                 progress_callback: Optional[callable] = None):
        """
        Initialize Business Architect Agent
        
        Args:
            api_key: OpenAI API key
            model: Model name (default: gpt-4-turbo-preview)
            temperature: Temperature for generation (default: 0.7)
            max_tokens: Maximum tokens per response (default: 4000)
            timeout: Request timeout in seconds (default: 300)
            enable_ssl_verification: Enable SSL certificate verification (default: True)
            progress_callback: Optional callback for progress updates
                             Signature: callback(phase: str, status: str, metadata: dict)
        """
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout
        self.enable_ssl_verification = enable_ssl_verification
        self.progress_callback = progress_callback
        self.cancellation_requested = False
        
        # Configure OpenAI API key
        os.environ["OPENAI_API_KEY"] = self.api_key
        
        # Create HTTP client with SSL configuration
        http_client = httpx.Client(
            verify=self.enable_ssl_verification,
            timeout=self.timeout
        )
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model=self.model,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            http_client=http_client
        )
        
        logger.info(f"BusinessArchitectAgent initialized with model={model}, ssl={enable_ssl_verification}")
    
    def _emit_progress(self, phase: str, status: str, metadata: dict = None):
        """Emit progress update via callback if available"""
        if self.progress_callback:
            try:
                self.progress_callback(phase, status, metadata or {})
            except Exception as e:
                logger.error(f"Error in progress callback: {e}")
    
    def _check_cancellation(self):
        """Check if cancellation has been requested"""
        if self.cancellation_requested:
            raise Exception("Agent execution cancelled by user")
    
    def request_cancellation(self):
        """Request cancellation of agent execution"""
        self.cancellation_requested = True
        logger.info("Agent cancellation requested")
    
    def _generate_business_idea(self, state: AgentState) -> AgentState:
        """Node 1: Business Idea Generator"""
        self._check_cancellation()
        self._emit_progress("generate_idea", "started", {})
        logger.info("[NODE 1] Analyzing market and generating optimal idea...")
        
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_BASE),
            HumanMessage(content=BUSINESS_IDEA_PROMPT)
        ]
        
        try:
            response = self.llm.invoke(messages)
            business_idea = json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse business idea JSON: {e}")
            business_idea = {
                "titulo": "Agencia de Automatizacion con IA",
                "descripcion": response.content[:200] if response else "Error generating idea"
            }
        except Exception as e:
            logger.error(f"Error generating business idea: {e}")
            self._emit_progress("generate_idea", "error", {"error": str(e)})
            raise
        
        state["business_idea"] = business_idea
        state["current_phase"] = "idea_generated"
        state["messages"].append(response)
        
        logger.info(f"[OK] Idea generated: {business_idea.get('titulo', 'N/A')}")
        self._emit_progress("generate_idea", "complete", {"business_title": business_idea.get('titulo', 'N/A')})
        return state
    
    def _design_phase1(self, state: AgentState) -> AgentState:
        """Node 2: Phase 1 Designer (Capitalization)"""
        self._check_cancellation()
        self._emit_progress("design_phase1", "started", {})
        logger.info("[NODE 2] Designing Phase 1 ($0 -> $1K)...")
        
        business_idea_str = json.dumps(state["business_idea"], ensure_ascii=False)
        
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_BASE),
            HumanMessage(content=PHASE1_PROMPT.format(business_idea=business_idea_str))
        ]
        
        try:
            response = self.llm.invoke(messages)
            phase1_plan = json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse phase1 JSON: {e}")
            phase1_plan = {"error": "Failed to parse", "raw": response.content[:300]}
        except Exception as e:
            logger.error(f"Error designing phase1: {e}")
            self._emit_progress("design_phase1", "error", {"error": str(e)})
            raise
        
        state["phase1_plan"] = phase1_plan
        state["current_phase"] = "phase1_designed"
        state["messages"].append(response)
        
        logger.info("[OK] Phase 1 designed")
        self._emit_progress("design_phase1", "complete", {})
        return state
    
    def _design_phase2(self, state: AgentState) -> AgentState:
        """Node 3: Phase 2 Designer (Systematization)"""
        self._check_cancellation()
        self._emit_progress("design_phase2", "started", {})
        logger.info("[NODE 3] Designing Phase 2 ($1K -> $10K)...")
        
        business_idea_str = json.dumps(state["business_idea"], ensure_ascii=False)
        
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_BASE),
            HumanMessage(content=PHASE2_PROMPT.format(business_idea=business_idea_str))
        ]
        
        try:
            response = self.llm.invoke(messages)
            phase2_plan = json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse phase2 JSON: {e}")
            phase2_plan = {"error": "Failed to parse", "raw": response.content[:300]}
        except Exception as e:
            logger.error(f"Error designing phase2: {e}")
            self._emit_progress("design_phase2", "error", {"error": str(e)})
            raise
        
        state["phase2_plan"] = phase2_plan
        state["current_phase"] = "phase2_designed"
        state["messages"].append(response)
        
        logger.info("[OK] Phase 2 designed")
        self._emit_progress("design_phase2", "complete", {})
        return state
    
    def _design_phase3(self, state: AgentState) -> AgentState:
        """Node 4: Phase 3 Designer (Scaling)"""
        self._check_cancellation()
        self._emit_progress("design_phase3", "started", {})
        logger.info("[NODE 4] Designing Phase 3 ($10K -> $1M)...")
        
        business_idea_str = json.dumps(state["business_idea"], ensure_ascii=False)
        phase1_str = json.dumps(state["phase1_plan"], ensure_ascii=False)
        phase2_str = json.dumps(state["phase2_plan"], ensure_ascii=False)
        
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_BASE),
            HumanMessage(content=PHASE3_PROMPT.format(
                business_idea=business_idea_str,
                phase1=phase1_str,
                phase2=phase2_str
            ))
        ]
        
        try:
            response = self.llm.invoke(messages)
            phase3_plan = json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse phase3 JSON: {e}")
            phase3_plan = {"error": "Failed to parse", "raw": response.content[:300]}
        except Exception as e:
            logger.error(f"Error designing phase3: {e}")
            self._emit_progress("design_phase3", "error", {"error": str(e)})
            raise
        
        state["phase3_plan"] = phase3_plan
        state["current_phase"] = "phase3_designed"
        state["messages"].append(response)
        
        logger.info("[OK] Phase 3 designed")
        self._emit_progress("design_phase3", "complete", {})
        return state
    
    def _synthesize_final_plan(self, state: AgentState) -> AgentState:
        """Node 5: Final Plan Synthesizer"""
        self._check_cancellation()
        self._emit_progress("synthesize", "started", {})
        logger.info("[NODE 5] Sintetizando plan completo...")
        
        messages = [
            SystemMessage(content=SYSTEM_PROMPT_BASE),
            HumanMessage(content=SYNTHESIS_PROMPT.format(
                business_idea=json.dumps(state["business_idea"], ensure_ascii=False),
                phase1=json.dumps(state["phase1_plan"], ensure_ascii=False),
                phase2=json.dumps(state["phase2_plan"], ensure_ascii=False),
                phase3=json.dumps(state["phase3_plan"], ensure_ascii=False)
            ))
        ]
        
        try:
            response = self.llm.invoke(messages)
            synthesis = json.loads(response.content)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse synthesis JSON: {e}")
            synthesis = {"resumen": response.content[:500] if response else "Error in synthesis"}
        except Exception as e:
            logger.error(f"Error synthesizing plan: {e}")
            self._emit_progress("synthesize", "error", {"error": str(e)})
            raise
        
        state["final_output"] = {
            "idea_negocio": state["business_idea"],
            "fase1": state["phase1_plan"],
            "fase2": state["phase2_plan"],
            "fase3": state["phase3_plan"],
            "resumen_ejecutivo": synthesis
        }
        
        state["analysis_complete"] = True
        state["current_phase"] = "complete"
        
        logger.info("[OK] Complete plan generated")
        self._emit_progress("synthesize", "complete", {})
        return state
    
    def _create_agent_graph(self):
        """Create the LangGraph agent workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes with instance methods
        workflow.add_node("generate_idea", self._generate_business_idea)
        workflow.add_node("design_phase1", self._design_phase1)
        workflow.add_node("design_phase2", self._design_phase2)
        workflow.add_node("design_phase3", self._design_phase3)
        workflow.add_node("synthesize", self._synthesize_final_plan)
        
        # Define workflow edges
        workflow.set_entry_point("generate_idea")
        workflow.add_edge("generate_idea", "design_phase1")
        workflow.add_edge("design_phase1", "design_phase2")
        workflow.add_edge("design_phase2", "design_phase3")
        workflow.add_edge("design_phase3", "synthesize")
        workflow.add_edge("synthesize", END)
        
        return workflow.compile()
    
    def run(self) -> dict:
        """
        Execute the business architect agent workflow
        
        Returns:
            dict: Complete business plan with all phases
        """
        logger.info("="*70)
        logger.info("STARTING BUSINESS ARCHITECT AGENT")
        logger.info("="*70)
        
        self._emit_progress("initialization", "started", {})
        
        # Create agent graph
        agent = self._create_agent_graph()
        
        # Initial state
        initial_state = {
            "messages": [],
            "current_phase": "start",
            "business_idea": {},
            "phase1_plan": {},
            "phase2_plan": {},
            "phase3_plan": {},
            "analysis_complete": False,
            "final_output": {}
        }
        
        try:
            # Execute workflow
            final_state = agent.invoke(initial_state)
            
            logger.info("\n" + "="*70)
            logger.info("PROCESS COMPLETE")
            logger.info("="*70)
            
            output = final_state["final_output"]
            
            return output
            
        except Exception as e:
            logger.error(f"Error executing agent: {e}")
            self._emit_progress("error", "failed", {"error": str(e)})
            raise


# ============================================================================
# 4. LEGACY SUPPORT - CLI EXECUTION
# ============================================================================
# Old module-level functions removed - now part of BusinessArchitectAgent class
# For backward compatibility, CLI execution uses the class below


# ============================================================================
# 5. CLI EXECUTION FUNCTION
# ============================================================================

def run_bootstrap_agent():
    """Execute agent from CLI using environment variables for configuration"""
    
    # Get configuration from environment variables
    api_key = os.getenv("OPENAI_API_KEY", "")
    
    if not api_key:
        logger.error("ERROR: OPENAI_API_KEY environment variable not set")
        print("ERROR: Please set OPENAI_API_KEY environment variable before running")
        return None
    
    # Get optional configuration from environment or use defaults
    model = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    max_tokens = int(os.getenv("OPENAI_MAX_TOKENS", "4000"))
    timeout = int(os.getenv("OPENAI_TIMEOUT", "300"))
    enable_ssl = os.getenv("ENABLE_SSL_VERIFICATION", "true").lower() == "true"
    
    # Create and run agent
    agent = BusinessArchitectAgent(
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout,
        enable_ssl_verification=enable_ssl
    )
    
    try:
        output = agent.run()
        
        # Save to file
        print("\nFINAL RESULT:\n")
        print(json.dumps(output, indent=2, ensure_ascii=False))
        
        with open("business_plan_output.json", "w", encoding="utf-8") as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        print("\nPlan saved to: business_plan_output.json")
        
        return output
        
    except Exception as e:
        logger.exception(f"Error executing bootstrap agent: {e}")
        print(f"\nERROR: {e}")
        return None


# ============================================================================
# 7. PUNTO DE ENTRADA
# ============================================================================

if __name__ == "__main__":
    # IMPORTANTE: Configurar tu OpenAI API Key antes de ejecutar
    # os.environ["OPENAI_API_KEY"] = "sk-..."
    
    try:
        result = run_bootstrap_agent()
    except Exception as e:
        logger.exception(f"Error executing bootstrap agent: {e}")