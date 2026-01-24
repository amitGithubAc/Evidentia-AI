# rag-architecture.md - RAG Ruleset

**Status**: ACTIVE | **Version**: 1.0 | **Last Updated**: 2025-01-06  
**Purpose**: Detailed RAG implementation rules for chunking, retrieval, citations, and confidence scoring.

**Related Documents**:
- [`claude.md`](claude.md) - AI Constitution (evidence-only principle)
- [`data-model.md`](data-model.md) - Chunk, Evidence, and Citation schemas
- [`PROMPT_BACKEND.md`](PROMPT_BACKEND.md) - Backend implementation patterns
- [`evaluation.md`](evaluation.md) - Quality metrics and thresholds

---

## OVERVIEW

This document defines the **RAG architecture** for Evidentia AI. It specifies chunking strategies, retrieval methods, citation rules, and confidence scoring formulas. **All RAG implementation must follow these rules.**

**Consult this document** when implementing ingestion, retrieval, or generation logic.

---

## CHUNKING STRATEGIES

### Allowed Strategies

#### 1. Fixed-Size Chunking (Baseline)
**Purpose**: Simple, predictable chunking for initial implementation.

**Parameters**:
- Chunk size: 500 tokens (default, configurable)
- Overlap: 50 tokens (default, configurable)
- Minimum chunk size: 100 tokens (enforced)
- Maximum chunk size: 1000 tokens (enforced)

**Rules**:
- Split text into fixed-size chunks with overlap
- Preserve document structure metadata (page, section)
- Store bidirectional links (previous/next chunk IDs)
- Never split in the middle of a sentence (if possible)

**Implementation**:
```python
def chunk_fixed_size(text: str, chunk_size: int = 500, overlap: int = 50) -> List[Chunk]:
    """Chunk text into fixed-size pieces with overlap."""
    chunks = []
    start = 0
    
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk_text = text[start:end]
        
        # Try to avoid splitting mid-sentence
        if end < len(text):
            last_period = chunk_text.rfind('.')
            if last_period > chunk_size * 0.8:  # If period in last 20%
                end = start + last_period + 1
                chunk_text = text[start:end]
        
        chunk = Chunk(
            text=chunk_text,
            metadata=ChunkMetadata(
                char_start=start,
                char_end=end,
                chunk_index=len(chunks)
            )
        )
        chunks.append(chunk)
        start = end - overlap
    
    return chunks
```

#### 2. Semantic Chunking (Advanced)
**Purpose**: Split on semantic boundaries (headers, paragraphs, sections).

**Parameters**:
- Split on: Headers (H1, H2, H3), paragraph breaks, section markers
- Minimum chunk size: 100 tokens (enforced)
- Maximum chunk size: 1000 tokens (enforced)

**Rules**:
- Preserve section hierarchy (parent section in metadata)
- Never split within a paragraph
- Preserve section titles in metadata
- Link chunks within same section

**Implementation**:
```python
def chunk_semantic(document: Document) -> List[Chunk]:
    """Chunk document on semantic boundaries."""
    chunks = []
    current_section = None
    current_text = []
    
    for element in document.elements:  # Parsed document structure
        if element.type == "header":
            # Save previous section as chunk
            if current_text:
                chunk = Chunk(
                    text="\n".join(current_text),
                    metadata=ChunkMetadata(
                        section_title=current_section,
                        chunk_index=len(chunks)
                    )
                )
                chunks.append(chunk)
                current_text = []
            
            current_section = element.text
        else:
            current_text.append(element.text)
    
    # Save final chunk
    if current_text:
        chunk = Chunk(
            text="\n".join(current_text),
            metadata=ChunkMetadata(
                section_title=current_section,
                chunk_index=len(chunks)
            )
        )
        chunks.append(chunk)
    
    return chunks
```

#### 3. Hybrid Chunking (Recommended)
**Purpose**: Combine semantic boundaries with size limits.

**Parameters**:
- Prefer semantic boundaries (headers, paragraphs)
- Fall back to fixed-size if section too large
- Maximum chunk size: 1000 tokens (enforced)
- Overlap: 50 tokens (when splitting large sections)

**Rules**:
- Split on semantic boundaries first
- If section > max_size, split with overlap
- Preserve section metadata even when split
- Link chunks within same section

### Chunking Metadata Requirements

