import asyncio

from task.clients.client import DialClient
from task.clients.custom_client import CustomDialClient
from task.constants import DEFAULT_SYSTEM_PROMPT
from task.models.conversation import Conversation
from task.models.message import Message
from task.models.role import Role


async def start(stream: bool) -> None:
    deployment_name = "gpt-4o"
    dial_client = DialClient(deployment_name)
    custom_client = CustomDialClient(deployment_name)
    client = dial_client

    conversation = Conversation()
    system_prompt = input("Provide System prompt or press 'enter' to continue.\n> ").strip() or DEFAULT_SYSTEM_PROMPT
    conversation.add_message(Message(Role.SYSTEM, system_prompt))

    print("\nType your question or 'exit' to quit.")
    while True:
        user_content = input("> ").strip()
        if user_content.lower() == "exit":
            print("Exiting the chat. Goodbye!")
            break
        if not user_content:
            continue

        conversation.add_message(Message(Role.USER, user_content))

        print("AI: ", end="", flush=True)
        if stream:
            assistant_message = await client.stream_completion(conversation.get_messages())
        else:
            assistant_message = client.get_completion(conversation.get_messages())

        conversation.add_message(assistant_message)


asyncio.run(
    start(True)
)
