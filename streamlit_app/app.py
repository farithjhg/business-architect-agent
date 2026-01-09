"""
Reddit Business Discovery - Configuration & Control Panel
Streamlit app for configuring and managing AI agent executions
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime, time
import json
import subprocess
import os

# Add project to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / 'src'))

from reddit_business_discovery.config.settings import DEFAULT_SUBREDDITS
from reddit_business_discovery.storage.mongodb_storage import MongoDBStorage

st.set_page_config(
    page_title="Reddit Business Discovery - Control Panel",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 1rem;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        font-size: 16px;
        font-weight: 600;
        border-radius: 8px;
    }
    .stButton>button:hover {
        opacity: 0.9;
    }
    .execution-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'config' not in st.session_state:
    st.session_state.config = {
        'subreddits': {},
        'sort_method': 'hot',
        'posts_per_subreddit': 50
    }

# Initialize MongoDB storage
storage = MongoDBStorage()

# Header
st.title("🤖 Reddit Business Discovery")
st.markdown("**AI Agent Control Panel** - Configure and run automated business opportunity discovery")

# Sidebar - Quick Actions
with st.sidebar:
    st.header("⚡ Quick Actions")
    
    # MongoDB status
    if storage.is_connected():
        st.success("✅ MongoDB Connected")
    else:
        st.warning("⚠️ MongoDB Not Connected")
        st.caption("Running without persistence")
    
    st.markdown("---")
    
    # API Key status
    api_key_set = bool(os.getenv("OPENAI_API_KEY"))
    if api_key_set:
        st.success("✅ OpenAI API Key Set")
    else:
        st.error("❌ OpenAI API Key Not Set")
        st.caption("Add to .env file")
    
    st.markdown("---")
    
    st.info("""
    **How to use:**
    1. Select subreddits to analyze
    2. Configure parameters
    3. Run discovery manually or schedule
    4. View results in Reports tab
    """)

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📋 Configure Discovery", 
    "🚀 Run Now", 
    "📊 Execution History",
    "📄 Reports"
])

with tab1:
    st.header("Configure Reddit Analysis")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Select Subreddits by Category")
        
        selected_subreddits = []
        
        for category, subs in DEFAULT_SUBREDDITS.items():
            with st.expander(f"**{category}** ({len(subs)} subreddits)", expanded=False):
                # Select all checkbox
                select_all = st.checkbox(
                    f"Select all {category}",
                    key=f"select_all_{category}"
                )
                
                # Individual subreddit checkboxes
                cols = st.columns(2)
                for idx, sub in enumerate(subs):
                    with cols[idx % 2]:
                        if st.checkbox(
                            f"r/{sub}",
                            value=select_all,
                            key=f"sub_{sub}"
                        ):
                            selected_subreddits.append(sub)
        
        st.markdown("---")
        st.markdown(f"**Selected:** {len(selected_subreddits)} subreddits")
        
        if selected_subreddits:
            st.text_area(
                "Selected subreddits:",
                value=", ".join([f"r/{s}" for s in selected_subreddits]),
                height=100,
                disabled=True
            )
    
    with col2:
        st.subheader("Parameters")
        
        sort_method = st.selectbox(
            "Sort Method",
            ["hot", "new", "top", "rising"],
            help="How to sort Reddit posts"
        )
        
        posts_per_sub = st.slider(
            "Posts per Subreddit",
            min_value=10,
            max_value=100,
            value=50,
            step=10,
            help="Number of posts to analyze from each subreddit"
        )
        
        st.markdown("---")
        
        st.subheader("Estimated Analysis")
        total_posts = len(selected_subreddits) * posts_per_sub
        est_duration = len(selected_subreddits) * 3 + 5  # Rough estimate
        
        st.metric("Total Posts", total_posts)
        st.metric("Est. Duration", f"~{est_duration} min")
        
        # Save configuration
        st.session_state.config = {
            'subreddits': selected_subreddits,
            'sort_method': sort_method,
            'posts_per_subreddit': posts_per_sub
        }

with tab2:
    st.header("Run Business Discovery")
    
    config = st.session_state.config
    
    if not config.get('subreddits'):
        st.warning("⚠️ Please select at least one subreddit in the Configure tab")
    else:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Execution Preview")
            st.write(f"**Subreddits:** {len(config['subreddits'])}")
            st.write(f"**Sort Method:** {config['sort_method']}")
            st.write(f"**Posts per Subreddit:** {config['posts_per_subreddit']}")
            st.write(f"**Total Posts to Analyze:** {len(config['subreddits']) * config['posts_per_subreddit']}")
            
            st.markdown("---")
            
            # Execution button
            if st.button("🚀 Start Discovery Now", type="primary"):
                if not api_key_set:
                    st.error("❌ Please set your OPENAI_API_KEY in the .env file first!")
                else:
                    with st.spinner("Running AI agents... This may take several minutes."):
                        # Build command
                        cmd = [
                            "python",
                            "-m",
                            "reddit_business_discovery.main",
                            "--subreddits"
                        ] + config['subreddits'] + [
                            "--sort", config['sort_method'],
                            "--posts", str(config['posts_per_subreddit'])
                        ]
                        
                        st.info(f"Command: {' '.join(cmd)}")
                        
                        # Run in subprocess
                        try:
                            result = subprocess.run(
                                cmd,
                                cwd=str(project_root / "src"),
                                capture_output=True,
                                text=True,
                                timeout=1800  # 30 minute timeout
                            )
                            
                            if result.returncode == 0:
                                st.success("✅ Discovery completed successfully!")
                                st.text_area("Output:", result.stdout, height=300)
                            else:
                                st.error("❌ Discovery failed")
                                st.text_area("Error:", result.stderr, height=300)
                        
                        except subprocess.TimeoutExpired:
                            st.error("❌ Execution timed out (30 minutes)")
                        except Exception as e:
                            st.error(f"❌ Error running discovery: {e}")
        
        with col2:
            st.subheader("Quick Test")
            st.info("""
            Run a quick test with just 2 subreddits
            and 20 posts each to verify everything works.
            """)
            
            if st.button("🧪 Run Test Mode"):
                if not api_key_set:
                    st.error("❌ Please set your OPENAI_API_KEY first!")
                else:
                    with st.spinner("Running test..."):
                        cmd = [
                            "python",
                            "-m",
                            "reddit_business_discovery.main",
                            "--test"
                        ]
                        
                        try:
                            result = subprocess.run(
                                cmd,
                                cwd=str(project_root / "src"),
                                capture_output=True,
                                text=True,
                                timeout=600  # 10 minute timeout for test
                            )
                            
                            if result.returncode == 0:
                                st.success("✅ Test completed!")
                                with st.expander("View output"):
                                    st.text(result.stdout)
                            else:
                                st.error("❌ Test failed")
                                with st.expander("View error"):
                                    st.text(result.stderr)
                        
                        except Exception as e:
                            st.error(f"❌ Error: {e}")

with tab3:
    st.header("Execution History")
    
    if not storage.is_connected():
        st.warning("MongoDB not connected. Execution history not available.")
    else:
        # Fetch recent executions
        executions = storage.get_recent_executions(limit=20)
        
        if not executions:
            st.info("No executions found. Run your first discovery!")
        else:
            st.write(f"Showing last {len(executions)} executions")
            
            for exec_data in executions:
                status_emoji = {
                    'completed': '✅',
                    'running': '⏳',
                    'failed': '❌'
                }.get(exec_data.get('status', 'unknown'), '❓')
                
                with st.expander(
                    f"{status_emoji} {exec_data.get('execution_id', 'Unknown')} - "
                    f"{exec_data.get('timestamp', 'Unknown').strftime('%Y-%m-%d %H:%M:%S') if exec_data.get('timestamp') else 'Unknown'}"
                ):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.write("**Status:**", exec_data.get('status', 'Unknown'))
                        if exec_data.get('duration_seconds'):
                            st.write(f"**Duration:** {exec_data['duration_seconds']:.1f}s")
                    
                    with col2:
                        config = exec_data.get('config', {})
                        st.write(f"**Subreddits:** {len(config.get('subreddits', []))}")
                        st.write(f"**Posts/Sub:** {config.get('posts_per_subreddit', 'N/A')}")
                    
                    with col3:
                        st.write(f"**Sort:** {config.get('sort_method', 'N/A')}")
                    
                    if exec_data.get('error'):
                        st.error(f"Error: {exec_data['error']}")
                    
                    if exec_data.get('config', {}).get('subreddits'):
                        st.write("Subreddits:", ", ".join([f"r/{s}" for s in exec_data['config']['subreddits']]))

with tab4:
    st.header("Generated Reports")
    
    reports_dir = project_root / "reports"
    
    if reports_dir.exists():
        # List report files
        report_files = sorted(
            reports_dir.glob("business_opportunities_*.md"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        
        if not report_files:
            st.info("No reports generated yet. Run a discovery to create one!")
        else:
            st.write(f"Found {len(report_files)} reports")
            
            for report_file in report_files[:10]:  # Show last 10 reports
                file_time = datetime.fromtimestamp(report_file.stat().st_mtime)
                
                with st.expander(f"📄 {report_file.name} - {file_time.strftime('%Y-%m-%d %H:%M')}"):
                    try:
                        content = report_file.read_text(encoding='utf-8')
                        st.markdown(content)
                        
                        # Download button
                        st.download_button(
                            label="Download Report",
                            data=content,
                            file_name=report_file.name,
                            mime="text/markdown"
                        )
                    except Exception as e:
                        st.error(f"Error reading report: {e}")
    else:
        st.info("Reports directory not found. It will be created on first execution.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <strong>Reddit Business Discovery</strong> | Powered by CrewAI & OpenAI | 
    <a href='https://github.com/crewAIInc/crewAI' target='_blank'>CrewAI Documentation</a>
</div>
""", unsafe_allow_html=True)
