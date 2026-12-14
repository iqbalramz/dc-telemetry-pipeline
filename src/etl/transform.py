import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple


def validate_record(record: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Memvalidasi satu record telemtri sensor berdasarkan aturan fisik data center.
    Mengembalikan tuple: (is_valid, failure_reason)
    """
    required_fields = [
        "rack_id",
        "recorded_at",
        "temp_celcius",
        "humidity_pct",
        "power_usage_kw",
        "cpu_load_pct",
        "network_latency_ms",
    ]

    # 1. Cek kelengkapan filed & nilai None/Null
    for field in required_fields:
        if field not in record or record[field] is None:
            return False, f"Missing or null value on field: {field}"

    # 2. Validasi rentang suhu fisik yang masuk akal (0°C s.d. 80°C)
    temp = record["temp_celcius"]
    if not isinstance(temp, (int, float)) or isinstance(temp, bool) or temp < 0.0 or temp > 80.0:
        return False, f"Out-of-range temperature value: {temp}"

    # 3. Validasi konsumsi daya (tidak boleh negatif atau melebihi 50 kw/rak)
    power = record["power_usage_kw"]
    if not isinstance(power, (int, float)) or isinstance(power, bool) or power < 0.0 or power > 50.0:
        return False, f"Invalid power usage value: {power}"

    # 4. Validasi kelembapan (0% s.d. 100%)
    humidity = record["humidity_pct"]
    if not isinstance(humidity, (int, float)) or isinstance(humidity, bool) or humidity < 0.0 or humidity > 100.0:
        return False, f"Invalid humidity percentage: {humidity}"

    # 5. Validasi beban CPU (0% s.d. 100%)
    cpu = record["cpu_load_pct"]
    if not isinstance(cpu, (int, float)) or isinstance(cpu, bool) or cpu < 0.0 or cpu > 100.0:
        return False, f"Invalid CPU load percentage: {cpu}"

    # 6. Validasi format timestamp ISO-8601
    try:
        datetime.fromisoformat(record["recorded_at"].replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return False, f"Invalid ISO timestamp format: {record.get('recorded_at')}"

    return True, ""


def standardize_clean_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """Menstandarkan format tipe data dan zona waktu (UTC) sebelum dimuat ke PostgreSQL."""
    dt_utc = datetime.fromisoformat(record["recorded_at"].replace("Z", "+00:00")).astimezone(
        timezone.utc
    )

    return {
        "rack_id": str(record["rack_id"]).strip().upper(),
        "recorded_at": dt_utc.isoformat(),
        "temp_celcius": round(float(record["temp_celcius"]), 2),
        "humidity_pct": round(float(record["humidity_pct"]), 2),
        "power_usage_kw": round(float(record["power_usage_kw"]), 3),
        "cpu_load_pct": round(float(record["cpu_load_pct"]), 2),
        "network_latency_ms": round(float(record["network_latency_ms"]), 2),
    }


def transform_telemetry_batch(
    raw_records: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Memisahkan batch data mentah menjadi dua list:
    - clean_records: siap masuk ke tabel 'fact_server_telemetry'
    - quarantine_records: siap masuk ke tabel 'quarantine_telemetry_anomalies'
    """
    clean_records: List[Dict[str, Any]] = []
    quarantine_records: List[Dict[str, Any]] = []

    for record in raw_records:
        is_valid, reason = validate_record(record)

        if is_valid:
            clean_records.append(standardize_clean_record(record))
        else:
            quarantine_records.append(
                {
                    "raw_payload": json.dumps(record),
                    "failure_reason": reason,
                    "detected_at": datetime.now(timezone.utc).isoformat(),
                }
            )

    return clean_records, quarantine_records


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[2]
    raw_dir = project_root / "data" / "raw"
    json_files = sorted(raw_dir.glob("telemetry_*.json"))

    if not json_files:
        print("[WARN] Belum ada file di data/raw.")
    else:
        all_sample = []
        for jf in json_files:
            with open(jf, "r", encoding="utf-8") as f:
                all_sample.extend(json.load(f))

        clean_data, anomaly_data = transform_telemetry_batch(all_sample)
        print(f"[TRANSFORM] Total record diproses   : {len(all_sample)}")
        print(f"            Record bersih (OK)      : {len(clean_data)}")
        print(f"            Record anomali          : {len(anomaly_data)}")
