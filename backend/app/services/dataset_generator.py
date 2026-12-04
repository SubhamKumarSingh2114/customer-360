import csv
import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh", "Ayaan",
    "Krishna", "Ishaan", "Shaurya", "Atharv", "Neeraj", "Rohan", "Rahul", "Vikram",
    "Ananya", "Diya", "Saanvi", "Aadhya", "Kiara", "Myra", "Pari", "Anika",
    "Navya", "Riya", "Ira", "Meera", "Priya", "Neha", "Kavya", "Pooja",
    "Siddharth", "Karan", "Nikhil", "Manish", "Suresh", "Rajesh", "Amit", "Deepak",
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Reddy", "Nair",
    "Iyer", "Menon", "Joshi", "Kulkarni", "Deshmukh", "Mehta", "Shah", "Agarwal",
    "Bansal", "Malhotra", "Kapoor", "Khanna", "Chopra", "Bhatia", "Saxena", "Sinha",
    "Rao", "Naidu", "Chowdhury", "Banerjee", "Chatterjee", "Mukherjee", "Das", "Bose",
]

STREETS = [
    "MG Road", "Brigade Road", "Park Street", "Linking Road", "Anna Salai",
    "Banjara Hills", "Jubilee Hills", "Indiranagar 100 Feet Road", "Koramangala 4th Block",
    "Connaught Place", "Marine Drive", "FC Road", "Law College Road", "SG Highway",
]

CITIES = [
    "Mumbai", "Bengaluru", "Delhi", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"
]

EMAIL_DOMAINS = ["gmail.com", "outlook.com", "yahoo.com", "bankmail.in", "proton.me"]
ACCOUNT_TYPES = ["Savings", "Checking", "Salary", "Premium Savings"]
CARD_TYPES = ["Platinum", "Gold", "Titanium", "Cashback"]
CARD_STATUSES = ["Active", "Active", "Active", "Blocked"]
LOAN_TYPES = ["Home Loan", "Personal Loan", "Auto Loan", "Education Loan"]
LOAN_STATUSES = ["Active", "Active", "Closed", "Pending"]
TX_TYPES = ["Purchase", "Transfer", "Withdrawal", "Payment", "Refund"]
TX_STATUSES = ["Completed", "Completed", "Completed", "Pending", "Failed"]
MERCHANTS = [
    "Amazon India", "Flipkart", "Swiggy", "Zomato", "BigBasket", "Uber",
    "Ola Cabs", "Reliance Digital", "BookMyShow", "Apollo Pharmacy",
    "Indian Oil", "Tata Power", "Airtel", "JioMart", "MakeMyTrip",
]


def _introduce_name_variation(name: str, rng: random.Random) -> str:
    r = rng.random()
    parts = name.split()
    if r < 0.15 and len(parts) == 2:
        return f"{parts[0]} {parts[1][0]}."
    if r < 0.30:
        return f"  {parts[0]}   {parts[1]}  "
    if r < 0.42 and len(name) > 5:
        idx = rng.randint(1, len(name) - 2)
        if name[idx].isalpha():
            return name[:idx] + name[idx] + name[idx:]
    return name


def _introduce_email_variation(email: str, rng: random.Random) -> str:
    r = rng.random()
    if r < 0.25:
        return email.upper()
    if r < 0.45:
        return f"  {email.capitalize()} "
    return email


def _introduce_phone_variation(phone: str, rng: random.Random) -> str:
    digits = phone[-10:]
    r = rng.random()
    if r < 0.30:
        return f"+91 {digits[:5]}-{digits[5:]}"
    if r < 0.55:
        return f"0{digits[:4]} {digits[4:]}"
    if r < 0.75:
        return f"+91-{digits}"
    return digits


def _introduce_address_variation(address: str, rng: random.Random) -> str:
    r = rng.random()
    if r < 0.30:
        return address.replace("Road", "Rd.").replace("Street", "St.")
    if r < 0.50:
        return address.replace("MG Road", "M. G. Road").replace("FC Road", "F. C. Road")
    if r < 0.65:
        return f"  {address}  "
    return address


