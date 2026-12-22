import copy
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "market-sizer")
SCRIPT = os.path.join(SKILL, "scripts", "size_market.py")

MODEL = {
    "market": "Nursing covers, US", "currency": "USD", "year": 2024,
    "facts": [
        {"id": "F1", "label": "Births", "base": 3664292, "unit": "mother/year",
         "kind": "sourced", "url": "https://example.com", "data_year": 2021},
        {"id": "F2", "label": "Start breastfeeding", "base": 0.832, "unit": "share",
         "kind": "sourced", "url": "https://example.com", "data_year": 2021},
        {"id": "F3", "label": "Price", "base": 55, "unit": "USD/cover", "kind": "user"},
        {"id": "F4", "label": "Covers per mother", "low": 0.8, "base": 1, "high": 1.5,
         "unit": "cover/mother", "kind": "assumption", "note": "one each"},
        {"id": "F5", "label": "Wants a cover", "low": 0.3, "base": 0.43, "high": 0.5,
         "unit": "share", "kind": "assumption", "note": "proxy"}],
    "methods": [{"id": "bu", "primary": True, "segments": [
        {"name": "New mothers", "chain": ["F1", "F2", "F4", "F3"], "sam": ["F5"]}]}]}


class SizeMarket(unittest.TestCase):
    def run_model(self, model):
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "m.json"), os.path.join(d, "r.json")
            with open(src, "w", encoding="utf-8") as f:
                json.dump(model, f)
            p = subprocess.run([sys.executable, SCRIPT, src, "--json", out],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               universal_newlines=True)
            result = None
            if os.path.exists(out):
                with open(out, encoding="utf-8") as f:
                    result = json.load(f)
            return p.returncode, p.stdout + p.stderr, result

    def changed(self, edit):
        m = copy.deepcopy(MODEL)
        edit(m)
        return self.run_model(m)

    def test_tam_and_sam(self):
        code, _, r = self.run_model(MODEL)
        self.assertEqual(code, 0)
        tam = 3664292 * 0.832 * 55
        self.assertAlmostEqual(r["methods"][0]["tam"], tam, delta=1)
        self.assertAlmostEqual(r["methods"][0]["sam"], tam * 0.43, delta=1)
        self.assertLess(r["methods"][0]["tam_low"], r["methods"][0]["tam_high"])

    def test_same_model_gives_same_result(self):
        self.assertEqual(self.run_model(MODEL), self.run_model(MODEL))

    def test_missing_time_unit_is_an_error(self):
        code, out, r = self.changed(lambda m: m["facts"][0].update(unit="mother"))
        self.assertEqual((code, r), (1, None))
        self.assertIn("units give 'usd'", out)

    def test_percent_written_as_whole_number_is_an_error(self):
        code, out, _ = self.changed(lambda m: m["facts"][1].update(base=83.2))
        self.assertEqual(code, 1)
        self.assertIn("0 to 1", out)

    def test_sourced_fact_needs_a_url(self):
        code, out, _ = self.changed(lambda m: m["facts"][0].pop("url"))
        self.assertEqual(code, 1)
        self.assertIn("needs a 'url'", out)

    def test_assumption_needs_a_range(self):
        self.assertEqual(self.changed(lambda m: m["facts"][4].pop("low"))[0], 1)

    def test_filter_used_twice_is_an_error(self):
        code, out, _ = self.changed(
            lambda m: m["methods"][0]["segments"][0].update(sam=["F5", "F5"]))
        self.assertEqual(code, 1)
        self.assertIn("applied 2 times", out)

    @staticmethod
    def add_check(spend):
        def edit(m):
            m["facts"].append({"id": "F6", "label": "Spend", "base": spend, "unit": "USD/year",
                               "kind": "user"})
            m["methods"].append({"id": "td", "segments": [{"name": "All", "chain": ["F6"]}]})
        return edit

    def test_cross_check(self):
        self.assertIn("AGREES", self.changed(self.add_check(200e6))[1])
        self.assertIn("EXPLAIN", self.changed(self.add_check(420e6))[1])
        self.assertIn("CONFLICT", self.changed(self.add_check(900e6))[1])

    def test_dividing_by_a_replacement_cycle(self):
        code, _, r = self.run_model(
            {"market": "Phones", "currency": "PKR", "year": 2026, "facts": [
                {"id": "A", "base": 1000, "unit": "buyer", "kind": "user"},
                {"id": "B", "base": 50, "unit": "PKR/phone", "kind": "user"},
                {"id": "C", "base": 4, "unit": "year*buyer/phone", "kind": "user"}],
             "methods": [{"id": "p", "primary": True, "segments": [
                 {"name": "s", "chain": ["A", "B", "/C"], "sam": None}]}]})
        self.assertEqual(code, 0)
        self.assertAlmostEqual(r["methods"][0]["tam"], 12500)
        self.assertEqual(r["methods"][0]["sam"], 0)

    def test_example_and_documented_format_run(self):
        with open(os.path.join(ROOT, "examples", "dental-ai-receptionist.json"),
                  encoding="utf-8") as f:
            self.assertEqual(self.run_model(json.load(f))[0], 0)
        with open(os.path.join(SKILL, "references", "model-format.md"), encoding="utf-8") as f:
            block = re.search(r"```json\n(.*?)```", f.read(), re.S).group(1)
        self.assertEqual(self.run_model(json.loads(block))[0], 0)


if __name__ == "__main__":
    unittest.main()
