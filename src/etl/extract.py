import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Tuple

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")


def extract_raw_files() -> Tuple[List[Dict[str, Any]], List[Path]]:
    """
    Membaca seluruh file telemetry_*.json yang ada di folder data/raw.
    Mengembalikan tuple: (kumpulan_semua_record, daftar_path_file_yang_dibaca)
    """
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    json_files = sorted(RAW_DIR.glob("telemetry_*.json"))

    if not json_files:
        print("[EXTRACT] Tidak ada file baru di data/raw.")
        return [], []

    all_records: List[Dict[str, Any]] = []
    valid_files: List[Path] = []

    for file_path in json_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_records.extend(data)
                    valid_files.append(file_path)
                else:
                    print(
                        f"[WARN] Format tidak sesuai (bukan list) pada {file_path.name}")
        except json.JSONDecodeError as err:
            print(f"[ERROR] Gagal membaca JSON rusak {file_path.name}: {err}")

    print(
        f"[EXTRACT] Berhasil membaca {len(all_records)} record dari {len(valid_files)} file.")
    return all_records, valid_files


def archive_processed_files(files: List[Path]) -> None:
    """Memindahkan file yang sudah selesai diproses ke folder data/processed."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for file_path in files:
        if file_path.exists():
            destination = PROCESSED_DIR / file_path.name
            shutil.move(str(file_path), str(destination))
            print(f"[ARCHIVE] Dipindahkan -> {destination}")


if __name__ == "__main__":
    records, files = extract_raw_files()
    if records:
        print(
            f"[PREVIEW] Contoh 1 record pertama:\n{json.dumps(records[0], indent=2)}")
