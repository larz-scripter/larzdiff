# larzdiff

**Diff and patch — for text *and* structured data. Pure Python, zero deps.**

Two kinds of "what changed?" in one small library:

```python
from larzdiff import diff, apply, text_diff

# structured: diff -> JSON Patch, and it round-trips
ops = diff({"a": 1, "b": 2}, {"a": 1, "b": 3, "c": 4})
# [{'op': 'replace', 'path': '/b', 'value': 3}, {'op': 'add', 'path': '/c', 'value': 4}]
apply({"a": 1, "b": 2}, ops)          # {'a': 1, 'b': 3, 'c': 4}

# text: the +/- unified diff everyone reads
print(text_diff("line1\nline2\n", "line1\nCHANGED\n"))
```

## Why

- **Structural diff that's a real patch.** `diff(old, new)` emits **JSON Patch**
  (RFC 6902) operations, and `apply(old, diff(old, new)) == new` — a replayable,
  storable record of a change. Perfect for audit logs, change tracking, and
  syncing two copies of a document.
- **Text diff too.** `text_diff()` gives you the familiar unified diff, and
  `similarity()` a 0-1 ratio — built on the standard library's `difflib`.
- **Zero dependencies.** No `jsonpatch`, no `deepdiff`.

Pairs with [larzjson](https://github.com/larz-scripter/larzjson), whose `patch()`
applies the very ops `diff()` produces.

## Install

```bash
pip install larzdiff
```

## Usage

```python
from larzdiff import diff, apply, text_diff, similarity

ops = diff(old_obj, new_obj)          # list of JSON Patch ops
new_obj == apply(old_obj, ops)        # True

text_diff(old_text, new_text)         # unified diff string
similarity(a, b)                      # 0.0 - 1.0
```

Structural diff handles nested dicts, lists (grow/shrink/change), type changes,
and even replacing the whole document.

## Tests

```bash
python -m unittest discover -s tests -v   # 16 tests incl. diff/apply round-trips
```

## The Larz stack

One of 30+ pure-Python, zero-dependency libraries at
[github.com/larz-scripter](https://github.com/larz-scripter).

## License

MIT © larz-scripter
