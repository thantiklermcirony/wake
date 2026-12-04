"""Wake: a small local AI that expects first, lets the world answer,
and keeps only the difference.

    belief   an open-weight model file, never retrained
    world    the folders you point it at
    present  one plain text file of the surprises it has kept,
             and part of what expects next time
"""

__version__ = "0.0.2"

from .labels import Span, label, MET, KEPT, EXPECTED, ABSTAIN, GLUE  # noqa: F401
from .world import World, Passage  # noqa: F401
from .present import Present, Kept  # noqa: F401
from .loop import Wake, Result, Conversation  # noqa: F401
