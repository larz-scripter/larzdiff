# Changelog

## 0.1.0
First release. Pure Python, zero dependencies.
- text_diff() unified diff + similarity() ratio (difflib).
- diff(old, new) -> JSON Patch (RFC 6902) ops for dicts/lists/scalars, nested,
  list grow/shrink/change, type changes, root replace.
- apply(obj, ops) with add/remove/replace; apply(old, diff(old,new)) == new. 16 tests.
