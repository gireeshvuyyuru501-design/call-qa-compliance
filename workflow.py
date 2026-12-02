import asyncio
import json
import sys
from datetime import date
from pathlib import Path
from typing import TypedDict

from fastmcp import Client
from fastmcp.client.transports import StdioTransport
from langgraph.graph import END, START, StateGraph


class AnalysisState(TypedDict, total=False):
    start_date: str
    end_date: str
    schema: dict
    report: dict


async def main(month: str, display: bool = True):
    try:
        start = date.fromisoformat(f"{month}-01")
        end = date(start.year + (start.month == 12), start.month % 12 + 1, 1)
    except ValueError:
        raise SystemExit("Enter a month as YYYY-MM, for example 2026-11.")

    server = Path(__file__).with_name("server.py")
    transport = StdioTransport(command=sys.executable, args=[str(server)])

    async with Client(transport) as client:
        async def inspect_schema(state: AnalysisState) -> dict:
            result = await client.call_tool("inspect_schema", {})
            return {"schema": result.data}

        async def run_report(state: AnalysisState) -> dict:
            required = {"transaction_date", "merchant", "is_disputed"}
            missing = required - set(state["schema"]["columns"])
            if missing:
                raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")

            result = await client.call_tool(
                "count_disputes_by_merchant",
                {"start_date": state["start_date"], "end_date": state["end_date"]},
            )
            return {"report": result.data}

        graph = StateGraph(AnalysisState)
        graph.add_node("inspect_schema", inspect_schema)
        graph.add_node("run_report", run_report)
        graph.add_edge(START, "inspect_schema")
        graph.add_edge("inspect_schema", "run_report")
        graph.add_edge("run_report", END)

        result = await graph.compile().ainvoke({
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
        })

    report = result["report"]
    if not display:
        return report
    if report["rows"]:
        for row in report["rows"]:
            print(f"{row['merchant']} | {row['disputed_transactions']}")
    else:
        print(f"No disputed transactions found for {month}.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "2026-11"))

