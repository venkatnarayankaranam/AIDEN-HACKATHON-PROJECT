"""
Multi-Agent Document Intelligence System - Streamlit App
Powered by LangGraph for agent orchestration with image analysis.
"""

import streamlit as st
import json
from pathlib import Path

# Import the LangGraph orchestrator and hash function
from orchestrator import LangGraphOrchestrator
from document_processor import calculate_file_hash

# Page configuration
st.set_page_config(
    page_title="Document Intelligence | LangGraph + Streamlit",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    /* Main styling */
    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 100%);
    }
    
    /* Headers */
    h1 {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800 !important;
    }
    
    /* Cards styling */
    .stExpander {
        background-color: rgba(26, 26, 37, 0.8) !important;
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
        border-radius: 16px !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        background: linear-gradient(135deg, #6366f1, #a855f7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background-color: rgba(26, 26, 37, 0.5);
        border-radius: 16px;
        padding: 1rem;
    }
    
    /* Success/info boxes */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 12px !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 40px rgba(99, 102, 241, 0.4);
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #12121a 0%, #1a1a2e 100%);
    }
    
    /* JSON display */
    .stJson {
        background-color: rgba(26, 26, 37, 0.8) !important;
        border-radius: 12px !important;
    }
</style>
""", unsafe_allow_html=True)

# Cache file path for persistent storage (for analysis results)
CACHE_FILE = Path(__file__).parent / "analysis_cache.json"


def load_analysis_cache() -> dict:
    """Load analysis cache from JSON file."""
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_analysis_cache(cache: dict):
    """Save analysis cache to JSON file."""
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"Warning: Could not save cache: {e}")


# Initialize session state
if 'result' not in st.session_state:
    st.session_state.result = None
if 'processed' not in st.session_state:
    st.session_state.processed = False
if 'analysis_cache' not in st.session_state:
    st.session_state.analysis_cache = load_analysis_cache()  # Load from file on startup
if 'last_hash' not in st.session_state:
    st.session_state.last_hash = None

# Sidebar removed for cleaner UI

# Main Header
st.markdown("# 🤖 Document Intelligence")
st.markdown("#### Multi-Agent AI System powered by **Streamlit** + **LangGraph** + **OpenAI Vision**")
st.markdown("---")

col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    st.markdown("### 📄 Upload Document")
    uploaded_file = st.file_uploader(
        "Drop your file here or click to browse",
        type=['pdf', 'docx', 'txt', 'vtt'],
        help="Supports PDF, DOCX, TXT, VTT files with image analysis"
    )
    
    if uploaded_file:
        st.success(f"✅ **{uploaded_file.name}** ({uploaded_file.size / 1024:.1f} KB)")

st.markdown("---")

col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])

with col_btn2:
    process_btn = st.button("🚀 Analyze Document", use_container_width=True, type="primary")

# Processing Logic
if process_btn:
    if uploaded_file is None:
        st.error("❌ Please upload a file to analyze")
    else:
        with st.spinner("🔄 Running LangGraph agent workflow..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                file_bytes = uploaded_file.getvalue()
                file_hash = calculate_file_hash(file_bytes)
                filename = uploaded_file.name
                
                # Check if analysis already in cache
                if file_hash in st.session_state.analysis_cache:
                    status_text.text("⚡ Cache hit! Using cached analysis results...")
                    progress_bar.progress(100)
                    
                    result = st.session_state.analysis_cache[file_hash]
                    st.session_state.result = result
                    st.session_state.processed = True
                    st.session_state.last_hash = file_hash
                    
                    st.success("⚡ **Cache Hit!** Using previously analyzed results.")
                    st.info(f"🔑 File Hash: `{file_hash[:16]}...`")
                else:
                    orchestrator = LangGraphOrchestrator(chunk_size=4000)
                    
                    status_text.text("📥 Loading document...")
                    progress_bar.progress(10)
                    
                    status_text.text("🔀 Starting LangGraph workflow...")
                    progress_bar.progress(25)
                    
                    status_text.text("📝 Node: Summary Agent processing...")
                    progress_bar.progress(40)
                    
                    result = orchestrator.process_bytes(file_bytes, filename)
                    
                    status_text.text("✅ Node: Action Agent processing...")
                    progress_bar.progress(60)
                    
                    status_text.text("⚠️ Node: Risk Agent processing...")
                    progress_bar.progress(80)
                    
                    status_text.text("🔀 Node: Merger validating outputs...")
                    progress_bar.progress(90)
                    
                    # Store result in session state and cache
                    st.session_state.result = result
                    st.session_state.processed = True
                    st.session_state.analysis_cache[file_hash] = result  # Cache the analysis
                    st.session_state.last_hash = file_hash
                    
                    # Save analysis cache to file for persistence
                    save_analysis_cache(st.session_state.analysis_cache)
                    
                    progress_bar.progress(100)
                    status_text.text("✨ LangGraph workflow complete!")
                    
                    st.success("🎉 Document analyzed and cached successfully!")
                    st.info(f"🔑 File Hash: `{file_hash[:16]}...` (saved to cache)")
                    
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                import traceback
                st.code(traceback.format_exc())
                progress_bar.empty()
                status_text.empty()

# Display Results
if st.session_state.result:
    result = st.session_state.result
    
    st.markdown("---")
    st.markdown("## ✨ Analysis Results")
    
    # Metrics Row
    col_m1, col_m2, col_m3 = st.columns(3)
    
    with col_m1:
        decisions_count = len(result.get('summary', {}).get('key_decisions', []))
        st.metric("📋 Key Decisions", decisions_count)
    
    with col_m2:
        actions_count = len(result.get('action_items', []))
        st.metric("✅ Action Items", actions_count)
    
    with col_m3:
        risks_count = len(result.get('risks_and_open_issues', []))
        st.metric("⚠️ Risks/Issues", risks_count)
    
    st.markdown("---")
    
    # Tabs for results
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Summary", "✅ Action Items", "⚠️ Risks & Issues", "📥 Raw JSON"])
    
    # Summary Tab
    with tab1:
        summary = result.get('summary', {})
        
        st.markdown("### Overview")
        overview = summary.get('overview', 'No overview extracted')
        st.info(overview if overview else "No overview extracted")
        
        st.markdown("### 🎯 Key Decisions")
        decisions = summary.get('key_decisions', [])
        if decisions:
            for decision in decisions:
                st.markdown(f"• {decision}")
        else:
            st.caption("No key decisions identified")
        
        st.markdown("### 🔒 Constraints")
        constraints = summary.get('constraints', [])
        if constraints:
            for constraint in constraints:
                st.markdown(f"• {constraint}")
        else:
            st.caption("No constraints identified")
    
    # Action Items Tab
    with tab2:
        actions = result.get('action_items', [])
        
        if actions:
            for action in actions:
                desc = action.get('description', 'No description')
                desc_preview = desc[:80] + "..." if len(desc) > 80 else desc
                
                with st.expander(f"**{action.get('task_id', 'N/A')}**: {desc_preview}", expanded=False):
                    st.markdown(f"**Description:** {desc}")
                    
                    col_a1, col_a2, col_a3 = st.columns(3)
                    
                    with col_a1:
                        owner = action.get('owner') or 'Not assigned'
                        st.markdown(f"👤 **Owner:** {owner}")
                    
                    with col_a2:
                        deadline = action.get('deadline') or 'Not specified'
                        st.markdown(f"📅 **Deadline:** {deadline}")
                    
                    with col_a3:
                        confidence = action.get('confidence', 'medium')
                        emoji = {"high": "🟢", "medium": "🟡", "low": "🔴"}.get(confidence, "🟡")
                        st.markdown(f"{emoji} **Confidence:** {confidence.upper()}")
                    
                    if action.get('dependency'):
                        st.markdown(f"🔗 **Dependency:** {action['dependency']}")
        else:
            st.info("No action items identified in the document")
    
    # Risks Tab
    with tab3:
        risks = result.get('risks_and_open_issues', [])
        
        if risks:
            for risk in risks:
                severity = risk.get('severity', 'medium')
                emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(severity, "🟡")
                risk_type = risk.get('type', 'risk')
                type_emoji = {"risk": "⚠️", "open_question": "❓", "assumption": "💭"}.get(risk_type, "📌")
                
                desc = risk.get('description', 'No description')
                desc_preview = desc[:80] + "..." if len(desc) > 80 else desc
                
                with st.expander(f"{emoji} **{risk.get('issue_id', 'N/A')}**: {desc_preview}", expanded=False):
                    st.markdown(f"**Description:** {desc}")
                    
                    col_r1, col_r2, col_r3 = st.columns(3)
                    
                    with col_r1:
                        st.markdown(f"{type_emoji} **Type:** {risk_type.replace('_', ' ').title()}")
                    
                    with col_r2:
                        st.markdown(f"{emoji} **Severity:** {severity.upper()}")
                    
                    with col_r3:
                        impact = risk.get('impacted_area', 'general')
                        st.markdown(f"📍 **Impact Area:** {impact.title()}")
        else:
            st.info("No risks or open issues identified in the document")
    
    # Raw JSON Tab
    with tab4:
        st.markdown("### 📥 Download Results")
        
        json_str = json.dumps(result, indent=2, ensure_ascii=False)
        
        st.download_button(
            label="📥 Download JSON",
            data=json_str,
            file_name="document_intelligence_results.json",
            mime="application/json",
            use_container_width=True
        )
        
        st.markdown("### Raw JSON Output")
        st.json(result)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "<b></b><b></b> <b></b>"
    "</div>",
    unsafe_allow_html=True
)
