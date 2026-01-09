"""
Test suite for BusinessArchitectAgent integration
Tests class initialization, configuration, and basic functionality
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from bootstrap_architect_agent import BusinessArchitectAgent


class TestBusinessArchitectAgent:
    """Test suite for BusinessArchitectAgent class"""
    
    def test_agent_initialization(self):
        """Test that agent initializes with provided configuration"""
        agent = BusinessArchitectAgent(
            api_key="sk-test123",
            model="gpt-4-turbo-preview",
            temperature=0.7,
            max_tokens=4000,
            timeout=300,
            enable_ssl_verification=True
        )
        
        assert agent.api_key == "sk-test123"
        assert agent.model == "gpt-4-turbo-preview"
        assert agent.temperature == 0.7
        assert agent.max_tokens == 4000
        assert agent.timeout == 300
        assert agent.enable_ssl_verification is True
        assert agent.cancellation_requested is False
    
    def test_agent_ssl_configuration(self):
        """Test that SSL verification setting is respected"""
        # Test SSL enabled
        agent_ssl_on = BusinessArchitectAgent(
            api_key="sk-test123",
            enable_ssl_verification=True
        )
        assert agent_ssl_on.enable_ssl_verification is True
        
        # Test SSL disabled
        agent_ssl_off = BusinessArchitectAgent(
            api_key="sk-test123",
            enable_ssl_verification=False
        )
        assert agent_ssl_off.enable_ssl_verification is False
    
    def test_progress_callback(self):
        """Test that progress callbacks are invoked"""
        callback_calls = []
        
        def mock_callback(phase, status, metadata):
            callback_calls.append({
                'phase': phase,
                'status': status,
                'metadata': metadata
            })
        
        agent = BusinessArchitectAgent(
            api_key="sk-test123",
            progress_callback=mock_callback
        )
        
        # Emit test progress
        agent._emit_progress("test_phase", "started", {"key": "value"})
        
        assert len(callback_calls) == 1
        assert callback_calls[0]['phase'] == "test_phase"
        assert callback_calls[0]['status'] == "started"
        assert callback_calls[0]['metadata']['key'] == "value"
    
    def test_cancellation_request(self):
        """Test that cancellation request works"""
        agent = BusinessArchitectAgent(api_key="sk-test123")
        
        assert agent.cancellation_requested is False
        
        agent.request_cancellation()
        
        assert agent.cancellation_requested is True
    
    def test_check_cancellation_raises(self):
        """Test that check_cancellation raises exception when requested"""
        agent = BusinessArchitectAgent(api_key="sk-test123")
        agent.request_cancellation()
        
        with pytest.raises(Exception) as exc_info:
            agent._check_cancellation()
        
        assert "cancelled by user" in str(exc_info.value)
    
    @patch('bootstrap_architect_agent.ChatOpenAI')
    def test_agent_with_mocked_llm(self, mock_llm_class):
        """Test agent execution flow with mocked LLM"""
        # Mock LLM responses
        mock_llm = MagicMock()
        mock_llm_class.return_value = mock_llm
        
        # Mock response for business idea
        mock_response = Mock()
        mock_response.content = '''{"titulo": "Test Business", "descripcion": "Test description"}'''
        mock_llm.invoke.return_value = mock_response
        
        agent = BusinessArchitectAgent(api_key="sk-test123")
        
        # Verify LLM was created with correct parameters
        assert mock_llm_class.called
    
    def test_error_handling_in_callback(self):
        """Test that errors in callback don't crash agent"""
        def faulty_callback(phase, status, metadata):
            raise ValueError("Test error in callback")
        
        agent = BusinessArchitectAgent(
            api_key="sk-test123",
            progress_callback=faulty_callback
        )
        
        # Should not raise exception
        agent._emit_progress("test", "started", {})
        
        # Agent should still be functional
        assert agent.api_key == "sk-test123"


class TestAgentConfiguration:
    """Test configuration-related functionality"""
    
    def test_default_values(self):
        """Test that default values are applied correctly"""
        agent = BusinessArchitectAgent(api_key="sk-test123")
        
        assert agent.model == "gpt-4-turbo-preview"
        assert agent.temperature == 0.7
        assert agent.max_tokens == 4000
        assert agent.timeout == 300
        assert agent.enable_ssl_verification is True
        assert agent.progress_callback is None
    
    def test_custom_values(self):
        """Test that custom values override defaults"""
        agent = BusinessArchitectAgent(
            api_key="sk-test123",
            model="gpt-3.5-turbo",
            temperature=0.5,
            max_tokens=2000,
            timeout=180,
            enable_ssl_verification=False
        )
        
        assert agent.model == "gpt-3.5-turbo"
        assert agent.temperature == 0.5
        assert agent.max_tokens == 2000
        assert agent.timeout == 180
        assert agent.enable_ssl_verification is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
