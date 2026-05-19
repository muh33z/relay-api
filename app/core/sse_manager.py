import asyncio
from typing import Dict, Set


class SSEManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[asyncio.Queue]] = {}

    async def subscribe(self, device_id: str) -> asyncio.Queue:
        if device_id not in self.active_connections:
            self.active_connections[device_id] = set()
        queue = asyncio.Queue()
        self.active_connections[device_id].add(queue)
        return queue
    
    def unsubscribe(self, device_id: str, queue: asyncio.Queue):
        if device_id in self.active_connections:
            self.active_connections[device_id].discard(queue)
            if not self.active_connections[device_id]:
                del self.active_connections[device_id]
    
    async def broadcast_to_device(self, device_id: str, data: dict):
        if device_id in self.active_connections:
            for queue in self.active_connections[device_id]:
                await queue.put(data)


sse_manager = SSEManager()