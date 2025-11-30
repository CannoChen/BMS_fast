from typing import Dict, Any, List

from ..tasks.jobs import send_alert
from .storage.sql import SqlStorage


class AlertEvaluator:
    def __init__(self):
        self.sql = SqlStorage()

    def thresholds(self) -> Dict[str, float]:
        cfg = self.sql.get_config()
        return {
            "voltage_high": float(cfg.get("th_voltage_high", "14.5")),
            "temperature_high": float(cfg.get("th_temperature_high", "45")),
            "ir_high": float(cfg.get("th_ir_high", "0.02")),
        }

    def evaluate(self, device_id: str, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        th = self.thresholds()
        events: List[Dict[str, Any]] = []
        v = metrics.get("voltage")
        t = metrics.get("temperature")
        r = metrics.get("internal_resistance")
        if isinstance(v, (int, float)) and v > th["voltage_high"]:
            events.append({"type": "voltage_high", "value": v})
        if isinstance(t, (int, float)) and t > th["temperature_high"]:
            events.append({"type": "temperature_high", "value": t})
        if isinstance(r, (int, float)) and r > th["ir_high"]:
            events.append({"type": "internal_resistance_high", "value": r})
        for e in events:
            send_alert({"device_id": device_id, "event": e, "metrics": metrics})
        return events

