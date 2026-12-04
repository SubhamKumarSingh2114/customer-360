from app.matching.engine import evaluate_pair


def test_exact_email_match_is_confirmed():
    a = {"id": 1, "std_full_name": "Rahul Kumar", "std_email": "rahul@mail.com", "std_phone": "9876543210", "std_address": "12 MG Road"}
    b = {"id": 2, "std_full_name": "Rahul K.", "std_email": "rahul@mail.com", "std_phone": None, "std_address": None}
    res = evaluate_pair(a, b, threshold=85.0)
    assert res.classification == "Confirmed"
    assert "email" in res.exact_match_fields


def test_fuzzy_name_with_phone_is_confirmed():
    a = {"id": 1, "std_full_name": "Anita Sharma", "std_email": None, "std_phone": "9876543210", "std_address": "10 Park Street"}
    b = {"id": 2, "std_full_name": "Anita Sharmma", "std_email": None, "std_phone": "9876543210", "std_address": "10 Park Street"}
    res = evaluate_pair(a, b, threshold=85.0)
    assert res.classification == "Confirmed"
    assert res.name_similarity >= 85.0


def test_phone_alone_is_not_auto_confirmed():
    a = {"id": 1, "std_full_name": "Rahul Kumar", "std_email": None, "std_phone": "9876543210", "std_address": "12 MG Road"}
    b = {"id": 2, "std_full_name": "Priya Verma", "std_email": None, "std_phone": "9876543210", "std_address": "99 Brigade Road"}
    res = evaluate_pair(a, b, threshold=85.0)
    assert res.classification == "Possible"
