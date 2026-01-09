"""
Configuration page for Streamlit Business Architect Agent
Handles API keys, model parameters, and application settings
"""

import streamlit as st
from components.config_manager import ConfigManager

def render_configuration_page():
    """Render the configuration page"""
    st.header("⚙️ Configuration")
    st.markdown("Configure your API keys, model parameters, and application settings.")
    
    config_manager = ConfigManager()
    
    # Configuration tabs
    tab1, tab2, tab3 = st.tabs(["🔑 API Configuration", "🎛️ Model Settings", "🎨 UI Preferences"])
    
    with tab1:
        render_api_configuration(config_manager)
    
    with tab2:
        render_model_configuration(config_manager)
    
    with tab3:
        render_ui_configuration(config_manager)
    
    # Save configuration
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("💾 Save Configuration", type="primary"):
            if config_manager.save_configuration():
                st.success("Configuration saved successfully!")
            else:
                st.error("Failed to save configuration")
    
    with col2:
        if st.button("🔄 Reset to Defaults"):
            config_manager.reset_to_defaults()
            st.success("Configuration reset to defaults")
            st.rerun()
    
    with col3:
        if st.button("📋 View Summary"):
            show_configuration_summary(config_manager)

def render_api_configuration(config_manager: ConfigManager):
    """Render API configuration section"""
    st.markdown("### OpenAI API Configuration")
    
    api_config = config_manager.get_api_config()
    
    # API Key input
    current_key = api_config.get('openai_api_key', '')
    api_key = st.text_input(
        "OpenAI API Key",
        value=current_key,
        type="password",
        help="Your OpenAI API key (starts with 'sk-')",
        placeholder="sk-..."
    )
    
    if api_key != current_key:
        config_manager.update_api_config(openai_api_key=api_key)
        st.session_state.api_key = api_key  # Update legacy session state
    
    # Validation
    validation = config_manager.validate_api_configuration()
    
    if not validation['valid']:
        for error in validation['errors']:
            st.error(f"❌ {error}")
    
    for warning in validation['warnings']:
        st.warning(f"⚠️ {warning}")
    
    if validation['valid'] and api_key:
        st.success("✅ API configuration is valid")
    
    # Test connection button
    if api_key and validation['valid']:
        if st.button("🧪 Test API Connection"):
            test_api_connection(api_key)

def render_model_configuration(config_manager: ConfigManager):
    """Render model configuration section"""
    st.markdown("### Model Parameters")
    
    api_config = config_manager.get_api_config()
    
    # Model selection
    model_options = config_manager.get_model_options()
    current_model = api_config.get('model', 'gpt-4-turbo-preview')
    
    model_labels = [opt['label'] for opt in model_options]
    model_values = [opt['value'] for opt in model_options]
    
    try:
        current_index = model_values.index(current_model)
    except ValueError:
        current_index = 0
    
    selected_model_index = st.selectbox(
        "Model",
        range(len(model_options)),
        index=current_index,
        format_func=lambda x: f"{model_options[x]['label']} - {model_options[x]['description']}"
    )
    
    selected_model = model_values[selected_model_index]
    if selected_model != current_model:
        config_manager.update_api_config(model=selected_model)
    
    # Temperature
    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=2.0,
        value=float(api_config.get('temperature', 0.7)),
        step=0.1,
        help="Controls randomness in responses (0.0 = deterministic, 2.0 = very random)"
    )
    
    if temperature != api_config.get('temperature'):
        config_manager.update_api_config(temperature=temperature)
    
    # Max tokens
    max_tokens = st.number_input(
        "Max Tokens",
        min_value=100,
        max_value=8000,
        value=int(api_config.get('max_tokens', 4000)),
        step=100,
        help="Maximum number of tokens in the response"
    )
    
    if max_tokens != api_config.get('max_tokens'):
        config_manager.update_api_config(max_tokens=max_tokens)
    
    # Timeout
    timeout = st.number_input(
        "Timeout (seconds)",
        min_value=30,
        max_value=1800,
        value=int(api_config.get('timeout', 300)),
        step=30,
        help="Request timeout in seconds"
    )
    
    if timeout != api_config.get('timeout'):
        config_manager.update_api_config(timeout=timeout)

