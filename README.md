# Data Center Telemetry ETL Pipeline

End-to-end automated batch ETL pipeline untuk memproses, memvalidasi, dan menganalisis log telemetri sensor infrastruktur Data Center (suhu, kelembapan, konsumsi daya, beban CPU, dan latensi jaringan) ke dalam **PostgreSQL Data Warehouse (Star Schema)** dengan orkestrasi **Prefect**.

## Arsitektur Pipeline

```text
                ┌─────────────────────────────────────────────┐
                │      Prefect Orchestrator (5-Min Cron)      │
                └──────────────────────┬──────────────────────┘
                                       ▼
[Sensor Simulator (JSON)] ──► [Extract: data/raw/]
                                       │
                                       ▼
                             [Transform & Validate]
                                       │
                  ┌────────────────────┴────────────────────┐
                  ▼ (Valid)                                 ▼ (Anomali)
     [Load: fact_server_telemetry]           [Load: quarantine_telemetry_anomalies]
                  │                                         │
                  └────────────────────┬────────────────────┘
                                       ▼
                          [Archive: data/processed/]


Fitur Utama & Praktik Data Engineering

Workflow Orchestration & Scheduling (Prefect): Mengotomatiskan seluruh siklus ETL setiap 5 menit lengkap dengan mekanisme auto-retry pada tugas database serta pemantauan eksekusi secara real-time melalui Prefect Dashboard (http://127.0.0.1:4200).

Star Schema Data Warehouse (PostgreSQL): Memisahkan tabel dimensi master rak (dim_racks), tabel fakta telemetri (fact_server_telemetry dengan kolom generated is_temp_warning untuk deteksi dini hotspot), dan tabel karantina (quarantine_telemetry_anomalies).

Data Quality & Quarantine Pattern: Data sensor yang rusak (null, suhu ekstrem -999°C, atau daya negatif) diisolasi secara otomatis beserta alasan kegagalannya tanpa menghentikan keseluruhan batch ETL.

Idempotency & Safe Transactions: Menggunakan psycopg2 context manager dengan commit/rollback otomatis serta pengarsipan file JSON terproses agar pipeline aman dijalankan ulang tanpa duplikasi data.

Automated Unit Testing & SQL Analytics: Dilengkapi unit test menggunakan pytest dan kueri analitik operasional (menggunakan Window Functions LAG & conditional aggregation).


Tech Stack
Language: Python 3.12

Orchestrator: Prefect

Data Warehouse: PostgreSQL 15 (Docker)

Testing: Pytest

Database Driver: Psycopg2 & Python-dotenv


Struktur Proyek

dc-telemetry-pipeline/
├── data/
│   ├── raw/                    # Landing zone file JSON telemetri baru
│   └── processed/              # Arsip file JSON yang telah berhasil dimuat
├── sql/
│   ├── ddl_schema.sql          # Skema tabel Star Schema & Quarantine
│   ├── seed_dimensions.sql     # Data master 10 rak server (Zona A & Zona B)
│   └── analytics_queries.sql   # Kueri analitik SLA suhu, daya, & kualitas data
├── src/
│   ├── etl/
│   │   ├── extract.py          # Pembacaan batch file JSON & pengarsipan
│   │   ├── transform.py        # Validasi kualitas data & standardisasi UTC
│   │   └── load.py             # Batch insert ke PostgreSQL (execute_values)
│   ├── generator/
│   │   └── simulate_sensors.py # Simulator telemetri 10 rak + injeksi anomali
│   ├── utils/
│   │   └── db_connector.py     # Koneksi PostgreSQL berbasis .env
│   ├── main_pipeline.py        # Skrip eksekusi ETL manual (standalone)
│   └── orchestrator_flow.py    # Prefect Flow, Tasks, auto-retry & scheduler
├── tests/
│   └── test_transform.py       # Unit test logika transformasi (pytest)
├── docker-compose.yml          # Layanan PostgreSQL 15 (port 5433)
├── requirements.txt            # Dependensi Python
└── README.md


Cara Menjalankan Proyek
1. Nyalakan Database PostgreSQL via Docker
        docker-compose up -d
   (Jalankan sql/ddl_schema.sql dan sql/seed_dimensions.sql pada database dc_telemetry_dw di port 5433).

2. Aktifkan Virtual Environment & Instal Dependensi
        python -m venv .venv
        .\.venv\Scripts\Activate.ps1
        pip install -r requirements.txt

3. Jalankan Unit Test
        python -m pytest -v

4. Jalankan Pipeline
   Opsi A: Orkestrasi Terjadwal dengan Prefect (Direkomendasikan)
   Buka dua terminal dengan .venv aktif:

   Terminal 1 — Jalankan Server & Dashboard UI Prefect:
   prefect config set PREFECT_API_URL="[http://127.0.0.1:4200/api](http://127.0.0.1:4200/api)"
   prefect server start

   (Buka http://127.0.0.1:4200 di browser untuk memantau Flow Runs dan Deployments).

   Terminal 2 — Jalankan Worker & Jadwal Otomatis (Setiap 5 Menit):
   python -m src.orchestrator_flow

   Opsi B: Eksekusi Manual Satu Kali (Standalone)
   python src/generator/simulate_sensors.py
   python -m src.main_pipeline