# Business Architect Agent

An intelligent business planning agent powered by LangGraph and OpenAI that generates comprehensive business plans from $0 to $1M with three strategic phases: Capitalization, Systematization, and Scaling.

## 🚀 Features

- **AI-Powered Planning**: Leverages GPT-4 to design complete business strategies
- **Three-Phase Roadmap**: 
  - Phase 1: $0 → $1,000 (Capitalization)
  - Phase 2: $1,000 → $10,000 (Systematization)  
  - Phase 3: $10,000 → $1,000,000 (Scaling)
- **Interactive Streamlit UI**: Real-time progress tracking and configuration
- **Secure by Default**: SSL verification enabled, configurable API settings
- **Progress Tracking**: Live updates as the agent generates your plan
- **Execution History**: Track and review all generated business plans

## 📋 Prerequisites

- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

## 🔧 Installation

1. **Clone the repository** (or navigate to project directory):
   ```bash
   cd c:\data-dev\business_architect_agent
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=sk-your-api-key-here
   ```

## 🎯 Usage

### Option 1: Streamlit Web Application (Recommended)

1. **Start the application**:
   ```bash
   cd streamlit_app
   streamlit run main.py
   ```

2. **Configure your API key**:
   - Navigate to the Configuration page
   - Enter your OpenAI API key
   - Click "Test API Connection" to verify
   - Save configuration

3. **Generate a business plan**:
   - Go to the Dashboard
   - Click "Generate Business Plan"
   - Watch the real-time progress
   - Review results when complete

### Option 2: Command Line Interface

1. **Set environment variable**:
   ```bash
   # Windows
   set OPENAI_API_KEY=sk-your-api-key-here
   
   # Linux/Mac
   export OPENAI_API_KEY=sk-your-api-key-here
   ```

2. **Run the agent**:
   ```bash
   python bootstrap_architect_agent.py
   ```

3. **View results**:
   - Results saved to `business_plan_output.json`

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | Your OpenAI API key | Required |
| `OPENAI_MODEL` | Model to use | `gpt-4-turbo-preview` |
| `OPENAI_TEMPERATURE` | Creativity level (0-2) | `0.7` |
| `OPENAI_MAX_TOKENS` | Max response length | `4000` |
| `OPENAI_TIMEOUT` | Request timeout (seconds) | `300` |
| `ENABLE_SSL_VERIFICATION` | SSL verification | `true` |

### UI Configuration

Access via Configuration page in Streamlit:
- **API Settings**: Key, model, temperature, tokens
- **Security**: SSL verification toggle
- **UI Preferences**: Theme, auto-refresh, debug mode

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_agent_integration.py -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html
```

## 📁 Project Structure

```
business_architect_agent/
├── bootstrap_architect_agent.py    # Core agent implementation
├── requirements.txt                 # Project dependencies
├── .env                            # Environment variables (create this)
├── streamlit_app/                  # Web application
│   ├── main.py                     # Streamlit entry point
│   ├── agent_wrapper.py            # Threading wrapper for agent
│   ├── components/                 # Reusable components
│   │   ├── config_manager.py      # Configuration management
│   │   └── session_manager.py     # Session state management
│   └── pages/                      # Application pages
│       ├── dashboard.py            # Main dashboard
│       ├── configuration.py        # Settings page
│       ├── history.py              # Execution history
│       └── results.py              # Results viewer
└── tests/                          # Test suite
    ├── test_agent_integration.py   # Agent tests
    └── test_streamlit_components.py # UI tests
```

## 🔒 Security Notes

- **SSL Verification**: Enabled by default for secure API communication
- **API Key Storage**: Never commit `.env` file to version control
- **Corporate Networks**: If behind a corporate proxy with custom certificates, you can disable SSL in Configuration → Security Settings

## 🐛 Troubleshooting

### Import Errors
```bash
# Ensure you're in the correct directory
cd c:\data-dev\business_architect_agent

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### SSL Certificate Errors
If you see SSL verification errors:
1. Go to Configuration → UI Preferences → Security Settings
2. Disable "Enable SSL Verification"
3. Note: Only do this in trusted corporate environments

### API Connection Failed
- Verify your API key is correct (starts with `sk-`)
- Check your OpenAI account has available credits
- Test connection in Configuration page

## 📊 Features by Phase

### Phase 1: Current Implementation ✅
- Class-based agent architecture
- Streamlit UI integration
- Real-time progress updates
- SSL security configuration
- Agent cancellation support
- Comprehensive testing

### Phase 2: Planned Features 🔄
- MongoDB persistence for execution history
- Pydantic validation for LLM outputs
- Rich results viewer with export (PDF, Word, JSON)
- Advanced history filtering and search
- Execution analytics dashboard

### Phase 3: Future Enhancements 🎯
- Multi-user support
- Business plan templates
- Integration with external data sources
- API for programmatic access

## 📝 License

[Add your license here]

## 🤝 Contributing

[Add contribution guidelines here]

## 📧 Support

For issues or questions:
- Open an issue on GitHub
- Review the walkthrough.md for detailed documentation

## 🎉 Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph)
- UI powered by [Streamlit](https://streamlit.io/)
- AI by [OpenAI](https://openai.com/)