def render_ui_configuration(config_manager: ConfigManager):
    """Render UI configuration section"""
    st.markdown("### User Interface Preferences")
    
    ui_config = config_manager.get_ui_config()
    
    # Theme selection
    theme = st.selectbox(
        "Theme",
        ["default", "dark", "light"],
        index=["default", "dark", "light"].index(ui_config.get('theme', 'default')),
        help="Application theme (requires restart to take effect)"
    )
    
    if theme != ui_config.get('theme'):
        config_manager.update_ui_config(theme=theme)
    
    # Auto refresh
    auto_refresh = st.checkbox(
        "Auto Refresh Progress",
        value=ui_config.get('auto_refresh', True),
        help="Automatically refresh progress during agent execution"
    )
    
    if auto_refresh != ui_config.get('auto_refresh'):
        config_manager.update_ui_config(auto_refresh=auto_refresh)
    
    # Debug mode
    show_debug = st.checkbox(
        "Debug Mode",
        value=ui_config.get('show_debug', False),
        help="Show debug information and detailed logs"
    )
    
    if show_debug != ui_config.get('show_debug'):
        config_manager.update_ui_config(show_debug=show_debug)
        st.session_state.show_debug = show_debug
    
    # Results per page
    results_per_page = st.number_input(
        "Results per Page",
        min_value=5,
        max_value=50,
        value=int(ui_config.get('results_per_page', 10)),
        step=5,
        help="Number of results to show per page in history"
    )
    
    if results_per_page != ui_config.get('results_per_page'):
        config_manager.update_ui_config(results_per_page=results_per_page)
    
    # Auto save results
    auto_save = st.checkbox(
        "Auto Save Results",
        value=ui_config.get('auto_save_results', True),
        help="Automatically save business plan results to file"
    )
    
    if auto_save != ui_config.get('auto_save_results'):
        config_manager.update_ui_config(auto_save_results=auto_save)
    
    # SSL Verification (Agent Setting)
    st.markdown("---")
    st.markdown("### 🔒 Security Settings")
    
    agent_config = config_manager.get_agent_config()
    
    enable_ssl = st.checkbox(
        "Enable SSL Verification",
        value=agent_config.get('enable_ssl_verification', True),
        help="Enable SSL certificate verification for API requests (recommended for security)"
    )
    
    if not enable_ssl:
        st.warning("⚠️ SSL verification is disabled. Your API communications may be vulnerable to MITM attacks. Only disable this in trusted corporate environments with custom certificates.")
    
    if enable_ssl != agent_config.get('enable_ssl_verification'):
        config_manager.update_agent_config(enable_ssl_verification=enable_ssl)

def test_api_connection(api_key: str):
    """Test API connection with the provided key using real OpenAI API call"""
    try:
        st.info("🧪 Testing API connection...")
        
        # Import OpenAI client
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage
        
        # Get SSL setting
        config_manager = ConfigManager()
        agent_config = config_manager.get_agent_config()
        enable_ssl = agent_config.get('enable_ssl_verification', True)
        
        # Create HTTP client
        import httpx
        http_client = httpx.Client(verify=enable_ssl, timeout=10)
        
        # Create test LLM instance
        test_llm = ChatOpenAI(
            api_key=api_key,
            model="gpt-3.5-turbo",  # Use cheaper model for testing
            temperature=0,
            max_tokens=10,
            http_client=http_client
        )
        
        # Make test call
        response = test_llm.invoke([HumanMessage(content="Say 'test successful'")])
        
        if response and response.content:
            st.success("✅ API connection successful! Response received from OpenAI.")
            if st.session_state.get('show_debug', False):
                st.code(response.content)
        else:
            st.warning("⚠️ API connection succeeded but received empty response")
            
    except Exception as e:
        st.error(f"❌ API connection failed: {str(e)}")
        if st.session_state.get('show_debug', False):
            st.exception(e)

def show_configuration_summary(config_manager: ConfigManager):
    """Show configuration summary"""
    st.markdown("### 📋 Configuration Summary")
    
    summary = config_manager.get_configuration_summary()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### API & Model")
        for key in ['API Key', 'Model', 'Temperature', 'Max Tokens']:
            if key in summary:
                st.markdown(f"**{key}:** {summary[key]}")
    
    with col2:
        st.markdown("#### UI & Preferences")
        for key in ['Theme', 'Auto Refresh', 'Debug Mode', 'SSL Verification']:
            if key in summary:
                st.markdown(f"**{key}:** {summary[key]}")
    
    # Export/Import configuration
    st.markdown("---")
    st.markdown("#### Backup & Restore")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📤 Export Configuration"):
            config_data = config_manager.export_configuration()
            st.download_button(
                "Download Configuration",
                data=str(config_data),
                file_name="business_architect_config.json",
                mime="application/json"
            )
    
    with col2:
        uploaded_file = st.file_uploader(
            "📥 Import Configuration",
            type=['json'],
            help="Upload a previously exported configuration file"
        )
        
        if uploaded_file is not None:
            try:
                import json
                config_data = json.load(uploaded_file)
                if config_manager.import_configuration(config_data):
                    st.success("Configuration imported successfully!")
                    st.rerun()
            except Exception as e:
                st.error(f"Failed to import configuration: {str(e)}")