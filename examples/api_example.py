"""Example usage of Evidentia AI API."""

import requests
import json
from pathlib import Path


# API base URL
BASE_URL = "http://localhost:8000"


def health_check():
    """Check API health."""
    response = requests.get(f"{BASE_URL}/health")
    print("Health Check:")
    print(json.dumps(response.json(), indent=2))
    print()


def upload_document(file_path: str):
    """Upload a document."""
    print(f"Uploading document: {file_path}")
    
    with open(file_path, "rb") as f:
        files = {"file": (Path(file_path).name, f, "application/pdf")}
        response = requests.post(f"{BASE_URL}/api/documents", files=files)
    
    if response.status_code == 201:
        print("Document uploaded successfully:")
        print(json.dumps(response.json(), indent=2))
        return response.json()["id"]
    else:
        print(f"Error: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        return None


def list_documents(limit: int = 10):
    """List documents."""
    print(f"Listing documents (limit={limit}):")
    response = requests.get(f"{BASE_URL}/api/documents", params={"limit": limit})
    
    if response.status_code == 200:
        documents = response.json()
        print(f"Found {len(documents)} documents:")
        for doc in documents:
            print(f"  - {doc['title']} ({doc['status']})")
    else:
        print(f"Error: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
    print()


def query_documents(query: str, domain: str = None):
    """Query documents."""
    print(f"Querying: {query}")
    
    request_data = {
        "query": query,
        "filters": {},
        "options": {
            "max_sources": 5,
            "include_reasoning": True
        }
    }
    
    if domain:
        request_data["filters"]["domain"] = [domain]
    
    response = requests.post(
        f"{BASE_URL}/api/query",
        json=request_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"Confidence: {result['confidence_score']}")
        print(f"Summary: {result['summary'][:200]}...")
        print(f"Citations: {len(result['citations'])}")
        print(f"Sources used: {result['metadata']['sources_used']}")
        print()
        return result
    else:
        print(f"Error: {response.status_code}")
        print(json.dumps(response.json(), indent=2))
        return None


def main():
    """Main example function."""
    print("=" * 60)
    print("Evidentia AI API Example")
    print("=" * 60)
    print()
    
    # Health check
    health_check()
    
    # Upload document (uncomment when you have a document)
    # document_id = upload_document("path/to/document.pdf")
    # print()
    
    # List documents
    list_documents()
    
    # Query documents
    query_documents("What are the GDPR data retention requirements?", domain="Legal")
    query_documents("What are the key risk factors?", domain="Compliance")


if __name__ == "__main__":
    main()

