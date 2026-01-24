# Evidentia AI - Decision Support System

**Evidentia AI** is a Decision Support System (DSS) powered by Retrieval-Augmented Generation (RAG). It helps professionals make informed decisions by retrieving evidence from their document knowledge base and generating structured, citation-backed responses.

## What is Evidentia AI?

Evidentia AI is **NOT** a chatbot or conversational AI. It is an **evidence-based intelligence platform** that:
- Retrieves relevant evidence from your document knowledge base
- Generates responses that are 100% grounded in retrieved evidence
- Provides confidence scores and citations for every claim
- Refuses to guess or hallucinate

## Features

- **Document Ingestion**: Upload PDF, DOCX, HTML, TXT documents
- **Semantic Search**: Find relevant information across all documents
- **Evidence-Based Responses**: Every claim is backed by citations
- **Confidence Scoring**: Know how confident the system is in its answers
- **Risk Indicators**: Extract risk categories from documents
- **Traceability**: Every claim maps to a source chunk → document

## Tech Stack

- **Backend**: FastAPI, LangChain, Qdrant
- **LLM**: Anthropic Claude (Sonnet) for generation
- **Embeddings**: Groq API (OpenAI-compatible) text-embedding-3-small
- **Frontend**: Streamlit
- **Testing**: pytest with >80% coverage

## Quick Start

### Prerequisites

- Python 3.10+
- Poetry (for dependency management)
- Qdrant (vector database) - can run locally or use cloud

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Decision_Support_System_with_RAG
```

2. Install dependencies:
```bash
poetry install
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Start Qdrant (if running locally):
```bash
docker run -p 6333:6333 qdrant/qdrant
```

5. Run the API:
```bash
poetry run uvicorn src.api.main:app --reload
```

6. Run the Streamlit UI:
```bash
poetry run streamlit run src/ui/app.py
```

## Project Structure

```
evidentia-ai/
├── src/
│   ├── core/           # Core models, schemas, exceptions
│   ├── ingestion/      # Document loading, chunking, embedding, indexing
│   ├── retrieval/      # Semantic search, ranking, confidence
│   ├── intelligence/   # LLM generation, citations, risk analysis
│   ├── evaluation/     # Evaluation metrics and procedures
│   ├── api/            # FastAPI routes
│   └── ui/             # Streamlit frontend
├── tests/              # Test suite
├── scripts/            # Utility scripts
└── data/               # Documents, vector DB, evaluation data
```

## Development

### Running Tests

```bash
poetry run pytest
poetry run pytest --cov=src --cov-report=html
```

### Code Quality

```bash
poetry run black src tests
poetry run ruff check src tests
poetry run mypy src
```

## Documentation

- [`claude.md`](claude.md) - AI Constitution (hard constraints)
- [`masterplan.md`](masterplan.md) - Phase-by-phase execution plan
- [`build-idea.md`](build-idea.md) - Product intent
- [`rag-architecture.md`](rag-architecture.md) - RAG implementation rules
- [`data-model.md`](data-model.md) - Canonical schemas
- [`evaluation.md`](evaluation.md) - Evaluation framework

## License

[Add license information]

## Contributing

[Add contributing guidelines]

