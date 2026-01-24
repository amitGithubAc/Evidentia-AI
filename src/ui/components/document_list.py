"""Document list component for Streamlit UI."""

import streamlit as st
from src.ui.api_client import get_api_client


def render_document_list():
    """Render document list with management options."""
    st.header("📚 Document Management")
    st.markdown("View and manage your uploaded documents.")
    
    # Action buttons
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    with col2:
        if st.button("⚙️ Reprocess All Pending", use_container_width=True, type="secondary"):
            with st.spinner("Reprocessing pending documents..."):
                api_client = get_api_client()
                response = api_client.reprocess_all_pending()
                if response:
                    st.success(f"✅ Reprocessed {len(response)} document(s)")
                    st.rerun()
                else:
                    st.error("❌ Failed to reprocess documents. Check backend logs for errors.")
    
    # Fetch documents
    with st.spinner("Loading documents..."):
        api_client = get_api_client()
        documents = api_client.list_documents(limit=100)
    
    if documents is None:
        st.warning("⚠️ Could not load documents. Please check your API connection.")
        return
    
    if not documents:
        st.info("📭 No documents found. Upload a document to get started!")
        return
    
    # Show status summary
    status_counts = {}
    for doc in documents:
        status = doc.get("status", "unknown")
        status_counts[status] = status_counts.get(status, 0) + 1
    
    if status_counts.get("pending", 0) > 0 or status_counts.get("failed", 0) > 0:
        pending = status_counts.get("pending", 0)
        failed = status_counts.get("failed", 0)
        st.warning(f"⚠️ {pending} document(s) pending, {failed} failed. Click 'Reprocess All Pending' to process them.")
    
    # Display documents
    st.markdown(f"**Found {len(documents)} document(s)**")
    
    for doc in documents:
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
            
            with col1:
                status_emoji = {
                    "pending": "⏳",
                    "processing": "⚙️",
                    "indexed": "✅",
                    "failed": "❌"
                }.get(doc.get("status", "pending"), "❓")
                
                st.markdown(f"### {status_emoji} {doc.get('title', 'Unknown')}")
                
                metadata = doc.get("metadata", {})
                if metadata.get("domain"):
                    st.caption(f"Domain: {metadata.get('domain')}")
                if metadata.get("author"):
                    st.caption(f"Author: {metadata.get('author')}")
            
            with col2:
                st.caption("**Status**")
                status = doc.get("status", "unknown").upper()
                if status == "INDEXED":
                    st.success(status)
                elif status == "PENDING":
                    st.warning(status)
                elif status == "FAILED":
                    st.error(status)
                else:
                    st.info(status)
            
            with col3:
                st.caption("**Type**")
                st.markdown(doc.get("file_type", "unknown").upper())
            
            with col4:
                doc_id = doc.get("id")
                doc_status = doc.get("status", "unknown")
                if doc_status in ["pending", "failed"]:
                    if st.button("🔄 Reprocess", key=f"reprocess_{doc_id}", use_container_width=True):
                        with st.spinner("Reprocessing document..."):
                            api_client = get_api_client()
                            response = api_client.reprocess_document(doc_id)
                            if response:
                                st.success("✅ Document reprocessed!")
                                st.rerun()
                            else:
                                st.error("❌ Failed to reprocess document. Check backend logs for errors.")
            
            with col5:
                doc_id = doc.get("id")
                if st.button("🗑️ Delete", key=f"delete_{doc_id}", use_container_width=True):
                    with st.spinner("Deleting document..."):
                        api_client = get_api_client()
                        if api_client.delete_document(doc_id):
                            st.success("✅ Document deleted!")
                            st.rerun()
            
            # Document details
            with st.expander("📋 Details", expanded=False):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**ID:** `{doc.get('id')}`")
                    st.markdown(f"**Uploaded:** {doc.get('uploaded_at', 'N/A')}")
                    if doc.get("indexed_at"):
                        st.markdown(f"**Indexed:** {doc.get('indexed_at')}")
                
                with col2:
                    metadata = doc.get("metadata", {})
                    if metadata.get("page_count"):
                        st.metric("Pages", metadata.get("page_count"))
                    if metadata.get("word_count"):
                        st.metric("Words", metadata.get("word_count"))
                    if metadata.get("risk_categories"):
                        st.markdown(f"**Risk Categories:** {', '.join(metadata.get('risk_categories', []))}")
                
                # Full metadata
                st.json(doc)
            
            st.markdown("---")

