import asyncio
import json
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport


async def main():
    server = Path(__file__).with_name("server.py")
    transport = StdioTransport(command=sys.executable, args=[str(server)])

    async with Client(transport) as client:
        schema = await client.call_tool("inspect_schema", {})
        report = await client.call_tool(
            "count_disputes_by_merchant",
            {"start_date": "2026-11-01", "end_date": "2026-12-01"},
        )
        print(json.dumps({"schema": schema.data, "report": report.data}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
