import asyncio

from mcp_server import server


def test_tools_listed():
    names = {t.name for t in asyncio.run(server.list_tools())}
    assert {"get_report", "search_price_book", "get_site_contract", "draft_quote", "review_queue",
            "approve_quote"} <= names


def test_search_tool_finds_branch_wording():
    res = asyncio.run(server.call_tool("search_price_book", {"branch": "317", "query": "smoke head"}))
    assert "Smoke head swap" in str(res)
