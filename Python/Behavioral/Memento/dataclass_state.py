"""
Deferred idea: Pythonic Memento state using dataclasses.

TODO:
    Not implemented in this iteration; to be revisited with DDD
    (EditorState as a Value Object) in a later iteration.
"""

from dataclasses import dataclass


@dataclass
class EditorState:
    """Mutable state held by the Editor (Originator)."""


@dataclass(frozen=True)
class FrozenEditorState:
    """Immutable snapshot of EditorState, held by the Memento."""
