import unittest
from graph_gate import audit

class Tests(unittest.TestCase):
    def check(self, tasks, expected):
        self.assertEqual(expected in [x["type"] for x in audit({"tasks":tasks})], True)
    def test_valid(self):
        self.assertEqual(audit({"tasks":[{"id":"A","depends_on":["B"]},{"id":"B"}]}), [])
    def test_empty(self):
        self.assertEqual(audit({"tasks":[]}), [])
    def test_missing(self):
        self.check([{"id":"A","depends_on":["Z"]}], "missing_dependency")
    def test_self_cycle(self):
        self.check([{"id":"A","depends_on":["A"]}], "dependency_cycle")
    def test_two_node_cycle(self):
        self.check([{"id":"A","depends_on":["B"]},{"id":"B","depends_on":["A"]}], "dependency_cycle")
    def test_duplicate_edge(self):
        self.check([{"id":"A","depends_on":["B","B"]},{"id":"B"}], "duplicate_dependency")
    def test_duplicate_id(self):
        self.check([{"id":"A"},{"id":"A"}], "duplicate_task_id")

if __name__ == "__main__":
    unittest.main()
