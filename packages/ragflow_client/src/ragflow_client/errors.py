class RagflowClientError(Exception):
    """Base class for all RAGFlow client errors."""


class RagflowConfigError(RagflowClientError):
    """RAGFlow configuration is missing or invalid."""


class RagflowAuthError(RagflowClientError):
    """RAGFlow rejected authentication or authorization."""


class RagflowRequestError(RagflowClientError):
    """RAGFlow rejected the client request."""


class RagflowServerError(RagflowClientError):
    """RAGFlow returned a server-side error."""


class RagflowNetworkError(RagflowClientError):
    """Network connection to RAGFlow failed."""


class RagflowTimeoutError(RagflowClientError):
    """RAGFlow request timed out."""


class RagflowResponseError(RagflowClientError):
    """RAGFlow response could not be interpreted."""
