import csv
import io
import unittest

import pandas as pd

from core.analysis import parse_uploaded_file, pick_text_columns, run_batch_scan, to_safe_csv
from core.incidents import create_incident, resolve_incidents, upsert_incident
from utils import assess_url, is_url, score_text_signals


class FakeVectorizer:
    def transform(self, texts):
        return texts


class FakeModel:
    def predict_proba(self, texts):
        return [[0.1, 0.9]]


class Upload(io.BytesIO):
    def __init__(self, name, data):
        super().__init__(data)
        self.name = name


class UrlTests(unittest.TestCase):
    def test_malformed_urls_do_not_crash(self):
        self.assertFalse(is_url("http://[a.b"))
        self.assertIn("Contains embedded URL", score_text_signals("claim http://[a.b now")["signals"])
        result = assess_url("http://[login.example.top")
        self.assertIn("URL is malformed", result["signals"])
        self.assertEqual(result["domain"], "login.example.top")

    def test_scoring(self):
        self.assertEqual(assess_url("https://example.com")["risk_score"], 0)
        risky = assess_url("http://192.168.0.1/login/verify/account?password=1")
        self.assertGreaterEqual(risky["risk_score"], 45)
        self.assertIn("Domain is an IP address", risky["signals"])


class BatchTests(unittest.TestCase):
    def test_csv_upload_text_columns_are_found(self):
        frame = parse_uploaded_file(Upload("a.csv", b"message,amount\nhello,1\n"))
        self.assertEqual(pick_text_columns(frame), ["message"])

    def test_unreadable_uploads_raise_value_error(self):
        for data in (b"", b"\xff\xfe\x00bad"):
            with self.assertRaises(ValueError):
                parse_uploaded_file(Upload("a.csv", data))

    def test_batch_survives_malformed_rows(self):
        frame = pd.DataFrame({"m": ["http://[a.b", "http://bit.ly/x", None, "hello"]})
        self.assertEqual(len(run_batch_scan(frame, "m", FakeModel(), FakeVectorizer())), 3)

    def test_csv_export_escapes_formulas(self):
        frame = pd.DataFrame({"input": ["=1+1", "@cmd", "safe"], "risk_score": [-5, 1, 2]})
        rows = list(csv.reader(io.StringIO(to_safe_csv(frame).decode())))
        self.assertEqual([r[0] for r in rows[1:]], ["'=1+1", "'@cmd", "safe"])
        self.assertEqual(rows[1][1], "-5")


class IncidentTests(unittest.TestCase):
    def test_repeat_is_merged_then_resolved(self):
        result = {"risk_score": 90, "risk_band": "Critical", "input_type": "Text", "normalized_value": "Pay now"}
        queue = []
        self.assertEqual(upsert_incident(queue, create_incident(result, "Live", 60)), "created")
        self.assertEqual(upsert_incident(queue, create_incident(result, "Batch", 60)), "updated")
        self.assertEqual((len(queue), queue[0]["hits"]), (1, 2))
        self.assertEqual(resolve_incidents(queue, [queue[0]["incident_id"]]), 1)

    def test_below_threshold_is_ignored(self):
        self.assertIsNone(create_incident({"risk_score": 10}, "Live", 60))


if __name__ == "__main__":
    unittest.main()