**MUST** include in chunk metadata:
- `chunk_index`: Position in document (0-based)
- `char_start`: Character start position
- `char_end`: Character end position
- `page_number`: Page number (if available)
- `section_title`: Section title (if available)
- `previous_chunk_id`: Link to previous chunk (if exists)
- `next_chunk_id`: Link to next chunk (if exists)

---

## RETRIEVAL STRATEGIES

### Multi-Step Retrieval Pipeline

#### Step 1: Query Analysis
**Purpose**: Extract key entities, intent, and query type.

**Actions**:
- Extract named entities (people, organizations, dates)
- Identify query type (factual, procedural, analytical)
- Extract key terms and synonyms
- Identify domain (Legal, Finance, Operations, Compliance)

**Output**: Structured query representation with entities and intent.

#### Step 2: Semantic Search
**Purpose**: Retrieve top-k relevant chunks from vector database.

**Parameters**:
- Top-k: 20 (default, configurable)
- Score threshold: 0.5 (minimum relevance)
- Distance metric: Cosine similarity

**Implementation**:
```python
async def semantic_search(
    query_embedding: List[float],
    top_k: int = 20,
    score_threshold: float = 0.5
) -> List[SearchResult]:
    """Semantic search in vector database."""
    results = await qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_embedding,
        limit=top_k,
        score_threshold=score_threshold
    )
    return results
```

#### Step 3: Metadata Filtering
**Purpose**: Filter results by metadata (date, domain, risk category).

**Filters**:
- Date range: `date_published >= start_date AND date_published <= end_date`
- Domain: `domain IN [Legal, Finance, Operations, Compliance]`
- Risk category: `risk_categories CONTAINS category`

**Implementation**:
```python
def build_metadata_filter(filters: Dict[str, Any]) -> Filter:
    """Build Qdrant filter from metadata filters."""
    conditions = []
    
    if "date_range" in filters:
        start_date, end_date = filters["date_range"]
        conditions.append(
            FieldCondition(
                key="date_published",
                range=Range(
                    gte=start_date.timestamp(),
                    lte=end_date.timestamp()
                )
            )
        )
    
    if "domain" in filters:
        conditions.append(
            FieldCondition(
                key="domain",
                match=MatchAny(any=filters["domain"])
            )
        )
    
    return Filter(must=conditions) if conditions else None
```

#### Step 4: Re-Ranking (Optional)
**Purpose**: Improve ranking using cross-encoder or LLM.

**Methods**:
- Cross-encoder: Fine-tuned model for relevance scoring
- LLM re-ranking: Use Claude to score relevance
- Hybrid: Combine semantic score with re-ranking score

**Implementation** (LLM re-ranking):
```python
async def re_rank_with_llm(
    query: str,
    candidates: List[Evidence]
) -> List[Evidence]:
    """Re-rank candidates using LLM."""
    scores = []
    
    for candidate in candidates:
        prompt = f"""Rate the relevance of this text to the query (0.0-1.0):
        
Query: {query}
Text: {candidate.chunk.text}

Relevance score:"""
        
        response = await llm.generate(prompt)
        score = float(response.strip())
        scores.append((candidate, score))
    
    # Sort by re-ranking score
    scores.sort(key=lambda x: x[1], reverse=True)
    return [candidate for candidate, _ in scores]
```

#### Step 5: Final Selection
**Purpose**: Select top-N sources for generation.

**Parameters**:
- Top-N: 5-10 (default 5, configurable)
- Minimum relevance: 0.6 (after re-ranking)
- Diversity: Prefer diverse sources (different documents)

**Implementation**:
```python
def select_final_sources(
    candidates: List[Evidence],
    top_n: int = 5,
    min_relevance: float = 0.6
) -> List[Evidence]:
    """Select final sources with diversity."""
    # Filter by minimum relevance
    candidates = [c for c in candidates if c.relevance_score >= min_relevance]
    
    # Select diverse sources (prefer different documents)
    selected = []
    seen_docs = set()
    
    for candidate in candidates:
        if len(selected) >= top_n:
            break
        
        doc_id = candidate.chunk.document_id
        if doc_id not in seen_docs or len(seen_docs) >= top_n:
            selected.append(candidate)
            seen_docs.add(doc_id)
    
    return selected
```

### Failure Modes

#### Insufficient Evidence
**Condition**: Confidence < threshold (default 0.7) OR no results after filtering

**Action**: Return `INSUFFICIENT_EVIDENCE` error with message:
```json
{
    "error": "INSUFFICIENT_EVIDENCE",
    "message": "Not enough relevant evidence found for this query. Try rephrasing or adjusting filters.",
    "confidence": 0.45
}
```

