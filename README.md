# Data Center Telemetry ETL Pipeline

End-to-end batch ETL pipeline untuk memproses, memvalidasi, dan menganalisis log telemetri sensor infrastruktur Data Center (suhu, kelembapan, konsumsi daya, beban CPU, dan latensi jaringan) ke dalam **PostgreSQL Data Warehouse (Star Schema)**.

## Arsitektur Pipeline

```text
[Sensor Simulator (JSON)] 
        │
        ▼
[Extract] ──► Membaca batch file mentah di data/raw/
        │
        ▼
[Transform] ─► Validasi aturan fisik & standardisasi UTC
        │
        ├──► (Valid)   ──► [Load] ──► fact_server_telemetry (PostgreSQL)
        └──► (Anomali) ──► [Load] ──► quarantine_telemetry_anomalies (PostgreSQL)
        │
        ▼
[Archive] ──► Memindahkan file terproses ke data/processed/ (Idempotency)