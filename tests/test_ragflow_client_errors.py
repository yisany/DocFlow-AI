import pytest
from ragflow_client import (
    RagflowAuthError,
    RagflowClientError,
    RagflowConfigError,
    RagflowNetworkError,
    RagflowRequestError,
    RagflowResponseError,
    RagflowServerError,
    RagflowTimeoutError,
)


def test_all_specific_errors_inherit_from_base_error():
    specific_errors = (
        RagflowConfigError,
        RagflowAuthError,
        RagflowRequestError,
        RagflowServerError,
        RagflowNetworkError,
        RagflowTimeoutError,
        RagflowResponseError,
    )

    for error_type in specific_errors:
        assert issubclass(error_type, RagflowClientError)


def test_base_error_inherits_from_exception():
    assert issubclass(RagflowClientError, Exception)


@pytest.mark.parametrize(
    ("error_type", "message"),
    [
        (RagflowConfigError, "missing config"),
        (RagflowAuthError, "unauthorized"),
        (RagflowRequestError, "invalid request"),
        (RagflowServerError, "server error"),
        (RagflowNetworkError, "network failed"),
        (RagflowTimeoutError, "timeout"),
        (RagflowResponseError, "invalid response"),
    ],
)
def test_specific_errors_can_be_raised_and_caught(error_type, message):
    with pytest.raises(error_type, match=message):
        raise error_type(message)


def test_base_error_catches_specific_errors():
    with pytest.raises(RagflowClientError):
        raise RagflowAuthError("auth failed")

    with pytest.raises(RagflowClientError):
        raise RagflowTimeoutError("request timed out")
