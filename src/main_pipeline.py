from src.etl.extract import archive_processed_files, extract_raw_files
from src.etl.load import load_clean_telemetry, load_quarantine_anomalies
from src.etl.transform import transform_telemetry_batch


def run_etl_pipeline() -> None:
    print("=== MEMULAI DATA CENTER TELEMETRY ETL PIPELINE ===")

    # 1. EXTRACT: Baca semua file JSON baru di data/raw
    raw_records, processed_files = extract_raw_files()
    if not raw_records:
        print("=== PIPELINE SELESAI (Tidak ada data baru untuk diproses) ===")
        return

    # 2. TRANSFORM: Validasi & pisahkan data bersih dari anomali
    clean_records, quarantine_records = transform_telemetry_batch(raw_records)
    print(
        f"[TRANSFORM] Hasil validasi -> Bersih: {len(clean_records)} | Anomali: {len(quarantine_records)}")

    # 3. LOAD: Masukkan ke PostgreSQL (dalam transaksi aman)
    load_clean_telemetry(clean_records)
    load_quarantine_anomalies(quarantine_records)

    # 4. ARCHIVE: Pindahkan file JSON mentah ke data/processed agar tidak diproses ulang
    archive_processed_files(processed_files)

    print("=== PIPELINE ETL SELESAI DENGAN SUKSES ===")


if __name__ == "__main__":
    run_etl_pipeline()
