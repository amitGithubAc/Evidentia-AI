"""Query input component for Streamlit UI."""

import streamlit as st
from src.ui.api_client import get_api_client


def render_query_input():
    """Render query input form."""
    st.header("🔍 Query Documents")
    st.markdown("Ask questions about your documents. Responses are evidence-based with citations.")
    
    # Query input
    query = st.text_area(
        "Enter your query:",
        height=100,
        placeholder="e.g., What are the GDPR data retention requirements?",
        help="Enter a question about your documents. The system will retrieve relevant evidence and generate a response."
    )
    
    # Filters
    with st.expander("🔧 Advanced Filters", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            domains = st.multiselect(
                "Domain",
                options=["Legal", "Finance", "Operations", "Compliance"],
                help="Filter by document domain"
            )
            
            risk_categories = st.text_input(
                "Risk Categories (comma-separated)",
                help="Filter by risk categories"
            )
        
        with col2:
            confidence_threshold = st.slider(
                "Confidence Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.7,
                step=0.05,
                help="Minimum confidence score required"
            )
            
            max_sources = st.slider(
                "Max Sources",
                min_value=1,
                max_value=20,
                value=5,
                help="Maximum number of sources to use"
            )
        
        include_reasoning = st.checkbox(
            "Include Reasoning Trace",
            value=False,
            help="Include detailed reasoning trace in response"
        )
    
    # Build filters and options
    filters = {}
    if domains:
        filters["domain"] = domains
    if risk_categories:
        filters["risk_category"] = [cat.strip() for cat in risk_categories.split(",") if cat.strip()]
    if confidence_threshold != 0.7:
        filters["confidence_threshold"] = confidence_threshold
    
    options = {
        "max_sources": max_sources,
        "include_reasoning": include_reasoning
    }
    
    # Query button
    if st.button("🔎 Query", type="primary", use_container_width=True):
        if not query or not query.strip():
            st.warning("⚠️ Please enter a query.")
            return None
        
        # Show loading
        with st.spinner("🔍 Searching documents and generating response..."):
            api_client = get_api_client()
            response = api_client.query(query=query.strip(), filters=filters if filters else None, options=options)
            
            if response:
                return response
        
        return None
    
    return None

