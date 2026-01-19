# -*- coding: utf-8 -*-

from pocketflow import AsyncFlow
from nodes import AsnycFeatureNode, AsyncWaitingForUserInputNode, AsyncRootNode, Meta


async def get_async_flow(shared) -> AsyncFlow:
  root_node_meta = Meta(**shared["root"])
  waiting_for_user_input_node = AsyncWaitingForUserInputNode()
  root_node = AsyncRootNode(meta=root_node_meta)
  root_node >> waiting_for_user_input_node
  feature_nodes = shared["feature_nodes"]
  for node_name in feature_nodes:
    node_meta = Meta(**feature_nodes[node_name])
    node = AsnycFeatureNode(meta=node_meta)  
    node >> root_node
    root_node - node.meta.name >> node

  async_flow = AsyncFlow(start=root_node)
  return async_flow
