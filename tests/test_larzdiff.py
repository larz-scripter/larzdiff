"""larzdiff test suite — pure stdlib unittest, zero dependencies."""

import unittest

from larzdiff import apply, diff, similarity, text_diff


class TestText(unittest.TestCase):
    def test_unified_diff(self):
        out = text_diff("a\nb\nc\n", "a\nB\nc\n")
        self.assertIn("-b", out)
        self.assertIn("+B", out)

    def test_no_change(self):
        self.assertEqual(text_diff("same\n", "same\n"), "")

    def test_similarity(self):
        self.assertEqual(similarity("abc", "abc"), 1.0)
        self.assertLess(similarity("abc", "xyz"), 0.5)


class TestStructuralDiff(unittest.TestCase):
    def test_replace(self):
        ops = diff({"a": 1}, {"a": 2})
        self.assertEqual(ops, [{"op": "replace", "path": "/a", "value": 2}])

    def test_add(self):
        ops = diff({"a": 1}, {"a": 1, "b": 2})
        self.assertEqual(ops, [{"op": "add", "path": "/b", "value": 2}])

    def test_remove(self):
        ops = diff({"a": 1, "b": 2}, {"a": 1})
        self.assertEqual(ops, [{"op": "remove", "path": "/b"}])

    def test_no_diff(self):
        self.assertEqual(diff({"a": 1}, {"a": 1}), [])


class TestRoundTrip(unittest.TestCase):
    def _rt(self, old, new):
        self.assertEqual(apply(old, diff(old, new)), new)

    def test_dict_changes(self):
        self._rt({"a": 1, "b": 2}, {"a": 1, "b": 3, "c": 4})
        self._rt({"a": 1, "b": 2, "c": 3}, {"a": 1})

    def test_nested(self):
        self._rt({"a": {"b": {"c": 1}}}, {"a": {"b": {"c": 2, "d": 3}}})

    def test_lists_change(self):
        self._rt([1, 2, 3], [1, 9, 3])

    def test_lists_grow(self):
        self._rt([1, 2], [1, 2, 3, 4])

    def test_lists_shrink(self):
        self._rt([1, 2, 3, 4], [1, 2])

    def test_list_of_dicts(self):
        self._rt([{"x": 1}, {"x": 2}], [{"x": 1}, {"x": 5}, {"x": 3}])

    def test_type_change(self):
        self._rt({"a": [1, 2]}, {"a": "now a string"})

    def test_mixed_deep(self):
        old = {"users": [{"name": "Ada", "roles": ["admin"]}],
               "count": 1, "meta": {"v": 1}}
        new = {"users": [{"name": "Ada", "roles": ["admin", "user"]},
                         {"name": "Bo"}],
               "count": 2, "meta": {"v": 1, "extra": True}}
        self._rt(old, new)

    def test_replace_root(self):
        self.assertEqual(apply(5, diff(5, 10)), 10)


if __name__ == "__main__":
    unittest.main()
