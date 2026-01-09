"""
Dashboard page for Streamlit Business Architect Agent
Main interface for business plan generation
"""

import streamlit as st
from datetime import datetime
from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from components.session_manager import SessionManager
from components.config_manager import ConfigManager
from agent_wrapper import AgentExecutor

def render_dashboard_page():
    """Render the main dashboard page"""
    st.header("🏠 Dashboard")
    st.markdown("Welcome to the Business Architect Agent. Generate comprehensive business plans with AI assistance.")
    
    # Quick status overview
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        api_status = "✅ Ready" if st.session_state.get('api_key') else "❌ Not Set"
        st.metric("API Status", api_status)
    
    with col2:
        agent_status = "⏳ Running" if st.session_state.get('agent_running', False) else "✅ Ready"
        st.metric("Agent Status", agent_status)
    
    with col3:
        history_count = len(st.session_state.get('execution_history', []))
        st.metric("Total Executions", history_count)
    
    with col4:
        has_plan = "✅ Available" if st.session_state.get('business_plan') else "❌ None"
        st.metric("Current Plan", has_plan)
    
    st.markdown("---")
    
    # Auto-refresh when agent is running
    if st.session_state.get('agent_running', False):
        # Check if agent executor exists and is actually running
        if 'agent_executor' in st.session_state:
            executor = st.session_state.agent_executor
            if not executor.is_running():
                # Agent finished - get results
                if executor.get_error():
                    st.error(f"Agent failed: {executor.get_error()}")
                elif executor.get_result():
                    st.success("Business plan generation completed!")
                    st.session_state.business_plan = executor.get_result()
        
        # Trigger automatic refresh every 2 seconds
        import time
        time.sleep(2)
        st.rerun()
    
    # Main action area
    if not st.session_state.get('api_key'):
        st.warning("⚠️ Please configure your OpenAI API key in the Configuration page before generating business plans.")
        if st.button("Go to Configuration", type="primary"):
            st.session_state.current_page = 'configuration'
            st.rerun()
    
    elif st.session_state.get('agent_running', False):
        # Show progress if agent is running
        render_agent_progress()
    
    else:
        # Show generation interface
        render_generation_interface()
    
    # Recent executions preview
    render_recent_executions_preview()

def render_agent_progress():
    """Render agent execution progress with real-time updates"""
    st.markdown("### 🔄 Agent Execution in Progress")
    
    current_phase = st.session_state.get('current_phase', 'Unknown')
    st.info(f"Current Phase: **{current_phase}**")
    
    # Calculate progress based on completed phases
    phase_progress = st.session_state.get('phase_progress', {})
    total_phases = 6  # initialization, generate_idea, phase1, phase2, phase3, synthesize
    completed_phases = sum(1 for p in phase_progress.values() if p.get('status') == 'complete')
    progress_value = min(completed_phases / total_phases, 1.0)
    
    # Show progress bar with dynamic value
    st.progress(progress_value, text=f"Processing {current_phase}... ({int(progress_value * 100)}%)")
    
    # Phase progress details
    if phase_progress:
        st.markdown("#### Phase Details")
        for phase, details in phase_progress.items():
            status = details.get('status', 'unknown')
            timestamp = details.get('timestamp', 'Unknown')
            
            status_icon = {
                'complete': '✅',
                'started': '⏳',
                'running': '⏳',
                'error': '❌',
                'pending': '⏸️'
            }.get(status, '❓')
            
            st.markdown(f"**{phase}** {status_icon} - {timestamp}")
    
    # Cancel button
    if st.button("Cancel Execution", type="secondary"):
        # Get session manager and request cancellation
        session_manager = SessionManager()
        session_manager.request_agent_cancellation()
        
        # Notify agent executor
        if 'agent_executor' in st.session_state:
            st.session_state.agent_executor.cancel()
        
        st.warning("Cancellation requested. Agent will stop after current phase...")
        st.rerun()

