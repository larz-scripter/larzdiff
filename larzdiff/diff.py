"""Diff and patch — for text *and* for structured data.

Two kinds of "what changed?" in one small library:

* **Text** — a unified diff (the ``+``/``-`` format everyone reads) and a
  similarity ratio, via the standard library's excellent ``difflib``.
* **Structure** — diff two JSON-like objects (dicts/lists/scalars) into a list of
  **JSON Patch** (RFC 6902) operations, and apply them back. Crucially,
  ``apply(old, diff(old, new)) == new`` — the diff is a real, replayable patch,
  great for change tracking, audit logs, and syncing.

    from larzdiff import diff, apply, text_diff

    ops = diff({"a": 1, "b": 2}, {"a": 1, "b": 3, "c": 4})
    # [{'op': 'replace', 'path': '/b', 'value': 3},
    #  {'op': 'add', 'path': '/c', 'value': 4}]
    apply({"a": 1, "b": 2}, ops)          # {'a': 1, 'b': 3, 'c': 4}

    print(text_diff("line1\\nline2\\n", "line1\\nCHANGED\\n"))
"""

import copy
import difflib


# ------------------------------------------------------------------ text ----

def text_diff(a, b, from_name="a", to_name="b", context=3):
    """A unified diff of two strings (or lists of lines)."""
    a_lines = a.splitlines(keepends=True) if isinstance(a, str) else a
    b_lines = b.splitlines(keepends=True) if isinstance(b, str) else b
    return "".join(difflib.unified_diff(a_lines, b_lines,
                                        from_name, to_name, n=context))


def similarity(a, b):
    """Text similarity 0.0-1.0 (difflib ratio)."""
    return difflib.SequenceMatcher(None, a, b).ratio()


# -------------------------------------------------------------- structural --

def _esc(token):
    return str(token).replace("~", "~0").replace("/", "~1")


def diff(old, new, path=""):
    """Diff two JSON-like objects into a list of JSON Patch operations."""
    if old == new:
        return []
    if type(old) != type(new) or not isinstance(old, (dict, list)):
        return [{"op": "replace", "path": path or "", "value": new}]
    ops = []
    if isinstance(old, dict):
        for key in old:
            if key not in new:
                ops.append({"op": "remove", "path": "%s/%s" % (path, _esc(key))})
        for key, value in new.items():
            child = "%s/%s" % (path, _esc(key))
            if key not in old:
                ops.append({"op": "add", "path": child, "value": value})
            elif old[key] != value:
                ops.extend(diff(old[key], value, child))
    else:  # list
        common = min(len(old), len(new))
        for i in range(common):
            if old[i] != new[i]:
                ops.extend(diff(old[i], new[i], "%s/%d" % (path, i)))
        for i in range(len(old), len(new)):
            ops.append({"op": "add", "path": "%s/-" % path, "value": new[i]})
        for i in range(len(old) - 1, len(new) - 1, -1):
            ops.append({"op": "remove", "path": "%s/%d" % (path, i)})
    return ops


def _parse_ptr(pointer):
    if pointer == "":
        return []
    return [t.replace("~1", "/").replace("~0", "~") for t in pointer[1:].split("/")]


def _navigate(obj, tokens):
    for t in tokens:
        obj = obj[int(t)] if isinstance(obj, list) else obj[t]
    return obj


def apply(obj, ops):
    """Apply JSON Patch operations to a copy of ``obj`` and return the result."""
    result = copy.deepcopy(obj)
    for op in ops:
        tokens = _parse_ptr(op["path"])
        kind = op["op"]
        if not tokens:
            if kind in ("replace", "add"):
                result = copy.deepcopy(op["value"])
            continue
        parent = _navigate(result, tokens[:-1])
        last = tokens[-1]
        if kind == "add":
            if isinstance(parent, list):
                if last == "-":
                    parent.append(op["value"])
                else:
                    parent.insert(int(last), op["value"])
            else:
                parent[last] = op["value"]
        elif kind == "remove":
            if isinstance(parent, list):
                parent.pop(int(last))
            else:
                del parent[last]
        elif kind == "replace":
            if isinstance(parent, list):
                parent[int(last)] = op["value"]
            else:
                parent[last] = op["value"]
    return result
