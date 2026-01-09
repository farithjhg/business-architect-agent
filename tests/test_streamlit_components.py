"""
Property-based tests for Streamlit Business Architect Agent components
Tests session management, configuration, and UI state initialization
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import Mock, patch, MagicMock
import sys
from pathlib import Path
import json
from datetime import datetime

# Add streamlit_app to path
project_root = Path(__file__).parent.parent
streamlit_app_path = project_root / "streamlit_app"
sys.path.insert(0, str(streamlit_app_path))

# Mock streamlit before importing components
sys.modules['streamlit'] = Mock()


class MockSessionState:
    """Mock class that behaves like streamlit.session_state"""
    
    def __init__(self):
        self._data = {}
    
    def __getitem__(self, key):
        return self._data[key]
    
    def __setitem__(self, key, value):
        self._data[key] = value
    
    def __contains__(self, key):
        return key in self._data
    
    def __getattr__(self, name):
        return self._data.get(name)
    
    def __setattr__(self, name, value):
        if name.startswith('_'):
            super().__setattr__(name, value)
        else:
            self._data[name] = value
    
    def get(self, key, default=None):
        return self._data.get(key, default)
    
    def update(self, other):
        self._data.update(other)
    
    def clear(self):
        self._data.clear()


from components.session_manager import SessionManager
from components.config_manager import ConfigManager


class TestSessionStateInitialization:
    """Property-based tests for session state initialization"""
    
    def setup_method(self):
        """Setup for each test method"""
        # Create a mock session state
        self.mock_session_state = MockSessionState()
        
        # Patch streamlit.session_state
        self.streamlit_patcher = patch('streamlit.session_state', self.mock_session_state)
        self.streamlit_patcher.start()
        
        # Mock other streamlit functions
        with patch('streamlit.error'), patch('streamlit.success'), patch('streamlit.warning'):
            self.session_manager = SessionManager()
    
    def teardown_method(self):
        """Cleanup after each test method"""
        self.streamlit_patcher.stop()
        self.mock_session_state.clear()
    
    @given(st.text(min_size=1, max_size=20))
    @settings(max_examples=10)
    def test_session_state_initializes_cleanly_with_various_inputs(self, session_input):
        """
        **Feature: streamlit-ui-interface, Property 10: Session State Initializes Cleanly**
        **Validates: Requirements 5.1**
        
        For any new session start, the UI should initialize with clean session state 
        that doesn't contain data from previous sessions.
        """
        # Arrange: Simulate previous session data
        previous_session_data = {
            'agent_running': True,
            'business_plan': {'some': 'old_data'},
            'execution_history': [{'old': 'execution'}],
            'current_phase': 'old_phase',
            'last_error': 'old_error',
            'phase_progress': {'old': 'progress'},
            'random_input': session_input  # Add some random data
        }
        
        # Populate session state with previous data
        self.mock_session_state.update(previous_session_data)
        
        # Act: Initialize clean session
        self.session_manager.initialize_clean_session()
        
        # Assert: Session state should be clean and properly initialized
        
        # 1. Core session data should be reset
        assert 'session_id' in self.mock_session_state
        assert 'session_start_time' in self.mock_session_state
        assert isinstance(self.mock_session_state.session_start_time, datetime)
        
        # 2. Agent execution state should be clean
        assert self.mock_session_state.agent_running is False
        assert self.mock_session_state.current_phase is None
        assert self.mock_session_state.phase_progress == {}
        assert self.mock_session_state.agent_start_time is None
        
        # 3. Business plan data should be clean
        assert self.mock_session_state.business_plan is None
        assert self.mock_session_state.current_business_idea is None
        assert self.mock_session_state.phase_results == {
            'phase1': None,
            'phase2': None,
            'phase3': None,
            'synthesis': None
        }
        
        # 4. Error handling should be clean
        assert self.mock_session_state.last_error is None
        assert self.mock_session_state.error_count == 0
        assert self.mock_session_state.error_history == []
        
        # 5. Configuration should have defaults (preserved if exists)
        assert 'api_key' in self.mock_session_state
        assert 'model_config' in self.mock_session_state
        assert 'ui_config' in self.mock_session_state
        
        # 6. Execution history should be preserved (not cleaned)
        assert 'execution_history' in self.mock_session_state
        
        # 7. Previous random data should not interfere with clean initialization
        # The session should be functional regardless of what was there before
        assert self.mock_session_state.agent_running is False  # Should always be False after clean init
    
    @given(
        st.integers(min_value=0, max_value=10),
        st.booleans(),
        st.text(min_size=0, max_size=20)
    )
    @settings(max_examples=10, suppress_health_check=[HealthCheck.too_slow])
    def test_session_state_initialization_is_idempotent(self, num_calls, has_existing_data, error_text):
        """
        **Feature: streamlit-ui-interface, Property 10: Session State Initializes Cleanly**
        **Validates: Requirements 5.1**
        
        For any number of initialization calls, the session state should remain 
        consistently clean and not accumulate artifacts from multiple initializations.
        """
        # Arrange: Add some existing data if specified
        if has_existing_data:
            self.mock_session_state.update({
                'some_existing_key': 'existing_value',
                'error_data': error_text,
                'agent_running': True
            })
        
        # Act: Call initialize_clean_session multiple times
        for _ in range(max(1, num_calls)):  # At least one call
            self.session_manager.initialize_clean_session()
        
        # Assert: State should be identical regardless of number of calls
        expected_clean_state_keys = {
            'session_id', 'session_start_time', 'agent_running', 'current_phase',
            'phase_progress', 'agent_start_time', 'business_plan', 'current_business_idea',
            'phase_results', 'execution_history', 'api_key', 'model_config',
            'ui_config', 'last_error', 'error_count', 'error_history'
        }
        
        # All expected keys should be present
        for key in expected_clean_state_keys:
            assert key in self.mock_session_state, f"Missing key: {key}"
        
        # Agent should always be in clean state
        assert self.mock_session_state.agent_running is False
        assert self.mock_session_state.current_phase is None
        assert self.mock_session_state.business_plan is None
        assert self.mock_session_state.last_error is None
        assert self.mock_session_state.error_count == 0
    
    @given(
        st.dictionaries(
            st.text(min_size=1, max_size=10),
            st.one_of(st.text(max_size=10), st.integers(), st.booleans(), st.none()),
            min_size=0,
            max_size=5
        )
    )
    @settings(max_examples=10, suppress_health_check=[HealthCheck.too_slow])
    def test_session_state_preserves_execution_history_across_clean_init(self, existing_history_data):
        """
        **Feature: streamlit-ui-interface, Property 10: Session State Initializes Cleanly**
        **Validates: Requirements 5.1**
        
        For any existing execution history, clean session initialization should preserve
        the history while cleaning all other session data.
        """
        # Arrange: Set up existing execution history
        existing_history = [
            {
                'execution_id': 'test-id-1',
                'timestamp': datetime.now().isoformat(),
                'success': True,
                'business_title': 'Test Business 1',
                'additional_data': existing_history_data
            },
            {
                'execution_id': 'test-id-2', 
                'timestamp': datetime.now().isoformat(),
                'success': False,
                'business_title': 'Test Business 2'
            }
        ]
        
        self.mock_session_state.execution_history = existing_history
        self.mock_session_state.agent_running = True  # Should be cleaned
        self.mock_session_state.business_plan = {'old': 'plan'}  # Should be cleaned
        
        # Act: Initialize clean session
        self.session_manager.initialize_clean_session()
        
        # Assert: History preserved, other data cleaned
        assert self.mock_session_state.execution_history == existing_history
        assert self.mock_session_state.agent_running is False  # Cleaned
        assert self.mock_session_state.business_plan is None  # Cleaned
        assert self.mock_session_state.current_phase is None  # Cleaned
    
    @given(
        st.text(min_size=0, max_size=20),
        st.floats(min_value=0.0, max_value=2.0, allow_nan=False, allow_infinity=False),
        st.integers(min_value=100, max_value=8000)
    )
    @settings(max_examples=10)
    def test_session_state_configuration_defaults_are_valid(self, api_key, temperature, max_tokens):
        """
        **Feature: streamlit-ui-interface, Property 10: Session State Initializes Cleanly**
        **Validates: Requirements 5.1**
        
        For any session initialization, default configuration values should be valid
        and within acceptable ranges for the application.
        """
        # Arrange: Optionally pre-populate some config
        if api_key:
            self.mock_session_state.api_key = api_key
        
        # Act: Initialize clean session
        self.session_manager.initialize_clean_session()
        
        # Assert: Configuration defaults are valid
        api_key_value = self.mock_session_state.api_key
        model_config = self.mock_session_state.model_config
        ui_config = self.mock_session_state.ui_config
        
        # API config validation
        assert isinstance(api_key_value, str)
        
        # Model config validation
        assert isinstance(model_config, dict)
        assert 'model' in model_config
        assert 'temperature' in model_config
        assert 'max_tokens' in model_config
        
        # Temperature should be in valid range
        assert 0.0 <= model_config['temperature'] <= 2.0
        
        # Max tokens should be in valid range
        assert 100 <= model_config['max_tokens'] <= 8000
        
        # Timeout should be reasonable
        assert 30 <= model_config['timeout'] <= 1800
        
        # UI config validation
        assert isinstance(ui_config, dict)
        assert 'theme' in ui_config
        assert 'auto_refresh' in ui_config
        assert 'show_debug' in ui_config
        assert 'results_per_page' in ui_config
        
        # UI config values should be reasonable
        assert ui_config['theme'] in ['default', 'dark', 'light']
        assert isinstance(ui_config['auto_refresh'], bool)
        assert isinstance(ui_config['show_debug'], bool)
        assert 5 <= ui_config['results_per_page'] <= 50


class TestConfigurationManager:
    """Tests for configuration management functionality"""
    
    def setup_method(self):
        """Setup for each test method"""
        # Create a mock session state
        self.mock_session_state = MockSessionState()
        
        # Patch streamlit and file operations
        self.streamlit_patcher = patch('streamlit.session_state', self.mock_session_state)
        self.streamlit_patcher.start()
        
        # Mock file operations to avoid actual file I/O during tests
        self.file_patcher = patch('pathlib.Path.exists', return_value=False)
        self.file_patcher.start()
        
        with patch('streamlit.error'), patch('streamlit.success'):
            self.config_manager = ConfigManager()
    
    def teardown_method(self):
        """Cleanup after each test method"""
        self.streamlit_patcher.stop()
        self.file_patcher.stop()
        self.mock_session_state.clear()
    
    def test_configuration_validation_is_consistent(self):
        """
        Test that configuration validation produces consistent results
        for the same input parameters.
        """
        # Test with multiple different configurations to ensure consistency
        test_cases = [
            ("", 0.5, 1000),  # Empty API key
            ("sk-test", 0.0, 100),  # Valid format but short key
            ("sk-1234567890abcdef1234567890abcdef", 1.0, 4000),  # Valid key
            ("invalid-key", 2.0, 8000),  # Invalid format
            ("sk-short", 0.7, 2000),  # Short but valid format
        ]
        
        for i, (api_key, temperature, max_tokens) in enumerate(test_cases):
            # Arrange: Set up configuration
            self.config_manager.update_api_config(
                openai_api_key=api_key,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # Act: Validate multiple times
            result1 = self.config_manager.validate_api_configuration()
            result2 = self.config_manager.validate_api_configuration()
            
            # Assert: Results should be identical
            assert result1 == result2, f"Test case {i}: Results not consistent for api_key='{api_key}', temperature={temperature}, max_tokens={max_tokens}"
            assert isinstance(result1, dict), f"Test case {i}: Result should be dict"
            assert 'valid' in result1, f"Test case {i}: Result should have 'valid' key"
            assert 'errors' in result1, f"Test case {i}: Result should have 'errors' key"
            assert 'warnings' in result1, f"Test case {i}: Result should have 'warnings' key"
            assert isinstance(result1['valid'], bool), f"Test case {i}: 'valid' should be bool"
            assert isinstance(result1['errors'], list), f"Test case {i}: 'errors' should be list"
            assert isinstance(result1['warnings'], list), f"Test case {i}: 'warnings' should be list"


def test_session_manager_import():
    """Test that SessionManager can be imported and instantiated"""
    # This test ensures the basic structure is working
    assert SessionManager is not None
    
    mock_session_state = MockSessionState()
    
    with patch('streamlit.session_state', mock_session_state):
        with patch('streamlit.error'), patch('streamlit.success'):
            manager = SessionManager()
            assert manager is not None


def test_config_manager_import():
    """Test that ConfigManager can be imported and instantiated"""
    # This test ensures the basic structure is working
    assert ConfigManager is not None
    
    mock_session_state = MockSessionState()
    
    with patch('streamlit.session_state', mock_session_state):
        with patch('pathlib.Path.exists', return_value=False):
            with patch('streamlit.error'), patch('streamlit.success'):
                manager = ConfigManager()
                assert manager is not None