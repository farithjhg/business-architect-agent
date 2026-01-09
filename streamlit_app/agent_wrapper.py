"""
Agent wrapper for executing BusinessArchitectAgent in Streamlit context
Handles threading, callbacks, and state synchronization
"""

import threading
import streamlit as st
from typing import Dict, Any, Optional
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from bootstrap_architect_agent import BusinessArchitectAgent


class AgentExecutor:
    """Manages agent execution in Streamlit context with threading and callbacks"""
    
    def __init__(self, session_manager):
        """
        Initialize AgentExecutor
        
        Args:
            session_manager: SessionManager instance for state management
        """
        self.session_manager = session_manager
        self.agent_thread: Optional[threading.Thread] = None
        self.agent_instance: Optional[BusinessArchitectAgent] = None
        self.agent_result: Optional[Dict[str, Any]] = None
        self.agent_error: Optional[str] = None
    
    def progress_callback(self, phase: str, status: str, metadata: Dict[str, Any]):
        """
        Callback for agent progress updates
        
        Args:
            phase: Current phase name
            status: Phase status (started, complete, error)
            metadata: Additional metadata about the phase
        """
        self.session_manager.update_agent_progress(phase, {
            'status': status,
            'timestamp': datetime.now().isoformat(),
            **metadata
        })
    
    def execute_agent_async(self, config: Dict[str, Any]) -> None:
        """
        Execute agent in background thread without blocking UI
        
        Args:
            config: Configuration dictionary with agent parameters
        """
        def run_agent():
            """Target function for background thread"""
            try:
                # Create agent instance
                self.agent_instance = BusinessArchitectAgent(
                    api_key=config['api_key'],
                    model=config.get('model', 'gpt-4-turbo-preview'),
                    temperature=config.get('temperature', 0.7),
                    max_tokens=config.get('max_tokens', 4000),
                    timeout=config.get('timeout', 300),
                    enable_ssl_verification=config.get('enable_ssl_verification', True),
                    progress_callback=self.progress_callback
                )
                
                # Run agent workflow
                self.agent_result = self.agent_instance.run()
                
                # Mark as complete in session
                self.session_manager.complete_agent_execution(
                    self.agent_result, 
                    success=True
                )
                
            except Exception as e:
                # Handle errors
                self.agent_error = str(e)
                self.session_manager.complete_agent_execution(
                    {}, 
                    success=False, 
                    error=self.agent_error
                )
        
        # Start background thread
        self.agent_thread = threading.Thread(target=run_agent, daemon=True)
        self.agent_thread.start()
        
        # Mark agent as started in session
        self.session_manager.start_agent_execution()
    
    def is_running(self) -> bool:
        """
        Check if agent is currently running
        
        Returns:
            bool: True if agent thread is alive, False otherwise
        """
        return self.agent_thread is not None and self.agent_thread.is_alive()
    
    def cancel(self) -> None:
        """Request cancellation of agent execution"""
        if self.agent_instance:
            self.agent_instance.request_cancellation()
        self.session_manager.request_agent_cancellation()
    
    def get_result(self) -> Optional[Dict[str, Any]]:
        """
        Get agent execution result if available
        
        Returns:
            Optional[Dict]: Agent result or None if not completed
        """
        return self.agent_result
    
    def get_error(self) -> Optional[str]:
        """
        Get agent execution error if failed
        
        Returns:
            Optional[str]: Error message or None if no error
        """
        return self.agent_error
    
    def wait_for_completion(self, timeout: Optional[float] = None) -> bool:
        """
        Wait for agent execution to complete
        
        Args:
            timeout: Optional timeout in seconds
            
        Returns:
            bool: True if completed, False if timeout
        """
        if self.agent_thread:
            self.agent_thread.join(timeout=timeout)
            return not self.agent_thread.is_alive()
        return True
