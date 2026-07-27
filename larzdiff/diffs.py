# -*- coding: utf-8 -*-
"""Human-readable diffs of two values - see exactly what changed.

When a test fails or two things should match but don't, you need to see the
difference at a glance, not squint at two big blobs. larzdiff compares two values
- strings, lists, dicts, or scalars - and describes exactly what changed: which
keys, which lines, which items. Perfect for test failure messages and debugging.
Pure Python (stdlib only), zero third-party dependencies.

    from larzdiff import diff

    print(diff({"a": 1, "b": 2}, {"a": 1, "b": 3}))   # ~ 'b': 2 -> 3
    print(diff([1, 2, 3], [1, 9, 3]))                 # ~ [1] 2 -> 9
    print(diff("line one\\nline two", "line one\\nline 2"))
"""

import difflib

__all__ = ["diff", "diff_text", "diff_dict", "diff_list", "are_equal"]

_MISSING = object()


def are_equal(a, b):
    """True if the two values are equal."""
    return a == b


def diff_dict(a, b):
    """Describe the differences between two dicts (added/removed/changed keys)."""
    lines = []
    for key in sorted(set(a) | set(b), key=repr):
        if key not in b:
            lines.append("- %r: %r  (removed)" % (key, a[key]))
        elif key not in a:
            lines.append("+ %r: %r  (added)" % (key, b[key]))
        elif a[key] != b[key]:
            lines.append("~ %r: %r -> %r" % (key, a[key], b[key]))
    return "\n".join(lines) if lines else "no difference"


def diff_list(a, b):
    """Describe the differences between two lists, index by index."""
    lines = []
    for i in range(max(len(a), len(b))):
        av = a[i] if i < len(a) else _MISSING
        bv = b[i] if i < len(b) else _MISSING
        if av is _MISSING:
            lines.append("+ [%d] %r  (added)" % (i, bv))
        elif bv is _MISSING:
            lines.append("- [%d] %r  (removed)" % (i, av))
        elif av != bv:
            lines.append("~ [%d] %r -> %r" % (i, av, bv))
    return "\n".join(lines) if lines else "no difference"


def diff_text(a, b):
    """A line-by-line diff of two strings (- removed, + added)."""
    a_lines = a.splitlines()
    b_lines = b.splitlines()
    out = []
    for line in difflib.unified_diff(a_lines, b_lines, lineterm="", n=0):
        if line.startswith(("---", "+++", "@@")):
            continue
        if line and line[0] in "+-":
            out.append(line)
    return "\n".join(out) if out else "no difference"


def diff(a, b):
    """Describe the difference between two values, choosing the right style.

    Dicts diff by key, lists by index, strings by line, and other values show a
    simple ``- old / + new``. Returns ``"no difference"`` if they're equal.
    """
    if isinstance(a, dict) and isinstance(b, dict):
        return diff_dict(a, b)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return diff_list(list(a), list(b))
    if isinstance(a, str) and isinstance(b, str):
        return diff_text(a, b)
    if a == b:
        return "no difference"
    return "- %r\n+ %r" % (a, b)
