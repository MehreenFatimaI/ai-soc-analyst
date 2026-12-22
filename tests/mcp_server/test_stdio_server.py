import json
import pathlib
import sys

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from socanalyst.llm import PROVIDERS

ROOT = pathlib.Path(__file__).resolve().parents[2]


async def _talk_to_server() -> tuple[list[str], dict, dict]:
    params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "scripts" / "mcp_server.py")],
                                   env={provider.key_variable: "" for provider in PROVIDERS}, cwd=str(ROOT))
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        tools = sorted(tool.name for tool in (await session.list_tools()).tools)
        opened = await session.call_tool("open_log", {"file_name": "attack_scenario.log"})
        plan = await session.call_tool("propose_containment", {"min_severity": "critical"})
        return tools, json.loads(opened.content[0].text), json.loads(plan.content[0].text)


def test_server_answers_over_stdio():
    tools, opened, plan = anyio.run(_talk_to_server)

    assert {"open_log", "list_incidents", "search_events", "check_ip", "propose_containment",
            "analyse_incident"} <= set(tools)
    assert (opened["events"], opened["incidents"]) == (38, 2)
    assert plan["applied"] is False
    assert {a["target"] for a in plan["actions"]} == {"198.51.100.23", "ali"}
