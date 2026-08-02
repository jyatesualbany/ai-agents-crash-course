import os
import time

import chainlit as cl
import dotenv
from agents import Runner, SQLiteSession
from foreclosure_agent import OUTPUT_DIR, foreclosure_agent
from openai.types.responses import ResponseTextDeltaEvent

dotenv.load_dotenv()


@cl.on_chat_start
async def on_chat_start():
    session = SQLiteSession("conversation_history")
    cl.user_session.set("agent_session", session)
    await cl.Message(
        content=(
            "🏢 **Florida Condo Foreclosure Expert**\n\n"
            "Ask me to find condos in the foreclosure process anywhere in Florida, e.g.:\n"
            "- \"Find condos in foreclosure in Broward County\"\n"
            "- \"Show me pre-foreclosure condos near Orlando\"\n\n"
            "I'll search public foreclosure sources and give you a downloadable CSV with the details."
        )
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    session = cl.user_session.get("agent_session")
    run_started_at = time.time()

    result = Runner.run_streamed(foreclosure_agent, message.content, session=session)

    msg = cl.Message(content="")
    async for event in result.stream_events():
        # Stream final message text to screen
        if event.type == "raw_response_event" and isinstance(
            event.data, ResponseTextDeltaEvent
        ):
            await msg.stream_token(token=event.data.delta)

        elif (
            event.type == "raw_response_event"
            and hasattr(event.data, "item")
            and hasattr(event.data.item, "type")
            and event.data.item.type == "function_call"
            and len(event.data.item.arguments) > 0
        ):
            with cl.Step(name=f"{event.data.item.name}", type="tool") as step:
                step.input = event.data.item.arguments

    # Attach any CSV file(s) produced by the save_condos_to_csv tool during this turn
    # so the user can download them directly from the chat.
    new_csvs = sorted(
        f for f in OUTPUT_DIR.glob("*.csv") if f.stat().st_mtime >= run_started_at
    )
    if new_csvs:
        msg.elements = [
            cl.File(name=f.name, path=str(f), display="inline") for f in new_csvs
        ]

    await msg.update()


@cl.password_auth_callback
def auth_callback(username: str, password: str):
    if (username, password) == (
        os.getenv("CHAINLIT_USERNAME"),
        os.getenv("CHAINLIT_PASSWORD"),
    ):
        return cl.User(
            identifier="Student",
            metadata={"role": "student", "provider": "credentials"},
        )
    else:
        return None
