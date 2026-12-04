import pytest
from app.ingestion.cleaner import clean_address, clean_email, clean_name, clean_phone
from app.ingestion.readers import read_records, validate_file_extension
from app.ingestion.validator import validate_record, validate_schema


def test_clean_name():
    assert clean_name("  rahul   kumar  ") == "Rahul Kumar"
    assert clean_name("") is None


def test_clean_email():
    email, valid = clean_email("  RAHUL@MAIL.COM ")
    assert email == "rahul@mail.com"
    assert valid is True

    _, invalid = clean_email("not-an-email")
    assert invalid is False


def test_clean_phone():
    phone, valid = clean_phone("+91 98765-43210")
    assert phone == "9876543210"
    assert valid is True

    phone2, valid2 = clean_phone("098765 43210")
    assert phone2 == "9876543210"
    assert valid2 is True


def test_clean_address():
    assert clean_address("  12 M. G. Road,  Bengaluru ") == "12 MG Road, Bengaluru"
    assert clean_address("45 Park St.") == "45 Park Street"


def test_readers_csv_and_jsonl():
    fmt, rows = read_records("test.csv", b"customer_id,full_name\nCB1,Rahul Kumar\n")
    assert fmt == "CSV"
    assert len(rows) == 1
    assert rows[0]["customer_id"] == "CB1"

    fmt2, rows2 = read_records("test.jsonl", b'{"customer_id":"LN1","full_name":"Anita"}\n')
    assert fmt2 == "JSONL"
    assert len(rows2) == 1

    with pytest.raises(ValueError):
        validate_file_extension("bad.xlsx")


def test_schema_and_record_validation():
    with pytest.raises(ValueError):
        validate_schema("Core Banking", [{"customer_id": "CB1"}])

    issues = validate_record("Core Banking", {"customer_id": "", "full_name": "Test"})
    assert len(issues) == 1
    assert issues[0]["field_name"] == "customer_id"
