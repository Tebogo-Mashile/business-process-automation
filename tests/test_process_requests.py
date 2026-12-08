import sys
from pathlib import Path
import unittest
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from process_requests import process_requests

class PurchaseRequestTests(unittest.TestCase):
    def test_routes_valid_and_invalid_requests(self):
        data = pd.DataFrame([
            {"request_id":"1","requester":"A","supplier":"S","cost_centre":"C1","amount":100,"description":"Pens"},
            {"request_id":"2","requester":"B","supplier":"S","cost_centre":"C2","amount":6000,"description":"Laptop"},
            {"request_id":"3","requester":"C","supplier":"","cost_centre":"C3","amount":50,"description":"Cable"},
        ])
        result, exceptions = process_requests(data, 5000)
        self.assertEqual(result.workflow_status.tolist(),
                         ["READY_FOR_APPROVAL", "REQUIRES_MANAGER_APPROVAL", "REJECTED"])
        self.assertEqual(len(exceptions), 1)

if __name__ == "__main__":
    unittest.main()
