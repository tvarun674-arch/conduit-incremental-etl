import unittest, json
from pathlib import Path

r = json.loads(Path("report.json").read_text())


class Report(unittest.TestCase):
    def test_grain(self):
        keys = ["source"]
        self.assertEqual(len(r), len({tuple(x[k] for k in keys) for x in r}))

    def test_reconciliation(self):
        self.assertTrue(
            sum(x["rows"] for x in r) == 5000000
            and all(
                x["rows"] == x["cursor"]
                and x["cents"] == sum(i * 71 % 997 for i in range(x["rows"]))
                for x in r
            )
        )

    def test_complete(self):
        self.assertTrue(all(v is not None for row in r for v in row.values()))
