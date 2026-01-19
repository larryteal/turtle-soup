# -*- coding: utf-8 -*-

from pocketflow import AsyncNode
from pydantic import BaseModel
import json
import xmltodict
from bs4 import BeautifulSoup
import asyncio
import re
import copy
from dotenv import load_dotenv
from openai import AsyncOpenAI

load_dotenv()

class Meta(BaseModel):
  name: str
  description: str
  role: str
  position: str
  bond: str
  llm_base_url: str
  llm_api_key: str
  llm_model: str
  llm_temperature: float
  prompt: str
  messages: list

async def call_llm_async(meta: Meta, messages):
  print("call_llm_async ...")
  # print(messages)
  # time.sleep(1)
  await asyncio.sleep(1)
  client = AsyncOpenAI(
    base_url=meta.llm_base_url, 
    api_key=meta.llm_api_key,
  )

  res = await client.chat.completions.create(
    model=meta.llm_model,
    messages=messages,
    temperature=meta.llm_temperature
  )
  # print(res.choices[0].message)
  return {
    "content": res.choices[0].message.content,
    "role": res.choices[0].message.role,
    # "reasoning_content": res.choices[0].message.reasoning_content
  }


class AsnycFeatureNode(AsyncNode):
  def __init__(self, meta: Meta):
    self.meta = meta
    super().__init__(max_retries=5)
  async def prep_async(self, shared):
    from_name = self.meta.name
    system_msg = { "role": "system", "content": self.meta.prompt }
    messages = shared["feature_nodes"][from_name]["messages"]
    messages = [system_msg, *messages]
    return messages
  async def exec_async(self, prep_res):
    return await call_llm_async(meta=self.meta, messages=prep_res)
  async def post_async(self, shared, prep_res, exec_res):
    shared["root"]["messages"].append(exec_res)

class AsyncWaitingForUserInputNode(AsyncNode):
  async def post_async(self, shared, prep_res, exec_res):
    print(self.params)
    # print(shared["root"])
    return None    

class AsyncRootNode(AsyncNode):
  def __init__(self, meta: Meta):
    self.meta = meta
    super().__init__()
  async def post_async(self, shared, prep_res, exec_res):
    shared_record = f"shared_record.txt"
    with open(shared_record, "w", encoding="utf-8") as f:
      json.dump(shared, f, ensure_ascii=False, indent=2)
    
    msg = copy.copy(shared["root"]["messages"][-1])
    # msg["content"] = msg["content"].strip('```json').strip('```').strip()
    # msg_content = json.loads(msg["content"])
    # msg_content = msg["content"].strip().strip('```yaml').strip('```').strip()
    # msg_content = yaml.safe_load(msg_content)
    # msg["content"] = re.sub(r"\n<thinking>.*?</thinking>", "", msg["content"], flags=re.DOTALL) 
    msg_content = msg["content"].strip().strip('```xml').strip('```').strip()
    # msg_content = re.sub(r'&', '&amp;', msg_content)
    # msg_content = xmltodict.parse(msg_content)
    msg_content = str(BeautifulSoup(msg_content, 'lxml-xml'))
    msg_content = xmltodict.parse(msg_content)
    # print(soup.prettify())
    print(json.dumps(msg_content, indent=2, ensure_ascii=False))
    msg_content = msg_content["root"]["message"]
    msg_from = msg_content["from"]
    # print("msg: ", msg)
    # exit(0)
    # msg_to = msg_content["to"]
    msg_handing_off = msg_content["handing_off"]
    # msg_cc = msg_content["cc"]
    # msg_cc = [] if msg_content["cc"] is None else msg_content["cc"].strip().strip(";").split(";")
    msg_to = [] if msg_content["to"] is None else msg_content["to"].strip().strip(";").split(";")
    shared["feature_nodes"][msg_from]["messages"].append({ **msg, "name": msg_from })
    # shared["feature_nodes"][msg_to]["messages"].append({ **msg, "role": "user", "name": msg_from })
    msg["content"] = re.sub(r"<thinking>.*?</thinking>", "", msg["content"], flags=re.DOTALL) 
    for to_name in msg_to:
      shared["feature_nodes"][to_name]["messages"].append({ **msg, "role": "user", "name": msg_from })
      # shared["feature_nodes"][cc]["messages"].append({ **msg, "role": "user", "name": msg_from })
    # if shared["feature_nodes"][msg_to]["role"] == "User":
    if shared["feature_nodes"][msg_handing_off]["role"] == "User":
      return "default"
    # return msg_to
    return msg_handing_off
