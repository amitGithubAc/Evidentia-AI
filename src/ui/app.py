"""Main Streamlit application for Evidentia AI."""

import streamlit as st
import logging
from src.ui.api_client import get_api_client
from src.ui.components.query_input import render_query_input
from src.ui.components.response_view import render_response
from src.ui.components.document_upload import render_document_upload
from src.ui.components.document_list import render_document_list

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Evidentia AI - Decision Support System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)


def check_api_connection():
    """Check if API is connected and show status."""
    api_client = get_api_client()
    health = api_client.health_check()
    
    if health:
        status = health.get("status", "unknown")
        if status == "healthy":
            st.sidebar.success("✅ API Connected")
        else:
            st.sidebar.warning(f"⚠️ API Status: {status}")
        
        # Show service statuses
        services = health.get("services", {})
        if services:
            st.sidebar.markdown("**Service Status:**")
            for service, status in services.items():
                emoji = "✅" if status == "available" else "❌"
                st.sidebar.caption(f"{emoji} {service.capitalize()}")
    else:
        st.sidebar.error("❌ API Not Connected")
        st.sidebar.markdown("""
        **Troubleshooting:**
        1. Ensure the API is running: `uvicorn src.api.main:app --reload`
        2. Check the API URL in settings
        3. Verify network connectivity
        """)


def render_sidebar():
    """Render sidebar with settings and navigation."""
    st.sidebar.title("🧠 Evidentia AI")
    st.sidebar.markdown("---")
    
    # API Configuration
    st.sidebar.subheader("⚙️ Settings")
    
    api_url = st.sidebar.text_input(
        "API URL",
        value=st.session_state.get("api_url", "http://localhost:8000"),
        help="Base URL of the FastAPI backend"
    )
    st.session_state.api_url = api_url
    
    # Update API client if URL changed
    if "api_client" in st.session_state:
        if st.session_state.api_client.base_url != api_url:
            del st.session_state.api_client
            get_api_client()
    
    st.sidebar.markdown("---")
    
    # API Connection Status
    check_api_connection()
    
    st.sidebar.markdown("---")
    
    # Navigation
    st.sidebar.subheader("📖 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["Query", "Upload Document", "Documents"],
        label_visibility="collapsed"
    )
    
    st.sidebar.markdown("---")
    
    # About
    st.sidebar.markdown("""
    **About Evidentia AI**
    
    Evidence-based intelligence platform powered by RAG.
    
    - 🔍 Semantic search
    - 📚 Citation-backed responses
    - 🎯 Confidence scoring
    - ⚠️ Risk indicators
    """)
    
    return page


def main():
    """Main application function."""
    # Header
    st.markdown('<p class="main-header">🧠 Evidentia AI</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="sub-header">Decision Support System with RAG</p>',
        unsafe_allow_html=True
    )
    
    # Sidebar
    page = render_sidebar()
    
    # Main content based on selected page
    if page == "Query":
        # Query interface
        response = render_query_input()
        
        # Display response if available
        if response:
            render_response(response)
    
    elif page == "Upload Document":
        render_document_upload()
    
    elif page == "Documents":
        render_document_list()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "Evidentia AI v1.0.0 | Evidence-Based Intelligence Platform"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

