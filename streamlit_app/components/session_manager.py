"""
Session Management System for Streamlit Business Architect Agent
Handles session state initialization, persistence, and cleanup
"""

import streamlit as st
from datetime import datetime
from typing import Dict, Any, Optional, List
import json
import uuid

class SessionManager:
    """Manages session state for the Streamlit Business Architect application"""
    
    def __init__(self):
        self.session_id = self._get_or_create_session_id()
    
    def _get_or_create_session_id(self) -> str:
        """Get existing session ID or create a new one"""
        if 'session_id' not in st.session_state:
            st.session_state.session_id = str(uuid.uuid4())
        return st.session_state.session_id
    
    def initialize_clean_session(self) -> None:
        """Initialize clean session state for new sessions"""
        # Core session data
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.session_start_time = datetime.now()
        
        # Agent execution state
        st.session_state.agent_running = False
        st.session_state.current_phase = None
        st.session_state.phase_progress = {}
        st.session_state.agent_start_time = None
        
        # Business plan data
        st.session_state.business_plan = None
        st.session_state.current_business_idea = None
        st.session_state.phase_results = {
            'phase1': None,
            'phase2': None, 
            'phase3': None,
            'synthesis': None
        }
        
        # Execution history (preserved across sessions)
        if 'execution_history' not in st.session_state:
            st.session_state.execution_history = []
        
        # Configuration state
        if 'api_key' not in st.session_state:
            st.session_state.api_key = ""
        
        if 'model_config' not in st.session_state:
            st.session_state.model_config = {
                'model': 'gpt-4-turbo-preview',
                'temperature': 0.7,
                'max_tokens': 4000,
                'timeout': 300
            }
        
        # UI preferences
        if 'ui_config' not in st.session_state:
            st.session_state.ui_config = {
                'theme': 'default',
                'auto_refresh': True,
                'show_debug': False,
                'results_per_page': 10
            }
        
        # Error handling
        st.session_state.last_error = None
        st.session_state.error_count = 0
        st.session_state.error_history = []
    
    def store_execution_result(self, business_plan: Dict[str, Any], 
                             execution_time: float, success: bool = True, 
                             error: Optional[str] = None) -> None:
        """Store business plan execution result in session history"""
        execution_record = {
            'execution_id': str(uuid.uuid4()),
            'session_id': self.session_id,
            'timestamp': datetime.now().isoformat(),
            'execution_time': execution_time,
            'success': success,
            'business_title': self._extract_business_title(business_plan),
            'plan_data': business_plan if success else None,
            'error': error,
            'model_config': st.session_state.model_config.copy()
        }
        
        # Add to history
        if 'execution_history' not in st.session_state:
            st.session_state.execution_history = []
        
        st.session_state.execution_history.append(execution_record)
        
        # Keep only last 50 executions to prevent memory issues
        if len(st.session_state.execution_history) > 50:
            st.session_state.execution_history = st.session_state.execution_history[-50:]
    
    def _extract_business_title(self, business_plan: Dict[str, Any]) -> str:
        """Extract business title from plan data"""
        if not business_plan:
            return "Unknown Business"
        
        # Try different possible locations for the title
        title_paths = [
            ['idea_negocio', 'titulo'],
            ['business_idea', 'titulo'],
            ['business_idea', 'title'],
            ['titulo'],
            ['title']
        ]
        
        for path in title_paths:
            current = business_plan
            try:
                for key in path:
                    current = current[key]
                if current and isinstance(current, str):
                    return current
            except (KeyError, TypeError):
                continue
        
        return "Untitled Business Plan"
    
    def get_execution_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get execution history with optional limit"""
        history = st.session_state.get('execution_history', [])
        
        # Sort by timestamp (most recent first)
        history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
        
        if limit:
            return history[:limit]
        return history
    
    def get_execution_by_id(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Get specific execution by ID"""
        history = st.session_state.get('execution_history', [])
        
        for execution in history:
            if execution.get('execution_id') == execution_id:
                return execution
        
        return None
    
    def clear_execution_history(self) -> None:
        """Clear all execution history with confirmation"""
        st.session_state.execution_history = []
    
    def update_agent_progress(self, phase: str, progress_data: Dict[str, Any]) -> None:
        """Update agent execution progress"""
        st.session_state.current_phase = phase
        
        if 'phase_progress' not in st.session_state:
            st.session_state.phase_progress = {}
        
        st.session_state.phase_progress[phase] = {
            'timestamp': datetime.now().isoformat(),
            'data': progress_data,
            'status': progress_data.get('status', 'running')
        }
    
    def request_agent_cancellation(self) -> None:
        \"\"\"Request agent execution cancellation\"\"\"
        if 'agent_cancel_requested' not in st.session_state:
            st.session_state.agent_cancel_requested = False
        st.session_state.agent_cancel_requested = True
    
    def is_cancellation_requested(self) -> bool:
        \"\"\"Check if cancellation has been requested\"\"\"
        return st.session_state.get('agent_cancel_requested', False)
    
    def clear_cancellation_request(self) -> None:
        \"\"\"Clear cancellation request flag\"\"\"
        st.session_state.agent_cancel_requested = False
    
    def start_agent_execution(self) -> None:
        """Mark agent execution as started"""
        st.session_state.agent_running = True
        st.session_state.agent_start_time = datetime.now()
        st.session_state.current_phase = "initializing"
        st.session_state.phase_progress = {}
        st.session_state.last_error = None
    
    def complete_agent_execution(self, business_plan: Dict[str, Any], 
                                success: bool = True, error: Optional[str] = None) -> None:
        """Mark agent execution as completed"""
        execution_time = 0
        if st.session_state.agent_start_time:
            execution_time = (datetime.now() - st.session_state.agent_start_time).total_seconds()
        
        st.session_state.agent_running = False
        st.session_state.current_phase = "complete" if success else "error"
        
        if success:
            st.session_state.business_plan = business_plan
        
        if error:
            st.session_state.last_error = error
            st.session_state.error_count += 1
        
        # Store in history
        self.store_execution_result(business_plan, execution_time, success, error)
    
    def handle_error(self, error: str, error_type: str = "general") -> None:
        """Handle and store error information"""
        error_record = {
            'timestamp': datetime.now().isoformat(),
            'error': error,
            'error_type': error_type,
            'session_id': self.session_id,
            'current_phase': st.session_state.get('current_phase', 'unknown')
        }
        
        st.session_state.last_error = error_record
        st.session_state.error_count += 1
        
        # Store in error history
        if 'error_history' not in st.session_state:
            st.session_state.error_history = []
        
        st.session_state.error_history.append(error_record)
        
        # Keep only last 20 errors
        if len(st.session_state.error_history) > 20:
            st.session_state.error_history = st.session_state.error_history[-20:]
    
    def get_session_stats(self) -> Dict[str, Any]:
        """Get session statistics"""
        history = st.session_state.get('execution_history', [])
        
        successful_executions = [h for h in history if h.get('success', False)]
        failed_executions = [h for h in history if not h.get('success', True)]
        
        total_execution_time = sum(h.get('execution_time', 0) for h in successful_executions)
        avg_execution_time = total_execution_time / len(successful_executions) if successful_executions else 0
        
        return {
            'session_id': self.session_id,
            'session_start': st.session_state.get('session_start_time'),
            'total_executions': len(history),
            'successful_executions': len(successful_executions),
            'failed_executions': len(failed_executions),
            'success_rate': len(successful_executions) / len(history) if history else 0,
            'total_execution_time': total_execution_time,
            'average_execution_time': avg_execution_time,
            'error_count': st.session_state.get('error_count', 0),
            'current_agent_running': st.session_state.get('agent_running', False)
        }
    
    def export_session_data(self) -> Dict[str, Any]:
        """Export session data for backup or analysis"""
        return {
            'session_info': {
                'session_id': self.session_id,
                'export_timestamp': datetime.now().isoformat(),
                'session_start': st.session_state.get('session_start_time', '').isoformat() if st.session_state.get('session_start_time') else None
            },
            'execution_history': st.session_state.get('execution_history', []),
            'error_history': st.session_state.get('error_history', []),
            'configuration': {
                'model_config': st.session_state.get('model_config', {}),
                'ui_config': st.session_state.get('ui_config', {})
            },
            'statistics': self.get_session_stats()
        }
    
    def import_session_data(self, session_data: Dict[str, Any]) -> bool:
        """Import session data from backup"""
        try:
            if 'execution_history' in session_data:
                st.session_state.execution_history = session_data['execution_history']
            
            if 'error_history' in session_data:
                st.session_state.error_history = session_data['error_history']
            
            if 'configuration' in session_data:
                config = session_data['configuration']
                if 'model_config' in config:
                    st.session_state.model_config.update(config['model_config'])
                if 'ui_config' in config:
                    st.session_state.ui_config.update(config['ui_config'])
            
            return True
        except Exception as e:
            self.handle_error(f"Failed to import session data: {str(e)}", "import_error")
            return False