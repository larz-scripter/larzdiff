"""larzdiff test suite - pure stdlib unittest, zero dependencies."""
import unittest
from larzdiff import diff, diff_dict, diff_list, diff_text, are_equal


class TestDiff(unittest.TestCase):
    def test_dict(self):
        out = diff({"a": 1, "b": 2, "x": 9}, {"a": 1, "b": 3, "y": 8})
        self.assertIn("'b': 2 -> 3", out)
        self.assertIn("removed", out)   # x removed
        self.assertIn("added", out)     # y added

    def test_dict_equal(self):
        self.assertEqual(diff_dict({"a": 1}, {"a": 1}), "no difference")

    def test_list(self):
        out = diff([1, 2, 3], [1, 9, 3])
        self.assertIn("[1] 2 -> 9", out)

    def test_list_length_change(self):
        out = diff_list([1, 2], [1, 2, 3])
        self.assertIn("[2] 3", out)
        self.assertIn("added", out)

    def test_text(self):
        out = diff("line one\nline two", "line one\nline 2")
        self.assertIn("-line two", out)
        self.assertIn("+line 2", out)

    def test_scalars(self):
        self.assertEqual(diff(5, 5), "no difference")
        self.assertIn("+ 6", diff(5, 6))

    def test_dispatch_and_equal(self):
        self.assertTrue(are_equal([1], [1]))
        self.assertEqual(diff("same", "same"), "no difference")


if __name__ == "__main__":
    unittest.main()
