import asyncio
import importlib
import types

from agent import agent as agent_module


class DummyServer:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False


class DummyAgent:
    def clone(self, **kwargs):
        return self


def test_run_with_mcp_accepts_sync_runner_result(monkeypatch):
    monkeypatch.setattr(agent_module, "agent", DummyAgent())

    def fake_run(agent, input=None, context=None):
        return "sync-result"

    monkeypatch.setattr(agent_module.Runner, "run", fake_run)

    deps = types.SimpleNamespace(user_token="token")
    result = asyncio.run(agent_module._run_with_mcp([{"role": "user", "content": "hi"}], deps, [DummyServer()]))

    assert result == "sync-result"


def test_build_mcp_servers_uses_mcp_token_env(monkeypatch):
    monkeypatch.setenv("ATLASSIAN_MCP_URL", "https://example.test/mcp")
    monkeypatch.setenv("ATLASSIAN_MCP_TOKEN", "mcp-token")
    monkeypatch.delenv("ATLASSIAN_API_TOKEN", raising=False)

    agent_module = importlib.reload(agent_module)

    deps = types.SimpleNamespace(user_token=None)
    servers = agent_module._build_mcp_servers(deps)

    assert len(servers) == 1
