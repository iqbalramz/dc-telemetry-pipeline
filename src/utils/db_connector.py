import os
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

import psycopg2
from dotenv import load_dotenv
from psycopg2.extensions import connection as PgConnection

# Memuat variabel dari file .env di folder utama proyek
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@contextmanager
def get_db_connection() -> Generator[PgConnection, None, None]:
    """
    Context manager untuk membuka dan menutup koneksi PostgreSQL secara aman.
    Otomatis melakukan commit jika sukses, atau rollback jika terjadi error.
    """
    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", '5433')),
        dbname=os.getenv("POSTGRES_DB", "dc_telemetry_dw"),
        user=os.getenv("POSTGRES_USER", "de_admin"),
        password=os.getenv("POSTGRES_PASSWORD", "dc_secret_pass"),
    )
    try:
        yield conn
        conn.commit()
    except Exception as err:
        conn.rollback()
        raise err
    finally:
        conn.close()
