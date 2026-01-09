"""
Results page for Streamlit Business Architect Agent
Displays business plan results and provides download options
"""

import streamlit as st
import json
from datetime import datetime
from components.session_manager import SessionManager

def render_results_page():
    """Render the results display page"""
    st.header("📄 Business Plan Results")
    
    session_manager = SessionManager()
    
    # Check if there's a selected execution or current business plan
    selected_execution_id = st.session_state.get('selected_execution_id')
    current_plan = st.session_state.get('business_plan')
    
    if selected_execution_id:
        # Display specific execution results
        execution = session_manager.get_execution_by_id(selected_execution_id)
        if execution and execution.get('plan_data'):
            render_business_plan_results(execution['plan_data'], execution)
        else:
            st.error("Selected execution not found or has no results.")
            render_results_selection(session_manager)
    
    elif current_plan:
        # Display current business plan
        render_business_plan_results(current_plan)
    
    else:
        # No results to display
        render_results_selection(session_manager)

def render_results_selection(session_manager: SessionManager):
    """Render results selection interface when no specific results are loaded"""
    st.info("No business plan results to display. Select an execution from your history or generate a new plan.")
    
    # Recent successful executions
    history = session_manager.get_execution_history(limit=10)
    successful_executions = [exec for exec in history if exec.get('success', False) and exec.get('plan_data')]
    
    if successful_executions:
        st.markdown("### 📋 Recent Successful Executions")
        
        for execution in successful_executions:
            execution_id = execution.get('execution_id', 'Unknown')
            business_title = execution.get('business_title', 'Unknown Business')
            timestamp = execution.get('timestamp', 'Unknown')
            
            # Format timestamp
            try:
                if isinstance(timestamp, str):
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    formatted_time = dt.strftime("%Y-%m-%d %H:%M")
                else:
                    formatted_time = str(timestamp)
            except:
                formatted_time = str(timestamp)
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**{business_title}** - {formatted_time}")
            
            with col2:
                if st.button(f"View", key=f"select_{execution_id}"):
                    st.session_state.selected_execution_id = execution_id
                    st.rerun()
    
    # Navigation buttons
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🏠 Go to Dashboard"):
            st.session_state.current_page = 'dashboard'
            st.rerun()
    
    with col2:
        if st.button("📊 View History"):
            st.session_state.current_page = 'history'
            st.rerun()

def render_business_plan_results(plan_data: dict, execution_info: dict = None):
    """Render complete business plan results"""
    
    # Header with business idea
    render_business_idea_hero(plan_data)
    
    st.markdown("---")
    
    # Phase results in expandable sections
    render_phase_results(plan_data)
    
    st.markdown("---")
    
    # Executive summary
    render_executive_summary(plan_data)
    
    st.markdown("---")
    
    # Download options
    render_download_options(plan_data, execution_info)

def render_business_idea_hero(plan_data: dict):
    """Display business idea in a prominent hero section"""
    business_idea = plan_data.get('idea_negocio') or plan_data.get('business_idea', {})
    
    if not business_idea:
        st.warning("Business idea information not found in plan data.")
        return
    
    # Hero card styling
    st.markdown("""
        <div class="business-card">
    """, unsafe_allow_html=True)
    
    # Business title
    title = business_idea.get('titulo') or business_idea.get('title', 'Business Plan')
    st.markdown(f"# 🚀 {title}")
    
    # Description
    description = business_idea.get('descripcion') or business_idea.get('description', '')
    if description:
        st.markdown(f"**Description:** {description}")
    
    # Key metrics in columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        viability = business_idea.get('viabilidad_score', 'N/A')
        st.metric("Viability Score", f"{viability}/10" if isinstance(viability, (int, float)) else viability)
    
    with col2:
        target_market = business_idea.get('mercado_objetivo', 'Not specified')
        st.markdown(f"**Target Market:** {target_market}")
    
    with col3:
        # Additional metrics can be added here
        st.markdown("**Status:** ✅ Complete")
    
    # Why it works
    reasons = business_idea.get('por_que_funciona', [])
    if reasons:
        st.markdown("**Why This Works:**")
        for reason in reasons:
            st.markdown(f"• {reason}")
    
    st.markdown("</div>", unsafe_allow_html=True)

def render_phase_results(plan_data: dict):
    """Render phase results in expandable sections"""
    st.markdown("### 📊 Phase Breakdown")
    
    phases = [
        ('fase1', 'Phase 1: $0 → $1,000 (Capitalization)', '💰'),
        ('fase2', 'Phase 2: $1,000 → $10,000 (Systematization)', '⚙️'),
        ('fase3', 'Phase 3: $10,000 → $1,000,000 (Scaling)', '📈')
    ]
    
    for phase_key, phase_title, phase_icon in phases:
        phase_data = plan_data.get(phase_key, {})
        
        if not phase_data:
            continue
        
        with st.expander(f"{phase_icon} {phase_title}", expanded=False):
            render_single_phase(phase_data, phase_key)

