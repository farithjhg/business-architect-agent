"""
Configuration Management System for Streamlit Business Architect Agent
Handles user configuration, API keys, and model parameters
"""

import streamlit as st
from typing import Dict, Any, Optional, List
import json
import os
from pathlib import Path

class ConfigManager:
    """Manages configuration settings for the Streamlit Business Architect application"""
    
    def __init__(self):
        self.config_file = Path.home() / ".business_architect_config.json"
        self.load_configuration()
    
    def load_configuration(self) -> None:
        """Load configuration from file or set defaults"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    saved_config = json.load(f)
                    self._apply_saved_config(saved_config)
            else:
                self._set_default_configuration()
        except Exception as e:
            st.error(f"Error loading configuration: {str(e)}")
            self._set_default_configuration()
    
    def _set_default_configuration(self) -> None:
        """Set default configuration values"""
        if 'api_config' not in st.session_state:
            st.session_state.api_config = {
                'openai_api_key': os.getenv('OPENAI_API_KEY', ''),
                'model': 'gpt-4-turbo-preview',
                'temperature': 0.7,
                'max_tokens': 4000,
                'timeout': 300
            }
        
        if 'ui_config' not in st.session_state:
            st.session_state.ui_config = {
                'theme': 'default',
                'auto_refresh': True,
                'show_debug': False,
                'results_per_page': 10,
                'auto_save_results': True
            }
        
        if 'agent_config' not in st.session_state:
            st.session_state.agent_config = {
                'custom_prompts': {},
                'retry_attempts': 3,
                'enable_ssl_verification': False,
                'progress_update_interval': 2
            }
    
    def _apply_saved_config(self, saved_config: Dict[str, Any]) -> None:
        """Apply saved configuration to session state"""
        self._set_default_configuration()  # Ensure all keys exist
        
        # Update with saved values
        for config_section, values in saved_config.items():
            if config_section in st.session_state:
                st.session_state[config_section].update(values)
    
    def save_configuration(self) -> bool:
        """Save current configuration to file"""
        try:
            config_data = {
                'api_config': st.session_state.get('api_config', {}),
                'ui_config': st.session_state.get('ui_config', {}),
                'agent_config': st.session_state.get('agent_config', {})
            }
            
            # Don't save sensitive data like API keys to file
            config_to_save = config_data.copy()
            if 'api_config' in config_to_save:
                config_to_save['api_config'] = config_to_save['api_config'].copy()
                config_to_save['api_config']['openai_api_key'] = ''  # Don't save API key
            
            with open(self.config_file, 'w') as f:
                json.dump(config_to_save, f, indent=2)
            
            return True
        except Exception as e:
            st.error(f"Error saving configuration: {str(e)}")
            return False
    
    def validate_api_configuration(self) -> Dict[str, Any]:
        """Validate API configuration and return validation results"""
        api_config = st.session_state.get('api_config', {})
        validation_results = {
            'valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check API key
        api_key = api_config.get('openai_api_key', '').strip()
        if not api_key:
            validation_results['valid'] = False
            validation_results['errors'].append("OpenAI API key is required")
        elif not api_key.startswith('sk-'):
            validation_results['valid'] = False
            validation_results['errors'].append("Invalid OpenAI API key format (should start with 'sk-')")
        elif len(api_key) < 20:
            validation_results['valid'] = False
            validation_results['errors'].append("OpenAI API key appears to be too short")
        
        # Check model
        model = api_config.get('model', '')
        valid_models = [
            'gpt-4-turbo-preview',
            'gpt-4',
            'gpt-3.5-turbo',
            'gpt-3.5-turbo-16k'
        ]
        if model not in valid_models:
            validation_results['warnings'].append(f"Model '{model}' may not be supported")
        
        # Check temperature
        temperature = api_config.get('temperature', 0.7)
        if not isinstance(temperature, (int, float)) or temperature < 0 or temperature > 2:
            validation_results['valid'] = False
            validation_results['errors'].append("Temperature must be between 0 and 2")
        
        # Check max_tokens
        max_tokens = api_config.get('max_tokens', 4000)
        if not isinstance(max_tokens, int) or max_tokens < 100 or max_tokens > 8000:
            validation_results['valid'] = False
            validation_results['errors'].append("Max tokens must be between 100 and 8000")
        
        # Check timeout
        timeout = api_config.get('timeout', 300)
        if not isinstance(timeout, int) or timeout < 30 or timeout > 1800:
            validation_results['valid'] = False
            validation_results['errors'].append("Timeout must be between 30 and 1800 seconds")
        
        return validation_results
    
    def get_model_options(self) -> List[Dict[str, str]]:
        """Get available model options with descriptions"""
        return [
            {
                'value': 'gpt-4-turbo-preview',
                'label': 'GPT-4 Turbo Preview',
                'description': 'Latest GPT-4 model with improved performance (Recommended)'
            },
            {
                'value': 'gpt-4',
                'label': 'GPT-4',
                'description': 'Standard GPT-4 model with high quality outputs'
            },
            {
                'value': 'gpt-3.5-turbo',
                'label': 'GPT-3.5 Turbo',
                'description': 'Faster and more cost-effective option'
            },
            {
                'value': 'gpt-3.5-turbo-16k',
                'label': 'GPT-3.5 Turbo 16K',
                'description': 'GPT-3.5 with larger context window'
            }
        ]
    
    def update_api_config(self, **kwargs) -> None:
        """Update API configuration with provided values"""
        if 'api_config' not in st.session_state:
            st.session_state.api_config = {}
        
        st.session_state.api_config.update(kwargs)
    
    def update_ui_config(self, **kwargs) -> None:
        """Update UI configuration with provided values"""
        if 'ui_config' not in st.session_state:
            st.session_state.ui_config = {}
        
        st.session_state.ui_config.update(kwargs)
    
    def update_agent_config(self, **kwargs) -> None:
        """Update agent configuration with provided values"""
        if 'agent_config' not in st.session_state:
            st.session_state.agent_config = {}
        
        st.session_state.agent_config.update(kwargs)
    
    def get_agent_constructor_config(self) -> Dict[str, Any]:
        """
        Get configuration formatted for BusinessArchitectAgent constructor
        
        Returns:
            Dict with keys matching agent constructor parameters
        """
        api_config = self.get_api_config()
        agent_config = self.get_agent_config()
        
        return {
            'api_key': api_config.get('openai_api_key', ''),
            'model': api_config.get('model', 'gpt-4-turbo-preview'),
            'temperature': api_config.get('temperature', 0.7),
            'max_tokens': api_config.get('max_tokens', 4000),
            'timeout': api_config.get('timeout', 300),
            'enable_ssl_verification': agent_config.get('enable_ssl_verification', True)
        }
    
    def get_api_config(self) -> Dict[str, Any]:
        """Get current API configuration"""
        return st.session_state.get('api_config', {})
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Get current UI configuration"""
        return st.session_state.get('ui_config', {})
    
    def get_agent_config(self) -> Dict[str, Any]:
        """Get current agent configuration"""
        return st.session_state.get('agent_config', {})
    
    def reset_to_defaults(self) -> None:
        """Reset all configuration to default values"""
        self._set_default_configuration()
    
    def export_configuration(self) -> Dict[str, Any]:
        """Export configuration for backup (excluding sensitive data)"""
        config = {
            'api_config': self.get_api_config().copy(),
            'ui_config': self.get_ui_config(),
            'agent_config': self.get_agent_config()
        }
        
        # Remove sensitive data
        if 'openai_api_key' in config['api_config']:
            config['api_config']['openai_api_key'] = '[REDACTED]'
        
        return config
    
    def import_configuration(self, config_data: Dict[str, Any]) -> bool:
        """Import configuration from backup data"""
        try:
            # Validate structure
            valid_sections = ['api_config', 'ui_config', 'agent_config']
            
            for section in config_data:
                if section not in valid_sections:
                    continue
                
                if section == 'api_config':
                    # Don't import API key from backup
                    api_config = config_data[section].copy()
                    if 'openai_api_key' in api_config:
                        del api_config['openai_api_key']
                    self.update_api_config(**api_config)
                elif section == 'ui_config':
                    self.update_ui_config(**config_data[section])
                elif section == 'agent_config':
                    self.update_agent_config(**config_data[section])
            
            return True
        except Exception as e:
            st.error(f"Error importing configuration: {str(e)}")
            return False
    
    def get_configuration_summary(self) -> Dict[str, str]:
        """Get a summary of current configuration for display"""
        api_config = self.get_api_config()
        ui_config = self.get_ui_config()
        agent_config = self.get_agent_config()
        
        # Mask API key for display
        api_key = api_config.get('openai_api_key', '')
        masked_key = f"{api_key[:8]}...{api_key[-4:]}" if len(api_key) > 12 else "Not Set"
        
        return {
            'API Key': masked_key,
            'Model': api_config.get('model', 'Not Set'),
            'Temperature': str(api_config.get('temperature', 'Not Set')),
            'Max Tokens': str(api_config.get('max_tokens', 'Not Set')),
            'Theme': ui_config.get('theme', 'default'),
            'Auto Refresh': 'Enabled' if ui_config.get('auto_refresh', False) else 'Disabled',
            'Debug Mode': 'Enabled' if ui_config.get('show_debug', False) else 'Disabled',
            'SSL Verification': 'Enabled' if agent_config.get('enable_ssl_verification', False) else 'Disabled'
        }