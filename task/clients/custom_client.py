import json
import aiohttp
import requests

from task.clients.base import BaseClient
from task.constants import DIAL_ENDPOINT
from task.models.message import Message
from task.models.role import Role


class CustomDialClient(BaseClient):
    _endpoint: str
    _api_key: str

    def __init__(self, deployment_name: str):
        super().__init__(deployment_name)
        self._endpoint = DIAL_ENDPOINT + f"/openai/deployments/{deployment_name}/chat/completions"

    def get_completion(self, messages: list[Message]) -> Message:
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json",
        }
        request_data = {
            "messages": [message.to_dict() for message in messages],
        }

        print(f"[CUSTOM][REQUEST] {request_data}")
        response = requests.post(self._endpoint, headers=headers, json=request_data)

        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}: {response.text}")

        response_data = response.json()
        print(f"[CUSTOM][RESPONSE] {response_data}")

        choices = response_data.get("choices") or []
        if not choices:
            raise Exception("No choices in response found")

        content = choices[0].get("message", {}).get("content", "")
        print(content)
        return Message(Role.AI, content)

    async def stream_completion(self, messages: list[Message]) -> Message:
        headers = {
            "api-key": self._api_key,
            "Content-Type": "application/json",
        }
        request_data = {
            "stream": True,
            "messages": [message.to_dict() for message in messages],
        }
        contents: list[str] = []

        print(f"[CUSTOM][REQUEST] {request_data}")

        async with aiohttp.ClientSession() as session:
            async with session.post(self._endpoint, json=request_data, headers=headers) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise Exception(f"HTTP {response.status}: {error_text}")

                async for raw_chunk in response.content:
                    chunk_text = raw_chunk.decode("utf-8").strip()
                    if not chunk_text:
                        continue

                    for row in chunk_text.splitlines():
                        if not row.startswith("data: "):
                            continue

                        payload = row[6:].strip()
                        print(f"[CUSTOM][CHUNK] {payload}")

                        if payload == "[DONE]":
                            print()
                            return Message(Role.AI, "".join(contents))

                        snippet = self._get_content_snippet(payload)
                        if not snippet:
                            continue

                        print(snippet, end="", flush=True)
                        contents.append(snippet)

        print()
        return Message(Role.AI, "".join(contents))

    @staticmethod
    def _get_content_snippet(payload: str) -> str:
        data = json.loads(payload)
        choices = data.get("choices") or []
        if not choices:
            return ""
        return choices[0].get("delta", {}).get("content") or ""

