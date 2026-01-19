# -*- coding: utf-8 -*-

from pocketflow import AsyncFlow
from flow import get_async_flow
import uuid
import asyncio
from config import shared

async def main():
  while True:
    from_name = "Loqua"
    to_name = "Stone"
    content = "Hi"
    content = input("Waiting for human input: ")
    msg_content = f"""```xml
<root>
<thinking>I'm Loqua, the boss. Stone is my chief assistant.</thinking>
<message>
<from>{from_name}</from>
<to>{to_name}</to>
<handing_off>{to_name}</handing_off>
<subject>From Boss</subject>
<content>{content}</content>
</message>
</root>
```
"""
    # message = { "role": "user", "name": from_name, "content": json.dumps(msg_content, indent=2, ensure_ascii=False) }
    message = { "role": "user", "name": from_name, "content": msg_content }
    shared["root"]["messages"].append(message)

    async_flow:AsyncFlow = await get_async_flow(shared=shared)
    async_flow.set_params({ "ConversationID": str(uuid.uuid4()) })
    await async_flow.run_async(shared=shared)

if __name__ == "__main__":
  asyncio.run(main())

