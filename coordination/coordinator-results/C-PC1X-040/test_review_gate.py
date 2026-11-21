import unittest
from review_gate import audit

class GateTests(unittest.TestCase):
    def test_submitted_dependency_is_not_ready(self):
        q={"tasks":[{"id":"A","status":"submitted"}, {"id":"B","status":"pending","depends_on":["A"]}]}
        self.assertEqual(audit(q), [{"task":"B","type":"not_integration_ready","ids":["A"]}])
    def test_accepted_dependency_is_ready(self):
        q={"tasks":[{"id":"A","status":"accepted"}, {"id":"B","status":"pending","depends_on":["A"]}]}
        self.assertEqual(audit(q), [])
    def test_missing_dependency(self):
        q={"tasks":[{"id":"B","status":"pending","depends_on":["X"]}]}
        self.assertEqual(audit(q)[0]["type"], "missing_dependency")
    def test_invalid_acceptance(self):
        q={"tasks":[{"id":"A","status":"submitted"}, {"id":"B","status":"accepted","depends_on":["A"]}]}
        self.assertEqual(audit(q)[0]["type"], "accepted_with_unaccepted_dependency")
    def test_duplicate_ids(self):
        with self.assertRaises(ValueError): audit({"tasks":[{"id":"A"},{"id":"A"}]})

if __name__=="__main__": unittest.main()
