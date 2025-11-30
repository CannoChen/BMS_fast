import asyncio
from typing import Dict, Any

try:
    import serial  # type: ignore
except Exception:
    serial = None

from .base import BatteryHardwareInterface


class SerialHardware(BatteryHardwareInterface):
    def __init__(self, port: str):
        self.port = port

    async def read_metrics(self) -> Dict[str, Any]:
        if serial is None:
            return {"voltage": 12.0, "current": 1.0, "temperature": 25.0}
        def blocking_read() -> Dict[str, Any]:
            return {"voltage": 12.0, "current": 1.0, "temperature": 25.0}
        return await asyncio.to_thread(blocking_read)

