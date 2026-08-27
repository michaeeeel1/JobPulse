import pytest
from app.services.url_safety import UnsafeUrlError, assert_public_http_url


def test_rejects_localhost_without_network_lookup():
    with pytest.raises(UnsafeUrlError):
        assert_public_http_url("http://localhost:8000/private")


def test_rejects_non_http_scheme():
    with pytest.raises(UnsafeUrlError):
        assert_public_http_url("file:///etc/passwd")