def render_single_phase(phase_data: dict, phase_key: str):
    """Render a single phase's data"""
    if not phase_data or phase_data.get('error'):
        st.error(f"Phase data contains errors: {phase_data.get('error', 'Unknown error')}")
        if phase_data.get('raw'):
            st.text_area("Raw Response", phase_data['raw'], height=200)
        return
    
    # Phase 1 specific fields
    if phase_key == 'fase1':
        render_phase1_details(phase_data)
    
    # Phase 2 specific fields
    elif phase_key == 'fase2':
        render_phase2_details(phase_data)
    
    # Phase 3 specific fields
    elif phase_key == 'fase3':
        render_phase3_details(phase_data)
    
    # Raw JSON view
    with st.expander("📋 View Raw Data"):
        st.json(phase_data)

def render_phase1_details(phase_data: dict):
    """Render Phase 1 specific details"""
    col1, col2 = st.columns(2)
    
    with col1:
        # What to sell
        what_sell = phase_data.get('que_vendo', 'Not specified')
        st.markdown(f"**What to Sell:** {what_sell}")
        
        # Price
        price = phase_data.get('precio', 'Not specified')
        st.markdown(f"**Price:** {price}")
        
        # First client strategy
        first_client = phase_data.get('primer_cliente_estrategia', 'Not specified')
        st.markdown(f"**First Client Strategy:** {first_client}")
    
    with col2:
        # Free tools
        free_tools = phase_data.get('herramientas_gratis', [])
        if free_tools:
            st.markdown("**Free Tools:**")
            for tool in free_tools:
                st.markdown(f"• {tool}")
    
    # 7-day plan
    plan_7_days = phase_data.get('plan_dia_1_7', [])
    if plan_7_days:
        st.markdown("**7-Day Action Plan:**")
        for day_plan in plan_7_days:
            day = day_plan.get('dia', 'Unknown Day')
            tasks = day_plan.get('tareas', [])
            time_est = day_plan.get('tiempo_estimado', 'Unknown')
            
            st.markdown(f"**{day}** ({time_est})")
            for task in tasks:
                st.markdown(f"  • {task}")