#### Vector DB Error
**Condition**: Qdrant connection failure or query error

**Action**: Return `SERVICE_UNAVAILABLE` error with retry suggestion.

#### No Results After Filtering
**Condition**: Results found but all filtered out by metadata filters

**Action**: Relax filters and retry (log warning).

---

## CITATION RULES

### Citation Format

**MUST** follow this format:
- Citation number: `[1]`, `[2]`, `[3]` (sequential, starting at 1)
- Inline placement: Citations appear immediately after the claim they support
- Multiple citations: If claim spans multiple sources, list all: `[1,2,3]`

### Citation Requirements

**MUST** include in citation:
- `id`: Citation identifier (e.g., "cit_1", "cit_2")
- `document_id`: Source document ID
- `document_title`: Source document title
- `chunk_id`: Source chunk ID
- `excerpt`: Exact quote from source (max 200 characters)
- `page_number`: Page number (if available)
- `confidence_score`: Relevance score for this citation (0.0-1.0)
- `retrieved_at`: Timestamp when citation was retrieved
- `metadata`: Document metadata (author, date, domain, etc.)

### Citation Extraction

**Process**:
1. Parse LLM response for citation markers `[1]`, `[2]`, etc.
2. Map citation numbers to evidence sources
3. Extract excerpt from source chunk (200 char max)
4. Validate citation accuracy (excerpt matches source)
5. Format citation with all required fields

**Implementation**:
```python
def extract_citations(
    response_text: str,
    evidences: List[Evidence]
) -> List[Citation]:
    """Extract citations from LLM response."""
    citations = []
    
    # Find citation markers in response
    citation_pattern = r'\[(\d+)\]'
    matches = re.finditer(citation_pattern, response_text)
    
    citation_map = {}  # Map citation number to evidence index
    
    for match in matches:
        citation_num = int(match.group(1))
        if citation_num not in citation_map:
            # Map to evidence (citation_num - 1, since citations start at 1)
            evidence_idx = citation_num - 1
            if evidence_idx < len(evidences):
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
```

### Citation Validation

**MUST** validate:
1. All citations map to valid evidence sources
2. Excerpts are exact quotes from sources (no modifications)
3. Citation numbers are sequential and start at 1
4. Every claim in response has at least one citation

**If validation fails**: Reject response or flag as "uncited" (depending on severity).

---

## CONFIDENCE SCORING

### Confidence Formula

**Formula** (from `PROMPT_BACKEND.md`):
```
confidence = 0.4 * mean_relevance +
             0.3 * diversity_score +
             0.2 * mean_freshness +
             0.1 * authority_score
```

### Component Calculations

#### 1. Mean Relevance (40%)
```python
mean_relevance = sum(e.relevance_score for e in evidences) / len(evidences)
```

#### 2. Source Diversity (30%)
```python
unique_docs = len(set(e.chunk.document_id for e in evidences))
diversity_score = min(unique_docs / 5, 1.0)  # Cap at 5 sources
```

#### 3. Source Freshness (20%)
```python
now = datetime.utcnow()
freshness_scores = []
for e in evidences:
    if e.document_metadata.date_published:
        age_days = (now - e.document_metadata.date_published).days
        freshness = math.exp(-age_days / 365)  # Exponential decay (1 year half-life)
        freshness_scores.append(freshness)
mean_freshness = sum(freshness_scores) / len(freshness_scores) if freshness_scores else 0.5
```

#### 4. Source Authority (10%)
```python
# Default: 0.5 (can be enhanced with metadata)
authority_score = 0.5

# Future: Use metadata.authority if available
# authority_score = mean([e.document_metadata.authority for e in evidences])
```

### Confidence Thresholds

- **High Confidence** (≥0.9): Use response as-is
- **Moderate Confidence** (0.7-0.89): Use response, flag as moderate
- **Low Confidence** (0.5-0.69): Use response, flag as low, suggest verification
- **Insufficient Evidence** (<0.5): Return `INSUFFICIENT_EVIDENCE` error

### Implementation

