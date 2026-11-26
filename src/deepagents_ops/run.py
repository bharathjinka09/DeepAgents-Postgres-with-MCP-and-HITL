"""CLI entrypoint demonstrating persistent PostgreSQL execution and batched HITL approvals."""

import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from langchain.mcp import MCPAdapter
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.types import Command

from deepagents_ops.agent import build_ops_deep_agent


async def run_session(thread_id: str, prompt: str) -> None:
    load_dotenv()

    db_uri = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/deepagents_db",
    )
    project_root = Path(__file__).resolve().parents[2]
    workspace_dir = project_root / "agent_workspace"
    mcp_server_script = Path(__file__).resolve().parent / "ops_mcp_server.py"

    async with (
        AsyncPostgresSaver.from_conn_string(db_uri) as checkpointer,
        MCPAdapter(mcp_server_script) as mcp_adapter,
    ):
        await checkpointer.setup()
        mcp_tools = await mcp_adapter.list_tools()

        agent = build_ops_deep_agent(
            workspace_dir=workspace_dir,
            mcp_tools=mcp_tools,
            checkpointer=checkpointer,
        )

        config = {"configurable": {"thread_id": thread_id}}
        next_input: dict | Command = {
            "messages": [{"role": "user", "content": prompt}]
        }

        while True:
            result = await agent.ainvoke(next_input, config=config)

            interrupts = result.get("__interrupt__")
            if not interrupts:
                print("\n=== Final Agent Response ===")
                print(result["messages"][-1].content)
                break

            action_requests = interrupts[0].value["action_requests"]
            decisions = []

            print(f"\n[HITL Pause] {len(action_requests)} tool call(s) awaiting approval:")
            for idx, action in enumerate(action_requests, start=1):
                print(f"\n--- Action {idx}: {action['name']} ---")
                print(json.dumps(action["args"], indent=2))

                choice = input("Decision ([a]pprove / [r]eject): ").strip().lower()
                if choice == "a":
                    decisions.append({"type": "approve"})
                else:
                    reason = input("Rejection feedback for the agent: ").strip()
                    decisions.append(
                        {
                            "type": "reject",
                            "message": reason or "Human reviewer rejected this action.",
                        }
                    )

            next_input = Command(resume={"decisions": decisions})


def main() -> None:
    thread_id = sys.argv[1] if len(sys.argv) > 1 else "release-session-001"
    default_prompt = (
        "Check the status of 'billing-api', write a config file to "
        "/release.yaml enabling rate_limit=500, and deploy it."
    )
    prompt = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else default_prompt
    asyncio.run(run_session(thread_id=thread_id, prompt=prompt))


if __name__ == "__main__":
    main()
