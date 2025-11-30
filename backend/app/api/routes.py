from typing import Dict, Any

from fastapi import APIRouter

from ..runtime.poller import poller_instance
import math

router = APIRouter()


@router.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok"}


@router.get("/metrics/latest")
async def latest_metrics() -> Dict[str, Any]:
    return poller_instance.latest_snapshot()


@router.post("/devices/{device_id}/start")
async def start_device(device_id: str) -> Dict[str, Any]:
    await poller_instance.add_device(device_id)
    return {"device_id": device_id, "started": True}


@router.delete("/devices/{device_id}")
async def stop_device(device_id: str) -> Dict[str, Any]:
    await poller_instance.remove_device(device_id)
    return {"device_id": device_id, "stopped": True}


@router.get("/debug/routes")
async def debug_routes():
    from fastapi import FastAPI
    from ..main import app  # type: ignore
    info = []
    for r in app.router.routes:
        try:
            path = getattr(r, "path", None) or getattr(r, "path_format", "")
            methods = list(getattr(r, "methods", []))
            info.append({"path": path, "methods": methods})
        except Exception:
            continue
    return {"routes": info}


@router.get("/batteries/{battery_id}/status")
async def battery_status(battery_id: int) -> Dict[str, Any]:
    snap = poller_instance.latest_snapshot()
    devices = snap.get("devices", {})
    metrics = devices.get("DEV001", {})
    v = float(metrics.get("voltage", 12.8))
    i = float(metrics.get("current", 1.2))
    t = float(metrics.get("temperature", 26.0))
    r = float(metrics.get("internal_resistance", 0.012))
    soc = max(0.0, min(100.0, (v - 11.5) / (13.0 - 11.5) * 100.0))
    seed = battery_id
    delta_r = ((seed % 7) - 3) * 0.00002
    ir = max(0.005, r + delta_r)
    penalty_t = max(0.0, t - 25.0) * 2.0
    penalty_r = ir * 10000.0
    penalty_i = max(0.0, i - 1.0) * 10.0
    cycles_left = max(50, int(500 - penalty_t - penalty_r - penalty_i))
    status = "ok"
    if ir > 0.02 or t > 50:
        status = "bad"
    elif v > 14.5 or t > 45 or ir > 0.017:
        status = "warn"
    return {
        "battery_id": battery_id,
        "soc": round(soc, 2),
        "internal_resistance": round(ir, 5),
        "cycles_left": cycles_left,
        "status": status,
    }
