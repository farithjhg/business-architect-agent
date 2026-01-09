"""
Streamlit UI Interface for Business Architect Agent
Main application entry point with routing and session management
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime
import json
import os

# Add project to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / 'src'))

# Import components
from components.session_manager import SessionManager
from components.config_manager import ConfigManager
from pages import dashboard, configuration, history, results

# Configure Streamlit page settings
st.set_page_config(
    page_title="Business Architect Agent - Streamlit UI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo/help',
        'Report a bug': 'https://github.com/your-repo/issues',
        'About': "Business Architect Agent - AI-powered business plan generation"
    }
)

# Custom CSS for consistent styling and branding
st.markdown("""
    <style>
    /* Main application styling */
    .main {
        padding: 1rem 2rem;
    }
    
    /* Button styling */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        font-size: 16px;
        font-weight: 600;
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        opacity: 0.9;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Card styling */
    .business-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .progress-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin-bottom: 1rem;
    }
    
    .error-card {
        background: #fff5f5;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #dc3545;
        margin-bottom: 1rem;
    }
    
    /* Navigation styling */
    .nav-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    /* Status indicators */
    .status-success {
        color: #28a745;
        font-weight: bold;
    }
    
    .status-error {
        color: #dc3545;
        font-weight: bold;
    }
    
    .status-warning {
        color: #ffc107;
        font-weight: bold;
    }
    
    /* Loading animations */
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    
    .loading-indicator {
        animation: pulse 2s infinite;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .main {
            padding: 0.5rem 1rem;
        }
        
        .stButton > button {
            font-size: 14px;
            padding: 0.5rem 1rem;
        }
    }
    </style>
""", unsafe_allow_html=True)

class StreamlitBusinessArchitectApp:
    """Main application controller for the Streamlit Business Architect interface"""
    
    def __init__(self):
        self.session_manager = SessionManager()
        self.config_manager = ConfigManager()
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state management system"""
        # Core application state
        if 'app_initialized' not in st.session_state:
            st.session_state.app_initialized = True
            st.session_state.current_page = 'dashboard'
            
        # Agent execution state
        if 'agent_running' not in st.session_state:
            st.session_state.agent_running = False
            st.session_state.current_phase = None
            st.session_state.phase_progress = {}
            
        # Business plan data
        if 'business_plan' not in st.session_state:
            st.session_state.business_plan = None
            st.session_state.execution_history = []
            
        # Configuration state
        if 'api_key' not in st.session_state:
            st.session_state.api_key = ""
            st.session_state.model_config = {
                'model': 'gpt-4-turbo-preview',
                'temperature': 0.7,
                'max_tokens': 4000
            }
            
        # UI state
        if 'show_debug' not in st.session_state:
            st.session_state.show_debug = False
            st.session_state.theme = 'default'
            
        # Error handling state
        if 'last_error' not in st.session_state:
            st.session_state.last_error = None
            st.session_state.error_count = 0
    
    def render_sidebar(self):
        """Create navigation and configuration sidebar"""
        with st.sidebar:
            # Application header
            st.markdown("""
                <div class="nav-header">
                    <h2>🤖 Business Architect</h2>
                    <p>AI-Powered Business Planning</p>
                </div>
            """, unsafe_allow_html=True)
            
            # Navigation menu
            st.markdown("### 📋 Navigation")
            
            pages = {
                'dashboard': '🏠 Dashboard',
                'configuration': '⚙️ Configuration', 
                'history': '📊 History',
                'results': '📄 Results'
            }
            
            for page_key, page_label in pages.items():
                if st.button(page_label, key=f"nav_{page_key}"):
                    st.session_state.current_page = page_key
                    st.rerun()
            
            st.markdown("---")
            
            # Quick status indicators
            st.markdown("### 📊 Status")
            
            # API Key status
            api_key_status = "✅ Connected" if st.session_state.api_key else "❌ Not Set"
            st.markdown(f"**API Key:** {api_key_status}")
            
            # Agent status
            if st.session_state.agent_running:
                st.markdown("**Agent:** <span class='status-warning'>⏳ Running</span>", unsafe_allow_html=True)
                if st.session_state.current_phase:
                    st.markdown(f"**Phase:** {st.session_state.current_phase}")
            else:
                st.markdown("**Agent:** <span class='status-success'>✅ Ready</span>", unsafe_allow_html=True)
            
            # Last execution
            if st.session_state.execution_history:
                last_exec = st.session_state.execution_history[-1]
                exec_time = last_exec.get('timestamp', 'Unknown')
                st.markdown(f"**Last Run:** {exec_time}")
            
            st.markdown("---")
            
            # Debug options
            if st.checkbox("🔧 Debug Mode", value=st.session_state.show_debug):
                st.session_state.show_debug = True
                st.json({
                    "current_page": st.session_state.current_page,
                    "agent_running": st.session_state.agent_running,
                    "has_business_plan": st.session_state.business_plan is not None,
                    "execution_count": len(st.session_state.execution_history)
                })
            else:
                st.session_state.show_debug = False
    
    def handle_page_routing(self):
        """Manage multi-page navigation and routing"""
        current_page = st.session_state.get('current_page', 'dashboard')
        
        # Page routing
        if current_page == 'dashboard':
            dashboard.render_dashboard_page()
        elif current_page == 'configuration':
            configuration.render_configuration_page()
        elif current_page == 'history':
            history.render_history_page()
        elif current_page == 'results':
            results.render_results_page()
        else:
            # Fallback to dashboard
            st.session_state.current_page = 'dashboard'
            dashboard.render_dashboard_page()
    
    def render_header(self):
        """Render main application header"""
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.title("🤖 Business Architect Agent")
            st.markdown("**Streamlit UI Interface** - Generate comprehensive business plans with AI")
        
        with col2:
            # Quick action buttons
            if not st.session_state.agent_running:
                if st.button("🚀 Quick Start", type="primary"):
                    if st.session_state.api_key:
                        st.session_state.current_page = 'dashboard'
                        st.rerun()
                    else:
                        st.error("Please configure your API key first!")
                        st.session_state.current_page = 'configuration'
                        st.rerun()
        
        with col3:
            # Status indicator
            if st.session_state.agent_running:
                st.markdown("""
                    <div class="loading-indicator">
                        <span style="color: #ffc107; font-size: 1.2em;">⏳ Agent Running...</span>
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                    <span style="color: #28a745; font-size: 1.2em;">✅ Ready</span>
                """, unsafe_allow_html=True)
    
    def run(self):
        """Main application entry point"""
        try:
            # Render main components
            self.render_header()
            self.render_sidebar()
            
            # Handle page routing
            self.handle_page_routing()
            
            # Footer
            st.markdown("---")
            st.markdown("""
                <div style='text-align: center; color: #666; padding: 20px;'>
                    <strong>Business Architect Agent</strong> | Powered by LangGraph & OpenAI | 
                    Built with Streamlit
                </div>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            st.error(f"Application error: {str(e)}")
            if st.session_state.show_debug:
                st.exception(e)

def main():
    """Application entry point"""
    app = StreamlitBusinessArchitectApp()
    app.run()

if __name__ == "__main__":
    main()