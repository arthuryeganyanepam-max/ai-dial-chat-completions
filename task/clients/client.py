from aidial_client import Dial, AsyncDial

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class DialClient(BaseClient):

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._client = Dial(DIAL_ENDPOINT, self._api_key)
        self._async_client = AsyncDial(DIAL_ENDPOINT, self._api_key)

    def get_completion(self, messages: list[Message]) -> Message:
        response = self._client.chat.completions.create(
            model=self._deployment_name,
            messages=[message.to_dict() for message in messages],
        )

        if not response.choices:
            raise Exception("No choices in response found")

        content = response.choices[0].message.content or ""
        print(content)
        return Message(Role.AI, content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        chunks = await self._async_client.chat.completions.create(
            model=self._deployment_name,
            messages=[message.to_dict() for message in messages],
            stream=True,
        )
        contents: list[str] = []

        async for chunk in chunks:
            if not chunk.choices:
                continue
            content = chunk.choices[0].delta.content or ""
            if not content:
                continue
            print(content, end="", flush=True)
            contents.append(content)

        print()
        return Message(Role.AI, "".join(contents))
