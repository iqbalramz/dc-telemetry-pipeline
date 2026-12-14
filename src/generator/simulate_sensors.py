import json
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

RAW_DATA_DIR = Path("data/raw")

RACK_CONFIGS = [
    {"rack_id": "RACK-A01", "base_temp": 22.5, "base_power": 5.2},
    {"rack_id": "RACK-A02", "base_temp": 23.0, "base_power": 5.8},
    {"rack_id": "RACK-A03", "base_temp": 22.8, "base_power": 4.9},
    {"rack_id": "RACK-A04", "base_temp": 23.5, "base_power": 6.1},
    {"rack_id": "RACK-A05", "base_temp": 24.0, "base_power": 6.5},
    # Zona B: High-Density Racks
    {"rack_id": "RACK-B01", "base_temp": 26.5, "base_power": 13.5},
    {"rack_id": "RACK-B02", "base_temp": 27.2, "base_power": 14.8},
    {"rack_id": "RACK-B03", "base_temp": 28.0, "base_power": 15.2},
    {"rack_id": "RACK-B04", "base_temp": 26.8, "base_power": 12.9},
    {"rack_id": "RACK-B05", "base_temp": 27.5, "base_power": 14.1},
]


def generate_single_reading(rack: Dict[str, Any], timestamp_iso: str) -> Dict[str, Any]:
    """Menghasilkan satu baris pembacaam sensor dengan variasi realistis & peluang anomali."""
    # Simulasi 5% peluang sensor bermasalah (data kotor)
    is_corrupt = random.random() < 0.05

    if is_corrupt:
        corrupt_type = random.choice(
            ["null_temp", "sensor_glitch", "negative_power"])
        return {
            "rack_id": rack["rack_id"],
            "recorded_at": timestamp_iso,
            "temp_celcius": None if corrupt_type == "null_temp" else -999.0,
            "humidity_pct": round(random.uniform(40.0, 55.0), 2),
            "power_usage_kw": -1.5 if corrupt_type == "negative_power" else rack["base_power"],
            "cpu_load_pct": round(random.uniform(20.0, 85.0), 2),
            "network_latency_ms": round(random.uniform(0.5, 5.0), 2),
        }

    # Simulasi 10% peluang lonjakan beban kerja (hotspot event)
    is_spike = random.random() < 0.10
    temp_offset = random.uniform(
        2.5, 4.5) if is_spike else random.uniform(-0.8, 1.2)
    power_offset = random.uniform(
        1.5, 3.0) if is_spike else random.uniform(-0.5, 0.8)

    return {
        "rack_id": rack["rack_id"],
        "recorded_at": timestamp_iso,
        "temp_celcius": round(rack["base_temp"] + temp_offset, 2),
        "humidity_pct": round(random.uniform(42.0, 52.0), 2),
        "power_usage_kw": round(max(0.5, rack["base_power"] + power_offset), 3),
        "cpu_load_pct": round(random.uniform(65.0, 96.0) if is_spike else random.uniform(25.0, 65.0), 2),
        "network_latency_ms": round(random.uniform(2.0, 12.0) if is_spike else random.uniform(0.4, 2.5), 2),
    }


def run_batch_simulation() -> Path:
    """Membuat satu batch file JSON berisi telemetri seluruh rak dan menyimpannya ke data/raw."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    now_utc = datetime.now(timezone.utc)
    timestamp_iso = now_utc.isoformat()
    file_stamp = now_utc.strftime("%Y%m%d_%H%M%S_%f")

    batch_records: List[Dict[str, Any]] = [
        generate_single_reading(rack, timestamp_iso) for rack in RACK_CONFIGS
    ]

    output_file = RAW_DATA_DIR / f"telemetry_{file_stamp}.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(batch_records, f, indent=2)

    print(
        f"[INFO] Berhasil menghasilkan {len(batch_records)} record telemetri -> {output_file}")


if __name__ == "__main__":
    run_batch_simulation()