def render_generation_interface():
    """Render business plan generation interface"""
    st.markdown("### 🚀 Generate New Business Plan")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        Click the button below to start generating a comprehensive business plan. 
        The AI agent will create a complete plan with three phases:
        
        - **Phase 1**: $0 to $1,000 (Capitalization)
        - **Phase 2**: $1,000 to $10,000 (Systematization) 
        - **Phase 3**: $10,000 to $1,000,000 (Scaling)
        """)
        
        if st.button("🚀 Generate Business Plan", type="primary", use_container_width=True):
            # Validate configuration
            validation = validate_generation_requirements()
            
            if validation['valid']:
                start_business_plan_generation()
            else:
                for error in validation['errors']:
                    st.error(error)
    
    with col2:
        st.markdown("#### Configuration Summary")
        
        api_config = st.session_state.get('api_config', {})
        
        config_summary = {
            'Model': api_config.get('model', 'Not Set'),
            'Temperature': api_config.get('temperature', 'Not Set'),
            'Max Tokens': api_config.get('max_tokens', 'Not Set')
        }
        
        for key, value in config_summary.items():
            st.markdown(f"**{key}:** {value}")
        
        if st.button("⚙️ Modify Settings"):
            st.session_state.current_page = 'configuration'
            st.rerun()

def validate_generation_requirements() -> Dict[str, Any]:
    """Validate requirements for business plan generation"""
    validation = {
        'valid': True,
        'errors': []
    }
    
    # Check API key
    api_key = st.session_state.get('api_key', '') or st.session_state.get('api_config', {}).get('openai_api_key', '')
    if not api_key:
        validation['valid'] = False
        validation['errors'].append("OpenAI API key is required")
    
    # Check if agent is already running
    if st.session_state.get('agent_running', False):
        validation['valid'] = False
        validation['errors'].append("Agent is already running")
    
    return validation

def start_business_plan_generation():
    """Start the business plan generation process with real agent integration"""
    
    # Get managers
    session_manager = SessionManager()
    config_manager = ConfigManager()
    
    # Get agent config
    agent_config = config_manager.get_agent_constructor_config()
    
    # Create agent executor if not exists
    if 'agent_executor' not in st.session_state:
        st.session_state.agent_executor = AgentExecutor(session_manager)
    
    # Start async execution
    st.session_state.agent_executor.execute_agent_async(agent_config)
    
    st.success("🚀 Business plan generation started!")
    st.info("Agent is now running in the background. Progress will update automatically.")
    
    # Trigger rerun to show progress
    st.rerun()

def render_recent_executions_preview():
    """Render a preview of recent executions"""
    st.markdown("---")
    st.markdown("### 📊 Recent Executions")
    
    execution_history = st.session_state.get('execution_history', [])
    
    if not execution_history:
        st.info("No executions yet. Generate your first business plan above!")
        return
    
    # Show last 3 executions
    recent_executions = execution_history[-3:]
    
    for execution in reversed(recent_executions):
        execution_id = execution.get('execution_id', 'Unknown')
        timestamp = execution.get('timestamp', 'Unknown')
        success = execution.get('success', False)
        business_title = execution.get('business_title', 'Unknown Business')
        execution_time = execution.get('execution_time', 0)
        
        status_icon = "✅" if success else "❌"
        
        with st.expander(f"{status_icon} {business_title} - {timestamp[:19]}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Status:** {'Success' if success else 'Failed'}")
                st.markdown(f"**Duration:** {execution_time:.1f}s")
            
            with col2:
                st.markdown(f"**ID:** {execution_id[:8]}...")
                st.markdown(f"**Title:** {business_title}")
            
            with col3:
                if st.button(f"View Details", key=f"view_{execution_id}"):
                    st.session_state.selected_execution_id = execution_id
                    st.session_state.current_page = 'results'
                    st.rerun()
    
    if len(execution_history) > 3:
        if st.button("View All Executions"):
            st.session_state.current_page = 'history'
            st.rerun()