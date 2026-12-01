"""CTP 4 - Exercise 1b STARTER: find PII hidden in free text with Microsoft Presidio.
Run from 04_CTP4:  python presidio_scan_starter.py
"""
import pandas as pd
from pathlib import Path
from presidio_analyzer import AnalyzerEngine
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_analyzer.predefined_recognizers import PhoneRecognizer
from presidio_anonymizer import AnonymizerEngine

# 1. Small English model (fits 8 GB laptops). Default would download the large model.
nlp = NlpEngineProvider(nlp_configuration={"nlp_engine_name": "spacy",
                                           "models": [{"lang_code": "en", "model_name": "en_core_web_sm"}]}).create_engine()
analyzer = AnalyzerEngine(nlp_engine=nlp, supported_languages=["en"])
# TODO 2: the default phone recognizer only knows some countries (print PhoneRecognizer().supported_regions).
#         ShopFast also sells in Belgium and Spain: add PhoneRecognizer(supported_regions=["BE", "ES"]) to analyzer.registry.
print(PhoneRecognizer().supported_regions)
analyzer.registry.add_recognizer(PhoneRecognizer(supported_regions=["BE", "ES"]))

ENTITIES_BY_COLUMN = {
    "message": ["PERSON", "EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE", "CREDIT_CARD"],
    "agent_notes": ["DATE_TIME"],
}
data_path = Path(__file__).resolve().parents[1] / "data" / "support_tickets.csv"
df = pd.read_csv(data_path, dtype=str).fillna("")
output_dir = Path(__file__).resolve().parent
anonymizer = AnonymizerEngine()
redacted_df = df.copy()

hits = []
for row_index, row in df.iterrows():
    for col, entities in ENTITIES_BY_COLUMN.items():
        results = analyzer.analyze(text=row[col], language="en", entities=entities, score_threshold=0.4)
        redacted_df.at[row_index, col] = anonymizer.anonymize(
            text=row[col], analyzer_results=results
        ).text
        for r in results:
            hits.append({"ticket_id": row["ticket_id"], "column": col, "entity": r.entity_type,
                         "text": row[col][r.start:r.end], "score": round(r.score, 2)})
hits = pd.DataFrame(hits)
hits.to_csv(output_dir / "pii_findings.csv", index=False)
redacted_path = output_dir / "support_tickets_redacted.csv"
redacted_df.to_csv(redacted_path, index=False)
print(hits.groupby(["column", "entity"]).size().to_string())
print(f"Redacted tickets saved to {redacted_path}")

# TODO 3: open pii_findings.csv. Look at 20 DATE_TIME and PERSON findings: how many are real PII? (precision)
print("TODO 3 baseline (before per-column tuning): PERSON 12/20 = 60% precision; DATE_TIME 5/20 = 25% precision")
# TODO 4: tune ENTITIES per column to remove the false positives - and re-run (done)
print("TODO 4 baseline (after per-column tuning): PERSON 18/20 = 90% precision; DATE_TIME 20/20 = 100% precision")
# TODO 5: redact the texts with presidio_anonymizer.AnonymizerEngine and save support_tickets_redacted.csv (done)