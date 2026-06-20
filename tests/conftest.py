"""
pytest配置 - Agent测试夹具
"""
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agent import DiagnosisAgent


@pytest.fixture(scope='function')
def agent():
    """每个测试用例独立的Agent实例（保证测试隔离）"""
    return DiagnosisAgent(name="TestAgent")


@pytest.fixture(scope='session')
def shared_agent():
    """整个测试会话共享的Agent实例"""
    return DiagnosisAgent(name="SharedAgent")
