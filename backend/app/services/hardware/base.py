import abc
from typing import Dict, Any


class BatteryHardwareInterface(abc.ABC):
    @abc.abstractmethod
    async def read_metrics(self) -> Dict[str, Any]:
        ...

