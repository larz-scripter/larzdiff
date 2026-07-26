"""larzdiff — diff and patch for text and structured data. Zero dependencies.

Unified text diffs, and structural diffs that produce applicable JSON Patch
(RFC 6902), so apply(old, diff(old, new)) == new.

    from larzdiff import diff, apply, text_diff

Part of the Larz stack — https://github.com/larz-scripter/larzdiff
"""

from .diff import apply, diff, similarity, text_diff

__version__ = "0.1.0"
__all__ = ["diff", "apply", "text_diff", "similarity", "__version__"]
