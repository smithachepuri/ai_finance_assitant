#!/usr/bin/env python3
"""
MCP Server for AI Finance Assistant - Claude Desktop Integration.

Exposes finance tools via Model Context Protocol for use with Claude Desktop.
Run: python mcp_server.py

Add to Claude Desktop config (~/Library/Application Support/Claude/claude_desktop_config.json):
{
  "mcpServers": {
    "finance-assistant": {
      "command": "python",
      "args": ["/path/to/ai-finance-assistant/mcp_server.py"]
    }
  }
}
"""

import asyncio
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))


async def handle_tool_call(name: str, args: dict) -> str:
    """Handle tool invocations from Claude."""
    try:
        from src.data import MarketDataService
        from src.workflow import create_assistant

        if name == "get_stock_quote":
            service = MarketDataService()
            symbol = args.get("symbol", "").upper()
            quote = service.get_quote(symbol)
            return json.dumps(quote, indent=2)

        elif name == "get_market_overview":
            service = MarketDataService()
            overview = service.get_market_overview()
            return json.dumps(overview, indent=2)

        elif name == "ask_finance_question":
            assistant = create_assistant()
            response = assistant.invoke(args.get("question", ""))
            return response.get("content", "No response")

        else:
            return json.dumps({"error": f"Unknown tool: {name}"})
    except Exception as e:
        return json.dumps({"error": str(e)})


async def main():
    """MCP server main loop - reads JSON-RPC from stdin, writes to stdout."""
    # MCP stdio transport
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await asyncio.get_event_loop().connect_read_pipe(lambda: protocol, sys.stdin)

    writer_transport, writer_protocol = await asyncio.get_event_loop().connect_write_pipe(
        asyncio.streams.FlowControlMixin, sys.stdout
    )
    writer = asyncio.StreamWriter(writer_transport, writer_protocol, None, asyncio.get_event_loop())

    # Initialize - MCP handshake
    init_msg = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "0.1.0",
            "capabilities": {"tools": {}},
            "clientInfo": {"name": "claude-desktop", "version": "1.0"},
        },
    }

    tools = [
        {
            "name": "get_stock_quote",
            "description": "Get current stock quote for a symbol (e.g., AAPL, MSFT)",
            "inputSchema": {
                "type": "object",
                "properties": {"symbol": {"type": "string", "description": "Stock ticker symbol"}},
                "required": ["symbol"],
            },
        },
        {
            "name": "get_market_overview",
            "description": "Get overview of major market indices (S&P 500, Dow, Nasdaq)",
            "inputSchema": {"type": "object", "properties": {}},
        },
        {
            "name": "ask_finance_question",
            "description": "Ask a financial education question - investing, taxes, goals, markets",
            "inputSchema": {
                "type": "object",
                "properties": {"question": {"type": "string", "description": "Your finance question"}},
                "required": ["question"],
            },
        },
    ]

    # Simplified MCP server - respond to tool calls
    # Full MCP requires proper protocol handling
    buffer = ""
    while True:
        try:
            data = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not data:
                break
            buffer += data
            if buffer.strip().endswith("}"):
                try:
                    msg = json.loads(buffer)
                    buffer = ""
                    method = msg.get("method")
                    msg_id = msg.get("id")

                    if method == "tools/call":
                        params = msg.get("params", {})
                        tool_name = params.get("name", "")
                        tool_args = params.get("arguments", {})
                        if isinstance(tool_args, str):
                            tool_args = json.loads(tool_args) if tool_args else {}
                        result = await handle_tool_call(tool_name, tool_args)
                        response = {
                            "jsonrpc": "2.0",
                            "id": msg_id,
                            "result": {"content": [{"type": "text", "text": result}]},
                        }
                        writer.write((json.dumps(response) + "\n").encode())
                        await writer.drain()
                except json.JSONDecodeError:
                    pass
        except Exception:
            break


if __name__ == "__main__":
    asyncio.run(main())
