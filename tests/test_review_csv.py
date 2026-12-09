import csv
import io
import unittest
from svitlo_data.review_csv import review_csv

class ReviewTests(unittest.TestCase):
    def test_missing_and_candidate(self):
        report = {"dates": ["2026-12-09","2026-12-10"], "operators": [
            {"region":"a","operator":"a","status":"candidate_unverified","groups":[
                {"group":"1.1","days":{"2026-12-09":{"schedule":{"intervals":[
                    {"start":"2026-12-09T22:00:00+02:00","end":"2026-12-10T00:00:00+02:00","state":"off"}]}},
                    "2026-12-10":{"quality":"missing_or_invalid"}}}]},
            {"region":"b","operator":"b","status":"not_connected","groups":[]}]}
        rows = list(csv.DictReader(io.StringIO(review_csv(report))))
        self.assertEqual(len(rows),4)
        self.assertEqual(rows[0]["off"],"22:00–24:00")
        self.assertEqual(rows[1]["status"],"missing_or_invalid")
        self.assertEqual(rows[2]["status"],"not_connected")
        self.assertEqual(rows[2]["off"],"")