```python
def calculate_confidence(evidences: List[Evidence]) -> float:
    """
    Calculate confidence score from evidences.
    
    Formula:
    - Mean relevance (40%)
    - Source diversity (30%)
    - Source freshness (20%)
    - Source authority (10%)
    """
    if not evidences:
        return 0.0
    
    # Mean relevance
    mean_relevance = sum(e.relevance_score for e in evidences) / len(evidences)
    
    # Source diversity
    unique_docs = len(set(e.chunk.document_id for e in evidences))
    diversity_score = min(unique_docs / 5, 1.0)
    
    # Source freshness
    now = datetime.utcnow()
    freshness_scores = []
    for e in evidences:
        if e.document_metadata.date_published:
            age_days = (now - e.document_metadata.date_published).days
            freshness = math.exp(-age_days / 365)
            freshness_scores.append(freshness)
    mean_freshness = sum(freshness_scores) / len(freshness_scores) if freshness_scores else 0.5
    
    # Source authority
    authority_score = 0.5  # Default
    
    # Weighted combination
    confidence = (
        0.4 * mean_relevance +
        0.3 * diversity_score +
        0.2 * mean_freshness +
        0.1 * authority_score
    )
    
    return round(min(confidence, 1.0), 2)
```

---

## EMBEDDING SPECIFICATIONS

### Model
- **Primary**: Groq API (OpenAI-compatible) `text-embedding-3-small`
- **Dimensions**: 1536
- **Distance Metric**: Cosine similarity

### Normalization
- **MUST** normalize embeddings to unit vectors (L2 norm = 1)
- **Purpose**: Ensure cosine similarity works correctly

### Batch Processing
- **MUST** process embeddings in batches (batch size: 100)
- **Purpose**: Optimize API calls and reduce latency

### Caching
- **SHOULD** cache embeddings for chunks (key: chunk text hash)
- **Purpose**: Avoid re-embedding identical chunks

---

## VECTOR DATABASE SCHEMA

### Collection Structure

**Collection Name**: `evidentia_documents` (configurable)

**Vector Configuration**:
- Dimension: 1536 (Groq API embeddings)
- Distance: Cosine

**Payload Fields**:
- `document_id`: Document UUID
- `text`: Chunk text
- `chunk_index`: Chunk position in document
- `char_start`: Character start position
- `char_end`: Character end position
- `page_number`: Page number (if available)
- `section_title`: Section title (if available)
- `document_title`: Document title
- `document_metadata`: Document metadata (JSON)
  - `author`: Author name
  - `source`: Source name
  - `date_published`: Publication date (timestamp)
  - `domain`: Domain (Legal, Finance, Operations, Compliance)
  - `risk_categories`: List of risk categories
  - `custom_tags`: List of custom tags

---

## QUERY PROCESSING PIPELINE

### Step-by-Step Process

1. **Receive Query** (`POST /api/query`)
   - Validate request (query string, filters, options)
   - Log query

2. **Generate Query Embedding**
   - Use same embedding model as chunks
   - Normalize embedding

3. **Build Metadata Filter** (if filters provided)
   - Date range filter
   - Domain filter
   - Risk category filter

4. **Semantic Search**
   - Search vector DB with query embedding
   - Apply metadata filters
   - Retrieve top-k (k=20) results

5. **Re-Rank** (optional)
   - Re-rank results using cross-encoder or LLM
   - Improve relevance scoring

6. **Select Final Sources**
   - Select top-N (N=5-10) sources
   - Ensure diversity (different documents)

7. **Calculate Confidence**
   - Calculate confidence score from evidences
   - Check against threshold (default 0.7)

8. **Generate Response** (if confidence >= threshold)
   - Build prompt with evidence
   - Call Claude with strict evidence-only prompting
   - Extract citations from response
   - Validate citations

9. **Return Response**
   - Format response with citations, confidence, risk indicators
   - Return to client

### Error Handling

- **Insufficient Evidence**: Return `INSUFFICIENT_EVIDENCE` error
- **Vector DB Error**: Return `SERVICE_UNAVAILABLE` error
- **LLM Generation Error**: Return `LLM_GENERATION_ERROR` error
- **Validation Error**: Return `VALIDATION_ERROR` error

---

## PERFORMANCE TARGETS

- **Query Response Time**: <3 seconds (p95)
- **Retrieval Time**: <1 second (p95)
- **Generation Time**: <2 seconds (p95)
- **Embedding Generation**: <100ms per chunk (batch)

---

## CONCLUSION

This document defines the **RAG architecture** for Evidentia AI. All RAG implementation must follow these rules. When in doubt, consult this document.

**Remember**: Evidence-only generation. Citation traceability. Confidence scoring. These are non-negotiable.

---

**End of rag-architecture.md**

