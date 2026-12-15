from datetime import timedelta
from typing import Any, Dict, List, Tuple

from prefect import flow, get_run_logger, task

from src.etl.extract import archive_processed_files, extract_raw_files
from src.etl.load import load_clean_telemetry, load_quarantine_anomalies
from src.etl.transform import transform_telemetry_batch
from src.generator.simulate_sensors import run_batch_simulation


@task(name="Generate Sensor Telemetry", retries=1)
def task_generate_data() -> None:
    logger = get_run_logger()
    logger.info("Menghasilkan batch data telemetri sensor baru...")
    run_batch_simulation()


@task(name="Extract Raw JSON Files")
def task_extract() -> Tuple[List[Dict[str, Any]], List[Any]]:
    logger = get_run_logger()
    raw_records, processed_files = extract_raw_files()
    logger.info(
        f"Berhasil mengekstrak {len(raw_records)} record dari {len(processed_files)} file.")
    return raw_records, processed_files


@task(name="Transform & Validate Telemetry")
def task_transform(
    raw_records: List[Dict[str, Any]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    logger = get_run_logger()
    clean_records, quarantine_records = transform_telemetry_batch(raw_records)
    logger.info(
        f"Hasil validasi -> Bersih: {len(clean_records)} | Anomali: {len(quarantine_records)}"
    )
    return clean_records, quarantine_records


@task(
    name="Load to PostgreSQL DW",
    retries=2,
    retry_delay_seconds=5,
)
def task_load(
    clean_records: List[Dict[str, Any]],
    quarantine_records: List[Dict[str, Any]],
) -> None:
    logger = get_run_logger()
    clean_count = load_clean_telemetry(clean_records)
    quarantine_count = load_quarantine_anomalies(quarantine_records)
    logger.info(
        f"Database updated -> Fact: +{clean_count} | Quarantine: +{quarantine_count}")


@task(name="Archive Processed JSON")
def task_archive(processed_files: List[Any]) -> None:
    logger = get_run_logger()
    archive_processed_files(processed_files)
    logger.info(
        f"Mengarsipkan {len(processed_files)} file ke data/processed/.")


@flow(name="Data Center Telemetry ETL Flow", log_prints=True)
def dc_telemetry_orchestrated_flow(simulate_new_data: bool = True) -> None:
    """
    Orkestrasi penuh ETL Data Center dengan pemantauan status dan auto-retry.
    """
    if simulate_new_data:
        task_generate_data()

    raw_records, processed_files = task_extract()

    if not raw_records:
        print("Tidak ada data baru untuk diproses. Flow selesai.")
        return

    clean_records, quarantine_records = task_transform(raw_records)
    task_load(clean_records, quarantine_records)
    task_archive(processed_files)


if __name__ == "__main__":
    # Menjalankan flow dengan jadwal otomatis setiap 5 menit (300 detik)
    dc_telemetry_orchestrated_flow.serve(
        name="dc-telemetry-5min-schedule",
        interval=timedelta(minutes=5),
    )
