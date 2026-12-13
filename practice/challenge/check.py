"""Run in this directory using Python 3.10+."""
import sys
import unittest
if sys.argv[1:] == ["--answer"]:
    import answer as solution
elif sys.argv[1:]:
    raise SystemExit("Usage: python check.py [--answer]")
else:
    import work as solution


class Projection(unittest.TestCase):
    def setUp(self):
        self.versions = {"A":7, "B":1}
        self.cache = {"A":2100, "B":900}
        self.index = self.cache.copy()

    def apply(self, sku, version, price):
        return solution.apply(self.versions, self.cache, self.index, sku, version, price)

    def cheap(self):
        return sorted(k for k,v in self.index.items() if v <= 2500)

    def test_update_evicts_one_key(self):
        self.assertTrue(self.apply("A", 8, 2600))
        self.assertEqual(self.cache, {"B":900})
        self.assertEqual(self.cheap(), ["B"])

    def test_out_of_order_and_duplicates(self):
        self.apply("A", 8, 2600)
        self.cache["A"] = 2600
        self.assertFalse(self.apply("A", 7, 2100))
        self.assertFalse(self.apply("A", 8, 2600))
        self.assertEqual(self.cache["A"], 2600)
        self.assertEqual(self.index["A"], 2600)

    def test_tombstone_survives_delete(self):
        self.apply("A", 9, None)
        self.assertFalse(self.apply("A", 8, 2100))
        self.assertNotIn("A", self.index)
        self.assertEqual(self.versions["A"], 9)

    def test_free_book_is_not_a_deletion(self):
        self.apply("A", 9, None)
        self.assertTrue(self.apply("A", 10, 0))
        self.assertEqual(self.cheap(), ["A","B"])
        self.assertEqual(self.index["A"], 0)

    def test_independent_versions(self):
        self.apply("A", 50, 2600)
        self.assertTrue(self.apply("B", 2, 3000))
        self.assertEqual(self.cheap(), [])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
