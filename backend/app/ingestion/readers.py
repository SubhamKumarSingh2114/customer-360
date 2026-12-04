import csv
import io
import json
from typing import Any


SUPPORTED_EXTENSIONS = {".csv", ".jsonl"}


def validate_file_extension(filename: str) -> str:
    lower = filename.lower().strip()
    if lower.endswith(".csv"):
        return "CSV"
    if lower.endswith(".jsonl"):
        return "JSONL"
    raise ValueError(f"Unsupported file extension for '{filename}'. Allowed: .csv, .jsonl")


def read_csv_bytes(content: bytes) -> list[dict[str, Any]]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV file is empty or missing header row.")
    return [dict(row) for row in reader]


def read_jsonl_bytes(content: bytes) -> list[dict[str, Any]]:
    text = content.decode("utf-8-sig")
    records: list[dict[str, Any]] = []
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON on line {idx}: {exc}") from exc
        if not isinstance(obj, dict):
            raise ValueError(f"Line {idx} must be a JSON object.")
        records.append(obj)
    if not records:
        raise ValueError("JSONL file contains no records.")
    return records


def read_records(filename: str, content: bytes) -> tuple[str, list[dict[str, Any]]]:
    file_format = validate_file_extension(filename)
    if file_format == "CSV":
        return file_format, read_csv_bytes(content)
    return file_format, read_jsonl_bytes(content)