def render_phase2_details(phase_data: dict):
    """Render Phase 2 specific details"""
    # Reinvestment strategy
    reinversion = phase_data.get('reinversion', [])
    if reinversion:
        st.markdown("**Reinvestment Strategy:**")
        for investment in reinversion:
            tool = investment.get('herramienta', 'Unknown Tool')
            cost = investment.get('costo', 'Unknown Cost')
            when = investment.get('cuando_pagar', 'Unknown Timing')
            what = investment.get('que_automatiza', 'Unknown Process')
            
            st.markdown(f"• **{tool}** - {cost}")
            st.markdown(f"  - When to pay: {when}")
            st.markdown(f"  - Automates: {what}")
    
    # Automation workflow
    workflow = phase_data.get('workflow_automatizacion', {})
    if workflow:
        st.markdown("**Automation Workflow:**")
        description = workflow.get('descripcion', '')
        if description:
            st.markdown(f"*{description}*")
        
        flow = workflow.get('flujo', [])
        if flow:
            for step in flow:
                st.markdown(f"• {step}")
        
        time_saved = workflow.get('tiempo_ahorrado', '')
        if time_saved:
            st.markdown(f"**Time Saved:** {time_saved}")
    
    # KPIs
    kpis = phase_data.get('kpis', {})
    if kpis:
        st.markdown("**Key Performance Indicators:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            clients = kpis.get('clientes_objetivo', 'N/A')
            st.metric("Target Clients", clients)
        
        with col2:
            ticket = kpis.get('ticket_promedio', 'N/A')
            st.metric("Average Ticket", ticket)
        
        with col3:
            margin = kpis.get('margen', 'N/A')
            st.metric("Margin", margin)

def render_phase3_details(phase_data: dict):
    """Render Phase 3 specific details"""
    # Traffic strategy
    traffic_strategy = phase_data.get('estrategia_trafico', {})
    if traffic_strategy:
        st.markdown("**Traffic Strategy:**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            tipo = traffic_strategy.get('tipo', 'Not specified')
            st.markdown(f"**Type:** {tipo}")
            
            channels = traffic_strategy.get('canales', [])
            if channels:
                st.markdown("**Channels:**")
                for channel in channels:
                    st.markdown(f"• {channel}")
        
        with col2:
            budget = traffic_strategy.get('presupuesto_inicial', 'Not specified')
            st.markdown(f"**Initial Budget:** {budget}")
            
            roi = traffic_strategy.get('roi_esperado', 'Not specified')
            st.markdown(f"**Expected ROI:** {roi}")
        
        details = traffic_strategy.get('detalles', '')
        if details:
            st.markdown(f"**Details:** {details}")
    
    # Bottleneck analysis
    bottleneck = phase_data.get('cuello_botella', {})
    if bottleneck:
        st.markdown("**Bottleneck Analysis:**")
        
        problem = bottleneck.get('problema', 'Not specified')
        when = bottleneck.get('cuando_aparece', 'Not specified')
        solution = bottleneck.get('solucion_anticipada', 'Not specified')
        tools = bottleneck.get('herramientas_necesarias', [])
        
        st.markdown(f"**Problem:** {problem}")
        st.markdown(f"**When it appears:** {when}")
        st.markdown(f"**Anticipated solution:** {solution}")
        
        if tools:
            st.markdown("**Required tools:**")
            for tool in tools:
                st.markdown(f"• {tool}")
    
    # Roadmap
    roadmap = phase_data.get('roadmap_100k_a_1m', [])
    if roadmap:
        st.markdown("**Scaling Roadmap ($100K → $1M):**")
        for milestone in roadmap:
            hito = milestone.get('hito', 'Unknown Milestone')
            action = milestone.get('accion', 'Unknown Action')
            st.markdown(f"• **{hito}:** {action}")

def render_executive_summary(plan_data: dict):
    """Display executive summary with highlighted insights"""
    st.markdown("### 📋 Executive Summary")
    
    synthesis = plan_data.get('resumen_ejecutivo', {})
    
    if not synthesis:
        st.info("Executive summary not available in this plan.")
        return
    
    # Main summary
    summary = synthesis.get('resumen_ejecutivo', '')
    if summary:
        st.markdown(f"**Overview:** {summary}")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        timeline = synthesis.get('timeline_total', 'Not specified')
        st.metric("Timeline", timeline)
    
    with col2:
        investment = synthesis.get('inversion_total_requerida', 'Not specified')
        st.metric("Total Investment", investment)
    
    with col3:
        probability = synthesis.get('probabilidad_exito', 'Not specified')
        st.metric("Success Probability", probability)
    
    with col4:
        # Additional metric placeholder
        st.metric("Status", "✅ Complete")
    
    # Critical warnings
    warnings = synthesis.get('advertencias_criticas', [])
    if warnings:
        st.markdown("**⚠️ Critical Warnings:**")
        for warning in warnings:
            st.warning(warning)

def render_download_options(plan_data: dict, execution_info: dict = None):
    """Provide download options for the business plan"""
    st.markdown("### 📥 Download Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # JSON download
        json_data = json.dumps(plan_data, indent=2, ensure_ascii=False)
        
        filename = "business_plan"
        if execution_info:
            timestamp = execution_info.get('timestamp', '')
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    filename = f"business_plan_{dt.strftime('%Y%m%d_%H%M%S')}"
                except:
                    pass
        
        st.download_button(
            "📄 Download JSON",
            data=json_data,
            file_name=f"{filename}.json",
            mime="application/json"
        )
    
    with col2:
        # Formatted text download
        formatted_text = format_plan_as_text(plan_data)
        
        st.download_button(
            "📝 Download Text",
            data=formatted_text,
            file_name=f"{filename}.txt",
            mime="text/plain"
        )
    
    with col3:
        # Copy to clipboard (placeholder)
        if st.button("📋 Copy Summary"):
            summary = plan_data.get('resumen_ejecutivo', {}).get('resumen_ejecutivo', 'No summary available')
            st.code(summary)
            st.success("Summary copied to display!")

def format_plan_as_text(plan_data: dict) -> str:
    """Format business plan data as readable text"""
    lines = []
    lines.append("BUSINESS PLAN REPORT")
    lines.append("=" * 50)
    lines.append("")
    
    # Business idea
    business_idea = plan_data.get('idea_negocio') or plan_data.get('business_idea', {})
    if business_idea:
        title = business_idea.get('titulo') or business_idea.get('title', 'Untitled Business')
        lines.append(f"BUSINESS: {title}")
        
        description = business_idea.get('descripcion') or business_idea.get('description', '')
        if description:
            lines.append(f"DESCRIPTION: {description}")
        
        lines.append("")
    
    # Phases
    phases = [
        ('fase1', 'PHASE 1: $0 → $1,000'),
        ('fase2', 'PHASE 2: $1,000 → $10,000'),
        ('fase3', 'PHASE 3: $10,000 → $1,000,000')
    ]
    
    for phase_key, phase_title in phases:
        phase_data = plan_data.get(phase_key, {})
        if phase_data and not phase_data.get('error'):
            lines.append(phase_title)
            lines.append("-" * len(phase_title))
            lines.append(json.dumps(phase_data, indent=2, ensure_ascii=False))
            lines.append("")
    
    # Executive summary
    synthesis = plan_data.get('resumen_ejecutivo', {})
    if synthesis:
        lines.append("EXECUTIVE SUMMARY")
        lines.append("-" * 17)
        lines.append(json.dumps(synthesis, indent=2, ensure_ascii=False))
    
    return "\n".join(lines)