def generate_datasets(
    output_dir: Path,
    seed: int = 42,
    target_golden: int = 1771,
    core_count: int = 1560,
    cc_count: int = 975,
    loan_count: int = 580,
    tx_count: int = 6841,
) -> dict[str, Any]:
    """Generate reproducible synthetic banking datasets with exact target counts."""
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Create 1,771 unique ground-truth identities
    identities: list[dict[str, Any]] = []
    base_date = datetime(1975, 1, 1)
    for i in range(target_golden):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        full_name = f"{first} {last}"
        email = f"{first.lower()}.{last.lower()}{i + 1}@{rng.choice(EMAIL_DOMAINS)}"
        phone = f"9{rng.randint(100000000, 999999999)}"
        street = rng.choice(STREETS)
        city = rng.choice(CITIES)
        house_no = rng.randint(1, 450)
        address = f"{house_no} {street}, {city}"
        dob = (base_date + timedelta(days=rng.randint(0, 11000))).strftime("%Y-%m-%d")
        reg_date = (datetime(2019, 1, 1) + timedelta(days=rng.randint(0, 2200))).strftime("%Y-%m-%d")

        identities.append({
            "idx": i,
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "address": address,
            "dob": dob,
            "reg_date": reg_date,
        })

    # 2. Assign identities to systems so every identity appears at least once
    # Total records = 1560 + 975 + 580 = 3115 across 1771 identities
    all_indices = list(range(target_golden))
    rng.shuffle(all_indices)

    core_indices = set(all_indices[:core_count])
    remaining = [idx for idx in all_indices if idx not in core_indices]
    # Put all remaining (1771 - 1560 = 211) into Credit Card, then fill up to 975
    cc_indices = set(remaining[:min(len(remaining), cc_count)])
    still_needed_cc = cc_count - len(cc_indices)
    cc_pool = [idx for idx in all_indices if idx not in cc_indices]
    rng.shuffle(cc_pool)
    cc_indices.update(cc_pool[:still_needed_cc])

    covered = core_indices | cc_indices
    uncovered = [idx for idx in all_indices if idx not in covered]
    loan_indices = set(uncovered)
    still_needed_loan = loan_count - len(loan_indices)
    loan_pool = [idx for idx in all_indices if idx not in loan_indices]
    rng.shuffle(loan_pool)
    loan_indices.update(loan_pool[:still_needed_loan])

    assert len(core_indices) == core_count
    assert len(cc_indices) == cc_count
    assert len(loan_indices) == loan_count
    assert len(core_indices | cc_indices | loan_indices) == target_golden

    core_rows: list[dict[str, Any]] = []
    cc_rows: list[dict[str, Any]] = []
    loan_rows: list[dict[str, Any]] = []
    all_source_ids: list[str] = []

    for seq, idx in enumerate(sorted(core_indices), start=1001):
        ident = identities[idx]
        cid = f"CB{seq}"
        all_source_ids.append(cid)
        core_rows.append({
            "customer_id": cid,
            "full_name": ident["full_name"],
            "email": ident["email"] if rng.random() > 0.02 else "",
            "phone_number": _introduce_phone_variation(ident["phone"], rng) if rng.random() > 0.02 else "",
            "address": ident["address"],
            "date_of_birth": ident["dob"],
            "account_type": rng.choice(ACCOUNT_TYPES),
            "registration_date": ident["reg_date"],
        })

    for seq, idx in enumerate(sorted(cc_indices), start=2001):
        ident = identities[idx]
        cid = f"CC{seq}"
        all_source_ids.append(cid)
        cc_rows.append({
            "customer_id": cid,
            "full_name": _introduce_name_variation(ident["full_name"], rng),
            "email": _introduce_email_variation(ident["email"], rng),
            "phone_number": _introduce_phone_variation(ident["phone"], rng),
            "card_number": f"XXXX-XXXX-XXXX-{rng.randint(1000, 9999)}",
            "card_type": rng.choice(CARD_TYPES),
            "card_status": rng.choice(CARD_STATUSES),
            "registration_date": ident["reg_date"],
        })

    for seq, idx in enumerate(sorted(loan_indices), start=3001):
        ident = identities[idx]
        cid = f"LN{seq}"
        all_source_ids.append(cid)
        loan_rows.append({
            "customer_id": cid,
            "full_name": _introduce_name_variation(ident["full_name"], rng),
            "email": _introduce_email_variation(ident["email"], rng),
            "phone_number": _introduce_phone_variation(ident["phone"], rng),
            "address": _introduce_address_variation(ident["address"], rng),
            "loan_id": f"LOAN-{seq}",
            "loan_type": rng.choice(LOAN_TYPES),
            "loan_amount": round(rng.uniform(50000, 2500000), 2),
            "loan_status": rng.choice(LOAN_STATUSES),
        })

    # 3. Generate 6,841 transactions linked to source_customer_ids
    tx_rows: list[dict[str, Any]] = []
    tx_start = datetime(2025, 1, 1)
    for t in range(1, tx_count + 1):
        tx_date = (tx_start + timedelta(days=rng.randint(0, 364))).strftime("%Y-%m-%d")
        tx_rows.append({
            "transaction_id": f"TXN{t:06d}",
            "customer_source_id": rng.choice(all_source_ids),
            "transaction_date": tx_date,
            "transaction_type": rng.choice(TX_TYPES),
            "amount": round(rng.uniform(50.0, 45000.0), 2),
            "merchant": rng.choice(MERCHANTS),
            "transaction_status": rng.choice(TX_STATUSES),
        })

    # Write files
    _write_csv(output_dir / "core_banking.csv", core_rows)
    _write_csv(output_dir / "credit_card.csv", cc_rows)
    _write_jsonl(output_dir / "loan_system.jsonl", loan_rows)
    _write_csv(output_dir / "transactions.csv", tx_rows)

    return {
        "core_banking": len(core_rows),
        "credit_card": len(cc_rows),
        "loan_system": len(loan_rows),
        "total_customer_records": len(core_rows) + len(cc_rows) + len(loan_rows),
        "transactions": len(tx_rows),
        "total_landed_rows": len(core_rows) + len(cc_rows) + len(loan_rows) + len(tx_rows),
        "unique_identities": target_golden,
    }


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    summary = generate_datasets(Path("data/generated"))
    print(json.dumps(summary, indent=2))
