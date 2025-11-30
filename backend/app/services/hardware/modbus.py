import asyncio
import random
from typing import Dict, Any

try:
    import minimalmodbus  # type: ignore
except Exception:
    minimalmodbus = None

from .base import BatteryHardwareInterface
from .registers import DEFAULT_REGISTERS


class ModbusHardware(BatteryHardwareInterface):
    def __init__(self, device_id: str):
        self.device_id = device_id
        self._instrument = None

    async def read_metrics(self) -> Dict[str, Any]:
        if minimalmodbus is None:
            return {
                "voltage": round(12.0 + random.random(), 3),
                "current": round(1.0 + random.random(), 3),
                "temperature": round(25.0 + random.random() * 5, 2),
                "internal_resistance": round(0.01 + random.random() * 0.005, 5),
            }
        def blocking_read() -> Dict[str, Any]:
            try:
                if self._instrument is None:
                    self._instrument = minimalmodbus.Instrument("/dev/ttyUSB0", 1)
                    self._instrument.serial.baudrate = 9600
                    self._instrument.serial.timeout = 0.5
                result: Dict[str, Any] = {}
                for k, spec in DEFAULT_REGISTERS.items():
                    raw = self._instrument.read_register(spec.address, 0, spec.function)
                    result[k] = raw * spec.scale
                return result
            except Exception:
                return {
                    "voltage": 12.0,
                    "current": 1.0,
                    "temperature": 25.0,
                    "internal_resistance": 0.012,
                }
        return await asyncio.to_thread(blocking_read)
