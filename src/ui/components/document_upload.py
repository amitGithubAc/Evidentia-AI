"""Document upload component for Streamlit UI."""

import streamlit as st
from src.ui.api_client import get_api_client


def render_document_upload():
    """Render document upload form."""
    st.header("📤 Upload Document")
    st.markdown("Upload PDF, DOCX, HTML, or TXT documents to your knowledge base.")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "html", "txt", "htm"],
        help="Supported formats: PDF, DOCX, HTML, TXT. Maximum file size: 50 MB"
    )
    
    if uploaded_file is not None:
        # Display file info
        file_size = len(uploaded_file.getvalue())
        file_size_mb = file_size / (1024 * 1024)
        
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"📄 **File:** {uploaded_file.name}")
        with col2:
            st.info(f"📊 **Size:** {file_size_mb:.2f} MB")
        
        # Upload button
        if st.button("⬆️ Upload Document", type="primary", use_container_width=True):
            with st.spinner("📤 Uploading and processing document..."):
                api_client = get_api_client()
                file_content = uploaded_file.getvalue()
                
                response = api_client.upload_document(
                    file_path=uploaded_file.name,
                    file_content=file_content
                )
                
                if response:
                    st.success(f"✅ Document uploaded successfully! Document ID: {response.get('id', 'N/A')}")
                    st.info(f"📄 **Status:** {response.get('status', 'unknown').upper()}")
                    # Auto-refresh after a short delay to show updated document list
                    st.balloons()  # Celebration effect
                    st.rerun()  # Refresh to show new document in list

