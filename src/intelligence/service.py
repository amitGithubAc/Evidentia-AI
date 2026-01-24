"""Intelligence service for LLM-based response generation."""

import logging
import re
from typing import List, Optional, Dict, Any
from datetime import datetime
from src.core.models import Evidence, Citation, RiskIndicator, DocumentMetadata
from src.api.config import settings

logger = logging.getLogger(__name__)


class IntelligenceService:
    """Service for generating evidence-based responses using LLM."""
    
    def __init__(self):
        """Initialize intelligence service."""
        logger.info("Initializing IntelligenceService...")
        self.anthropic_api_key = settings.anthropic_api_key
        self.model = settings.anthropic_model
        
        if not self.anthropic_api_key:
            logger.warning("Anthropic API key not found. Response generation will fail.")
            self.client = None
        else:
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=self.anthropic_api_key)
                logger.info(f"IntelligenceService initialized with model: {self.model}")
            except ImportError:
                logger.error("anthropic package not installed. Install with: pip install anthropic")
                self.client = None
            except Exception as e:
                logger.error(f"Failed to initialize Anthropic client: {str(e)}")
                self.client = None
    
    def _build_prompt(
        self,
        query: str,
        evidences: List[Evidence]
    ) -> str:
        """Build prompt for LLM with evidence."""
        prompt = """You are an evidence-based intelligence assistant. Your role is to answer questions using ONLY the provided evidence. 

CRITICAL RULES:
1. Base your answer ONLY on the provided evidence
2. Cite sources using [1], [2], [3] format immediately after each claim
3. If evidence is insufficient, state that clearly
4. Do NOT make up information or guess
5. Do NOT use knowledge outside the provided evidence

Question: {query}

Evidence:
""".format(query=query)
        
        for i, evidence in enumerate(evidences, 1):
            prompt += f"\n[Source {i}]\n"
            prompt += f"Document: {evidence.document_metadata.source or 'Unknown'}\n"
            if evidence.document_metadata.author:
                prompt += f"Author: {evidence.document_metadata.author}\n"
            if evidence.document_metadata.date_published:
                prompt += f"Date: {evidence.document_metadata.date_published}\n"
            prompt += f"Relevance: {evidence.relevance_score:.2f}\n"
            prompt += f"Content:\n{evidence.chunk.text}\n"
            prompt += "---\n"
        
        prompt += """
Instructions:
1. Answer the question using ONLY the evidence provided above
2. Cite sources using [1], [2], [3] format after each claim
3. If the evidence doesn't fully answer the question, state what can be answered and what cannot
4. Format your response in clear, professional language

Answer:"""
        
        return prompt
    
    def _extract_citations(
        self,
        response_text: str,
        evidences: List[Evidence]
    ) -> List[Citation]:
        """Extract citations from LLM response."""
        citations = []
        citation_pattern = r'\[(\d+)\]'
        matches = list(re.finditer(citation_pattern, response_text))
        
        if not matches:
            return citations
        
        # Map citation numbers to evidence indices
        citation_map = {}
        for match in matches:
            citation_num = int(match.group(1))
            if citation_num not in citation_map:
                # Map to evidence (citation_num - 1, since citations start at 1)
                evidence_idx = citation_num - 1
                if 0 <= evidence_idx < len(evidences):
                    citation_map[citation_num] = evidence_idx
        
        # Create Citation objects
        for citation_num, evidence_idx in citation_map.items():
            evidence = evidences[evidence_idx]
            
            # Extract excerpt (200 char max)
            excerpt = evidence.chunk.text[:200]
            if len(evidence.chunk.text) > 200:
                excerpt += "..."
            
            citation = Citation(
                id=f"cit_{citation_num}",
                document_id=evidence.chunk.document_id,
                document_title=evidence.document_metadata.source or "Unknown",
                chunk_id=evidence.chunk.id,
                excerpt=excerpt,
                page_number=evidence.chunk.metadata.page_number,
                confidence_score=evidence.relevance_score,
                retrieved_at=evidence.retrieved_at,
                metadata=evidence.document_metadata
            )
            citations.append(citation)
        
        return citations
    
    async def generate_response(
        self,
        query: str,
        evidences: List[Evidence],
        include_reasoning: bool = False
    ) -> Dict[str, Any]:
        """
        Generate evidence-based response.
        
        Args:
            query: Query string
            evidences: List of evidence to use for generation
            include_reasoning: Whether to include reasoning trace
            
        Returns:
            Dictionary with 'summary', 'citations', 'risk_indicators', 'reasoning_trace'
        """
        if not self.client:
            logger.error("Anthropic client not initialized")
            return {
                "summary": "Error: Anthropic API key not configured. Please set ANTHROPIC_API_KEY environment variable.",
                "citations": [],
                "risk_indicators": [],
                "reasoning_trace": None
            }
        
        if not evidences:
            return {
                "summary": "No evidence available to generate a response.",
                "citations": [],
                "risk_indicators": [],
                "reasoning_trace": None
            }
        
        logger.info(f"Generating response for query: {query[:100]}...")
        
        try:
            # Build prompt
            prompt = self._build_prompt(query, evidences)
            
            # Call Anthropic API
            message = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Extract response text
            response_text = ""
            if message.content:
                for content_block in message.content:
                    if hasattr(content_block, 'text'):
                        response_text += content_block.text
                    elif isinstance(content_block, str):
                        response_text += content_block
            
            if not response_text:
                raise ValueError("Empty response from LLM")
            
            logger.info(f"Generated response: {len(response_text)} characters")
            
            # Extract citations
            citations = self._extract_citations(response_text, evidences)
            
            # Extract risk indicators (basic implementation - can be enhanced)
            risk_indicators = []
            risk_categories = set()
            for evidence in evidences:
                risk_categories.update(evidence.document_metadata.risk_categories)
            
            for category in risk_categories:
                # Find supporting citations
                supporting_citations = [
                    cit.id for cit in citations
                    if category in cit.metadata.risk_categories
                ]
                
                if supporting_citations:
                    risk_indicators.append(
                        RiskIndicator(
                            category=category,
                            severity="medium",  # Default - can be enhanced with analysis
                            description=f"Risk category identified: {category}",
                            supporting_citation_ids=supporting_citations
                        )
                    )
            
            return {
                "summary": response_text,
                "citations": citations,
                "risk_indicators": risk_indicators,
                "reasoning_trace": "Retrieved and analyzed evidence from documents" if include_reasoning else None
            }
            
        except Exception as e:
            logger.error(f"Failed to generate response: {str(e)}", exc_info=True)
            return {
                "summary": f"Error generating response: {str(e)}",
                "citations": [],
                "risk_indicators": [],
                "reasoning_trace": None
            }
