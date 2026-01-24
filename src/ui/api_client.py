"""API client for connecting Streamlit frontend to FastAPI backend."""

import requests
import logging
from typing import Optional, Dict, Any, List
from pathlib import Path
import streamlit as st

logger = logging.getLogger(__name__)


class APIClient:
    """Client for communicating with Evidentia AI FastAPI backend."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """Initialize API client.
        
        Args:
            base_url: Base URL of the FastAPI backend
        """
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json"
        })
        # Note: Don't set Content-Type here - let requests set it automatically for file uploads
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        """Make HTTP request to API.
        
        Args:
            method: HTTP method (GET, POST, DELETE, etc.)
            endpoint: API endpoint (e.g., "/api/query")
            **kwargs: Additional arguments for requests
            
        Returns:
            Response JSON or None if error
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            # Set Content-Type for JSON requests if not already set
            if "json" in kwargs and "headers" not in kwargs:
                headers = kwargs.get("headers", {})
                headers["Content-Type"] = "application/json"
                kwargs["headers"] = headers
            
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error: Cannot connect to {self.base_url}")
            st.error(f"❌ Cannot connect to backend API at {self.base_url}. Please ensure the API is running.")
            return None
        except requests.exceptions.HTTPError as e:
            error_data = {}
            try:
                error_data = response.json()
            except:
                error_data = {"message": str(e)}
            
            # Extract error message from detail if present
            if "detail" in error_data:
                if isinstance(error_data["detail"], dict):
                    error_msg = error_data["detail"].get("message", error_data["detail"].get("error", f"HTTP {response.status_code} error"))
                elif isinstance(error_data["detail"], str):
                    error_msg = error_data["detail"]
                else:
                    error_msg = error_data.get("message", f"HTTP {response.status_code} error")
            else:
                error_msg = error_data.get("message", error_data.get("error", f"HTTP {response.status_code} error"))
            
            logger.error(f"HTTP error {response.status_code}: {error_msg}")
            st.error(f"❌ HTTP {response.status_code}: {error_msg}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            st.error(f"❌ Unexpected error: {str(e)}")
            return None
    
    def health_check(self) -> Optional[Dict[str, Any]]:
        """Check API health.
        
        Returns:
            Health status dict or None if error
        """
        return self._make_request("GET", "/health")
    
    def query(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """Query documents using RAG pipeline.
        
        Args:
            query: Query string
            filters: Optional filters (domain, date_range, risk_category, confidence_threshold)
            options: Optional options (max_sources, include_reasoning)
            
        Returns:
            Query response dict or None if error
        """
        payload = {"query": query}
        
        if filters:
            payload["filters"] = filters
        if options:
            payload["options"] = options
        
        return self._make_request("POST", "/api/query", json=payload)
    
    def upload_document(self, file_path: str, file_content: bytes) -> Optional[Dict[str, Any]]:
        """Upload a document.
        
        Args:
            file_path: Path to the file
            file_content: File content as bytes
            
        Returns:
            Document response dict or None if error
        """
        filename = Path(file_path).name
        
        # Determine content type based on file extension
        content_type_map = {
            ".pdf": "application/pdf",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".html": "text/html",
            ".htm": "text/html",
            ".txt": "text/plain"
        }
        file_ext = Path(filename).suffix.lower()
        content_type = content_type_map.get(file_ext, "application/octet-stream")
        
        files = {"file": (filename, file_content, content_type)}
        
        try:
            # Don't use session headers for file uploads - let requests set multipart/form-data
            response = requests.post(
                f"{self.base_url}/api/documents",
                files=files
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            logger.error(f"Connection error: Cannot connect to {self.base_url}")
            st.error(f"❌ Cannot connect to backend API at {self.base_url}. Please ensure the API is running.")
            return None
        except requests.exceptions.HTTPError as e:
            error_data = {}
            try:
                error_data = response.json()
            except:
                error_data = {"message": str(e)}
            
            # Extract error message from detail if present
            if "detail" in error_data:
                if isinstance(error_data["detail"], dict):
                    error_msg = error_data["detail"].get("message", error_data["detail"].get("error", f"HTTP {response.status_code} error"))
                elif isinstance(error_data["detail"], str):
                    error_msg = error_data["detail"]
                else:
                    error_msg = error_data.get("message", f"HTTP {response.status_code} error")
            else:
                error_msg = error_data.get("message", error_data.get("error", f"HTTP {response.status_code} error"))
            
            logger.error(f"HTTP error {response.status_code}: {error_msg}")
            st.error(f"❌ HTTP {response.status_code}: {error_msg}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            st.error(f"❌ Unexpected error: {str(e)}")
            return None
    
    def list_documents(self, limit: int = 50, offset: int = 0) -> Optional[List[Dict[str, Any]]]:
        """List all documents.
        
        Args:
            limit: Maximum number of documents to return
            offset: Number of documents to skip
            
        Returns:
            List of document dicts or None if error
        """
        return self._make_request("GET", "/api/documents", params={"limit": limit, "offset": offset})
    
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific document by ID.
        
        Args:
            document_id: Document ID
            
        Returns:
            Document dict or None if error
        """
        return self._make_request("GET", f"/api/documents/{document_id}")
    
    def reprocess_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Reprocess a document.
        
        Args:
            document_id: Document ID to reprocess
            
        Returns:
            Document response dict or None if error
        """
        return self._make_request("POST", f"/api/documents/{document_id}/reprocess")
    
    def reprocess_all_pending(self) -> Optional[List[Dict[str, Any]]]:
        """Reprocess all pending documents.
        
        Returns:
            List of document response dicts or None if error
        """
        return self._make_request("POST", "/api/documents/reprocess-all")
    
    def delete_document(self, document_id: str) -> bool:
        """Delete a document by ID.
        
        Args:
            document_id: Document ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            response = self.session.delete(f"{self.base_url}/api/documents/{document_id}")
            response.raise_for_status()
            return True
        except requests.exceptions.HTTPError as e:
            error_data = {}
            try:
                error_data = response.json()
            except:
                error_data = {"message": str(e)}
            
            error_msg = error_data.get("message", f"HTTP {response.status_code} error")
            st.error(f"❌ {error_msg}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}", exc_info=True)
            st.error(f"❌ Unexpected error: {str(e)}")
            return False


def get_api_client() -> APIClient:
    """Get or create API client instance (cached in Streamlit session state)."""
    if "api_client" not in st.session_state:
        # Get API URL from session state or use default
        api_url = st.session_state.get("api_url", "http://localhost:8000")
        st.session_state.api_client = APIClient(base_url=api_url)
    
    return st.session_state.api_client
