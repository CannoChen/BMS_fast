import asyncio
import os
from typing import Dict, Any

from ..services.hardware.base import BatteryHardwareInterface
from ..services.hardware.modbus import ModbusHardware
from ..services.hardware.sim import SimHardware
from ..services.storage.influx import InfluxClient
from ..services.alerts import AlertEvaluator


class PollManager:
    def __init__(self):
        self._tasks: Dict[str, asyncio.Task] = {}
        self._latest: Dict[str, Any] = {}
        self._running = False
        self._influx = InfluxClient(
            url=os.getenv("INFLUX_URL", ""),
            token=os.getenv("INFLUX_TOKEN", ""),
            org=os.getenv("INFLUX_ORG", ""),
            bucket=os.getenv("INFLUX_BUCKET", ""),
        )
        self._alerts = AlertEvaluator()
        self._simulation = os.getenv("SIMULATION", "1").lower() in ("1", "true", "yes")

    async def start(self):
        self._running = True
        if self._simulation:
            await self.add_device("DEV001")

    async def stop(self):
        self._running = False
        for task in list(self._tasks.values()):
            task.cancel()
        self._tasks.clear()

    async def add_device(self, device_id: str):
        if device_id in self._tasks:
            return
        hw: BatteryHardwareInterface = SimHardware(device_id=device_id) if self._simulation else ModbusHardware(device_id=device_id)
        task = asyncio.create_task(self._poll_loop(device_id, hw))
        self._tasks[device_id] = task

    async def remove_device(self, device_id: str):
        t = self._tasks.pop(device_id, None)
        if t:
            t.cancel()

    def latest_snapshot(self) -> Dict[str, Any]:
        return {"devices": self._latest}

    async def _poll_loop(self, device_id: str, hw: BatteryHardwareInterface):
        try:
            while self._running:
                metrics = await hw.read_metrics()
                self._latest[device_id] = metrics
                self._influx.write_metrics(device_id, metrics)
                self._alerts.evaluate(device_id, metrics)
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            return


poller_instance = PollManager()
