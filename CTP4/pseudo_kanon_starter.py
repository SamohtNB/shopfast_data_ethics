"""CTP 4 - Exercise 3 STARTER: pseudonymisation is not anonymisation.
Part A: an UNSALTED hash of an email can be reversed by anyone who has a list of emails.
Part B: k-anonymity of a 'harmless' export (postal code + birth year + tier).
"""
import hashlib, hmac
import pandas as pd

c = pd.read_csv("../shopfast-kit/data/customers.csv", dtype=str).drop_duplicates()
c["email"] = c["email"].str.strip().str.lower()
c = c[c["email"].notna()]

# ---------- Part A ----------
c["email_sha256"] = c["email"].map(lambda e: hashlib.sha256(e.encode()).hexdigest())          # what a junior engineer ships
# TODO A1: create c["email_hmac"] with hmac.new(SECRET, email, hashlib.sha256) - SECRET is a key kept outside Git
SECRET = b"your-secret-key-here"  # This should be kept outside of the code
c["email_hmac"] = c["email"].map(lambda e: hmac.new(SECRET, e.encode(), hashlib.sha256).hexdigest())

leaked = pd.read_csv("../shopfast-kit/data/marketing_campaign_export.csv", dtype=str)  # attacker has a list of emails
lookup = {hashlib.sha256(e.strip().lower().encode()).hexdigest(): e for e in leaked["email"].dropna()}
reid_plain = c["email_sha256"].map(lookup).notna().sum()
print(f"Part A - re-identified with a list of {len(lookup)} emails: plain SHA-256 = {reid_plain}")
# TODO A2: try the same attack on email_hmac. How many people can the attacker re-identify now? Why?
secret_lookup = {hmac.new(SECRET, e.strip().lower().encode(), hashlib.sha256).hexdigest(): e for e in leaked["email"].dropna()}
reid_hmac = c["email_hmac"].map(secret_lookup).notna().sum()
print(f"Part A - re-identified with a list of {len(secret_lookup)} emails: HMAC-SHA-256 = {reid_hmac}")

# ---------- Part B ----------
import re
c["birth_year"] = c["birth_date"].map(lambda v: int(re.search(r"(\d{4})", str(v)).group(1)) if re.search(r"(\d{4})", str(v)) else None)
qi = ["postal_code", "birth_year", "loyalty_tier"]          # quasi-identifiers of a 'harmless' export
k = c.groupby(qi)["customer_id"].transform("count")       # k = size of the group each row belongs to
print(f"Part B - {int((k == 1).sum())} of {len(c)} rows are unique (k=1) on {qi}")
# TODO B1: generalise - postal code -> 2-digit department, birth year -> decade. Recompute k. Enough?
export = c.copy()
export["postal_code"] = export["postal_code"].str[:2]
export["birth_year"] = export["birth_year"] - (export["birth_year"] % 10)
export["country_code"] = export["country"].str.strip().str.upper().replace({
    "FRANCE": "FR", "FRA": "FR",
    "GERMANY": "DE", "ALLEMAGNE": "DE", "DEU": "DE",
    "SPAIN": "ES", "ESPAGNE": "ES",
    "BELGIUM": "BE", "BELGIQUE": "BE", "BEL": "BE",
})
k = export.groupby(qi)["customer_id"].transform("count")
print(f"Part B - {int((k == 1).sum())} of {len(export)} rows are unique (k=1) on {qi}")

# TODO B2: generalise more (country instead of department) until k >= 5 for most rows
export["postal_code"] = export["country_code"]
k = export.groupby(qi)["customer_id"].transform("count")
print(f"Part B - {int((k == 1).sum())} of {len(export)} rows are unique (k=1) on {qi}")

# TODO B3: suppress (remove) the remaining rows with k < 5. How many rows did you lose? Is the export still useful?
export = export[k >= 5]
print(f"Part B - {len(export)} rows remain after suppressing rows with k < 5. {len(c) - len(export)} rows were lost.")

print(
    "Only after direct identifiers (customer_id, name, email, phone, address, exact birth date) are removed.\n"
    "Then generalize and suppress quasi-identifiers so every released group has k >= 5, and test linkage risks.\n"
    "Since k-anonymity alone cannot guarantee anonymity, export only after a documented privacy review."
)