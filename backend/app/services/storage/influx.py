from typing import Optional, Dict, Any

try:
    from influxdb_client import InfluxDBClient, Point  # type: ignore
except Exception:
    InfluxDBClient = None
    Point = None


class InfluxClient:
    def __init__(self, url: str = "", token: str = "", org: str = "", bucket: str = ""):
        self.enabled = InfluxDBClient is not None and url and token and org and bucket
        self.url = url
        self.token = token
        self.org = org
        self.bucket = bucket
        self._client: Optional[InfluxDBClient] = None
        self._write_api = None
        if self.enabled:
            self._client = InfluxDBClient(url=self.url, token=self.token, org=self.org)
            self._write_api = self._client.write_api()

    def write_metrics(self, device_id: str, metrics: Dict[str, Any]) -> bool:
        if not self.enabled or Point is None or self._write_api is None:
            return False
        p = Point("bms_metrics").tag("device_id", device_id)
        for k, v in metrics.items():
            p = p.field(k, v)
        self._write_api.write(bucket=self.bucket, org=self.org, record=p)
        return True

