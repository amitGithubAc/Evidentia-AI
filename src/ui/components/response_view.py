"""Response display component for Streamlit UI."""

import streamlit as st
from typing import Dict, Any


def render_response(response: Dict[str, Any]):
    """Render query response with citations and metadata.
    
    Args:
        response: Query response dict from API
    """
    if not response:
        return
    
    # Header with confidence score
    confidence = response.get("confidence_score", 0.0)
    confidence_color = (
        "🟢" if confidence >= 0.9 else
        "🟡" if confidence >= 0.7 else
        "🟠" if confidence >= 0.5 else
        "🔴"
    )
    
    st.markdown("---")
    st.markdown(f"### {confidence_color} Response (Confidence: {confidence:.0%})")
    
    # Summary
    summary = response.get("summary", "")
    if summary:
        st.markdown("#### Summary")
        st.markdown(summary)
    
    # Citations
    citations = response.get("citations", [])
    if citations:
        st.markdown("#### 📚 Citations")
        
        for i, citation in enumerate(citations, 1):
            with st.expander(f"Citation [{i}] - {citation.get('document_title', 'Unknown')}", expanded=False):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"**Document:** {citation.get('document_title', 'Unknown')}")
                    st.markdown(f"**Excerpt:** {citation.get('excerpt', '')}")
                    
                    if citation.get('page_number'):
                        st.markdown(f"**Page:** {citation.get('page_number')}")
                
                with col2:
                    st.metric("Confidence", f"{citation.get('confidence_score', 0.0):.0%}")
                    
                    metadata = citation.get('metadata', {})
                    if metadata.get('domain'):
                        st.markdown(f"**Domain:** {metadata.get('domain')}")
                    if metadata.get('date_published'):
                        st.markdown(f"**Published:** {metadata.get('date_published')[:10]}")
    
    # Risk Indicators
    risk_indicators = response.get("risk_indicators", [])
    if risk_indicators:
        st.markdown("#### ⚠️ Risk Indicators")
        
        for risk in risk_indicators:
            severity = risk.get("severity", "low")
            severity_emoji = {
                "critical": "🔴",
                "high": "🟠",
                "medium": "🟡",
                "low": "🟢"
            }.get(severity, "⚪")
            
            st.markdown(
                f"{severity_emoji} **{risk.get('category', 'Unknown')}** ({severity.upper()})"
            )
            st.markdown(f"   {risk.get('description', '')}")
    
    # Reasoning Trace
    reasoning_trace = response.get("reasoning_trace")
    if reasoning_trace:
        with st.expander("🧠 Reasoning Trace", expanded=False):
            st.markdown(reasoning_trace)
    
    # Metadata
    metadata = response.get("metadata", {})
    if metadata:
        with st.expander("📊 Response Metadata", expanded=False):
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Retrieval Time", f"{metadata.get('retrieval_time_ms', 0)}ms")
            with col2:
                st.metric("Generation Time", f"{metadata.get('generation_time_ms', 0)}ms")
            with col3:
                st.metric("Sources Retrieved", metadata.get('sources_retrieved', 0))
            with col4:
                st.metric("Sources Used", metadata.get('sources_used', 0))
            
            if metadata.get('model_used'):
                st.caption(f"Model: {metadata.get('model_used')}")

