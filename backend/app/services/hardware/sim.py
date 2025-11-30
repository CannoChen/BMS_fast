import math
import random
import time
from typing import Dict, Any

from .base import BatteryHardwareInterface


class SimHardware(BatteryHardwareInterface):
    def __init__(self, device_id: str):
        self.device_id = device_id
        self._t0 = time.time()

    async def read_metrics(self) -> Dict[str, Any]:
        t = time.time() - self._t0
        voltage = 12.8 + 0.3 * math.sin(2 * math.pi * t / 20.0) + random.uniform(-0.02, 0.02)
        current = 1.2 + 0.4 * math.sin(2 * math.pi * t / 10.0) + random.uniform(-0.05, 0.05)
        temperature = 26.0 + 0.1 * math.sin(2 * math.pi * t / 60.0) + random.uniform(-0.1, 0.1)
        internal_resistance = 0.012 + 0.001 * math.sin(2 * math.pi * t / 30.0) + random.uniform(-0.0002, 0.0002)
        return {
            "voltage": round(voltage, 3),
            "current": round(current, 3),
            "temperature": round(temperature, 2),
            "internal_resistance": round(internal_resistance, 5),
        }

