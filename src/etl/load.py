from typing import Any, Dict, List

from psycopg2.extras import execute_values

from src.utils.db_connector import get_db_connection


def load_clean_telemetry(clean_records: List[Dict[str, Any]]) -> int:
    """Memasukkan batch data telemetri bersih ke tabel fact_server_telemetry."""
    if not clean_records:
        return 0

    insert_query = """
        INSERT INTO fact_server_telemetry (
            rack_id,
            recorded_at,
            temp_celcius,
            humidity_pct,
            power_usage_kw,
            cpu_load_pct,
            network_latency_ms
        )
        VALUES %s    
    """

    values = [
        (
            rec["rack_id"],
            rec["recorded_at"],
            rec["temp_celcius"],
            rec["humidity_pct"],
            rec["power_usage_kw"],
            rec["cpu_load_pct"],
            rec["network_latency_ms"],
        )
        for rec in clean_records
    ]

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            execute_values(cur, insert_query, values)

    print(
        f"[LOAD] Berhasil memuat {len(values)} record bersih ke 'fact_server_telemetry'.")
    return len(values)


def load_quarantine_anomalies(quarantine_records: List[Dict[str, Any]]) -> int:
    """Memasukkan batch data rusak/anomali ke tabel quarantine_telemetry_anomalies."""
    if not quarantine_records:
        return 0

    insert_query = """
        INSERT INTO quarantine_telemetry_anomalies (
            raw_payload,
            failure_reason,
            detected_at
        )
        VALUES %s
    """

    values = [
        (
            rec["raw_payload"],
            rec["failure_reason"],
            rec["detected_at"],
        )
        for rec in quarantine_records
    ]

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            execute_values(cur, insert_query, values)

    print(
        f"[QUARANTINE] Mencatat {len(values)} record anomali ke 'quarantine_telemetry_anomalies'.")
    return len(values)
