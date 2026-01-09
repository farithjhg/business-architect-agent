"""
History page for Streamlit Business Architect Agent
Displays execution history and session management
"""

import streamlit as st
from datetime import datetime
from components.session_manager import SessionManager

def render_history_page():
    """Render the execution history page"""
    st.header("📊 Execution History")
    st.markdown("View and manage your business plan generation history.")
    
    session_manager = SessionManager()
    
    # Session statistics
    render_session_statistics(session_manager)
    
    st.markdown("---")
    
    # History controls
    render_history_controls(session_manager)
    
    st.markdown("---")
    
    # Execution history list
    render_execution_history(session_manager)

def render_session_statistics(session_manager: SessionManager):
    """Render session statistics overview"""
    st.markdown("### 📈 Session Statistics")
    
    stats = session_manager.get_session_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Executions", stats['total_executions'])
    
    with col2:
        st.metric("Successful", stats['successful_executions'])
    
    with col3:
        st.metric("Failed", stats['failed_executions'])
    
    with col4:
        success_rate = stats['success_rate'] * 100 if stats['success_rate'] else 0
        st.metric("Success Rate", f"{success_rate:.1f}%")
    
    # Additional statistics
    if stats['total_executions'] > 0:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_time = stats['total_execution_time']
            st.metric("Total Time", f"{total_time:.1f}s")
        
        with col2:
            avg_time = stats['average_execution_time']
            st.metric("Average Time", f"{avg_time:.1f}s")
        
        with col3:
            error_count = stats['error_count']
            st.metric("Total Errors", error_count)

def render_history_controls(session_manager: SessionManager):
    """Render history management controls"""
    st.markdown("### 🛠️ History Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh History"):
            st.rerun()
    
    with col2:
        if st.button("📤 Export History"):
            export_history(session_manager)
    
    with col3:
        if st.button("🗑️ Clear History", type="secondary"):
            show_clear_history_confirmation(session_manager)

def render_execution_history(session_manager: SessionManager):
    """Render the list of execution history"""
    st.markdown("### 📋 Execution History")
    
    execution_history = session_manager.get_execution_history()
    
    if not execution_history:
        st.info("No execution history found. Generate your first business plan to see it here!")
        return
    
    # Pagination
    ui_config = st.session_state.get('ui_config', {})
    results_per_page = ui_config.get('results_per_page', 10)
    
    total_pages = (len(execution_history) + results_per_page - 1) // results_per_page
    
    if total_pages > 1:
        page = st.selectbox(
            "Page",
            range(1, total_pages + 1),
            format_func=lambda x: f"Page {x} of {total_pages}"
        )
        
        start_idx = (page - 1) * results_per_page
        end_idx = start_idx + results_per_page
        page_executions = execution_history[start_idx:end_idx]
    else:
        page_executions = execution_history
    
    # Display executions
    for execution in page_executions:
        render_execution_item(execution, session_manager)

def render_execution_item(execution: dict, session_manager: SessionManager):
    """Render a single execution history item"""
    execution_id = execution.get('execution_id', 'Unknown')
    timestamp = execution.get('timestamp', 'Unknown')
    success = execution.get('success', False)
    business_title = execution.get('business_title', 'Unknown Business')
    execution_time = execution.get('execution_time', 0)
    error = execution.get('error')
    
    # Status styling
    status_icon = "✅" if success else "❌"
    status_color = "success" if success else "error"
    
    # Format timestamp
    try:
        if isinstance(timestamp, str):
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
        else:
            formatted_time = str(timestamp)
    except:
        formatted_time = str(timestamp)
    
    # Execution card
    with st.expander(f"{status_icon} {business_title} - {formatted_time}"):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"**Execution ID:** `{execution_id}`")
            st.markdown(f"**Business Title:** {business_title}")
            st.markdown(f"**Status:** {':green[Success]' if success else ':red[Failed]'}")
            st.markdown(f"**Duration:** {execution_time:.1f} seconds")
            
            if error:
                st.markdown(f"**Error:** {error}")
            
            # Model configuration used
            model_config = execution.get('model_config', {})
            if model_config:
                st.markdown("**Model Configuration:**")
                st.json(model_config)
        
        with col2:
            # Action buttons
            if success and execution.get('plan_data'):
                if st.button(f"👁️ View Results", key=f"view_{execution_id}"):
                    st.session_state.selected_execution_id = execution_id
                    st.session_state.current_page = 'results'
                    st.rerun()
            
            if st.button(f"📋 Copy ID", key=f"copy_{execution_id}"):
                st.code(execution_id)
                st.success("Execution ID copied!")
            
            if st.button(f"🗑️ Delete", key=f"delete_{execution_id}", type="secondary"):
                delete_execution(execution_id, session_manager)

def export_history(session_manager: SessionManager):
    """Export execution history"""
    try:
        session_data = session_manager.export_session_data()
        
        import json
        export_data = json.dumps(session_data, indent=2, default=str)
        
        st.download_button(
            "📥 Download History",
            data=export_data,
            file_name=f"business_architect_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
        
        st.success("History export prepared!")
        
    except Exception as e:
        st.error(f"Failed to export history: {str(e)}")

def show_clear_history_confirmation(session_manager: SessionManager):
    """Show confirmation dialog for clearing history"""
    st.markdown("#### ⚠️ Clear All History")
    st.warning("This action will permanently delete all execution history. This cannot be undone.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✅ Yes, Clear All", type="primary"):
            session_manager.clear_execution_history()
            st.success("All execution history has been cleared.")
            st.rerun()
    
    with col2:
        if st.button("❌ Cancel"):
            st.rerun()

def delete_execution(execution_id: str, session_manager: SessionManager):
    """Delete a specific execution from history"""
    try:
        history = st.session_state.get('execution_history', [])
        updated_history = [exec for exec in history if exec.get('execution_id') != execution_id]
        
        st.session_state.execution_history = updated_history
        st.success(f"Execution {execution_id[:8]}... deleted successfully!")
        st.rerun()
        
    except Exception as e:
        st.error(f"Failed to delete execution: {str(e)}")