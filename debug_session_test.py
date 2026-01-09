import sys
from pathlib import Path
from unittest.mock import patch, Mock

# Add streamlit_app to path
project_root = Path('.')
streamlit_app_path = project_root / 'streamlit_app'
sys.path.insert(0, str(streamlit_app_path))

# Mock streamlit
sys.modules['streamlit'] = Mock()

class MockSessionState:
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

mock_session_state = MockSessionState()

with patch('streamlit.session_state', mock_session_state):
    with patch('streamlit.error'), patch('streamlit.success'), patch('streamlit.warning'):
        from components.session_manager import SessionManager
        
        manager = SessionManager()
        print('SessionManager created successfully')
        
        # Add some previous data
        mock_session_state.update({
            'agent_running': True,
            'business_plan': {'old': 'data'},
            'random_input': 'test_data'
        })
        
        print('Before initialize_clean_session:')
        print(f'agent_running: {getattr(mock_session_state, "agent_running", "NOT_SET")}')
        print(f'api_config in session: {"api_config" in mock_session_state}')
        
        # Initialize clean session
        manager.initialize_clean_session()
        
        print('After initialize_clean_session:')
        print(f'agent_running: {getattr(mock_session_state, "agent_running", "NOT_SET")}')
        print(f'api_config in session: {"api_config" in mock_session_state}')
        print(f'api_config value: {getattr(mock_session_state, "api_config", "NOT_SET")}')
        print(f'All keys: {list(mock_session_state._data.keys())}')