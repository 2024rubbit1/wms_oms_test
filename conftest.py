import pytest
from clients.oms_client import OMSClient


@pytest.fixture(scope="session")
def oms_client():
    """OMS 客户端 fixture"""
    return OMSClient()