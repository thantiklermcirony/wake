"""Wake: a small local AI that expects first, knows how sure it is,
looks only when it needs to, and keeps what the look taught it.

    belief   an open-weight model file, never retrained
    world    the folders you point it at
    present  the small part of its history it still holds, always in view
"""

__version__ = "0.1.0"

from .same import same  # noqa: F401
from .belief import Belief, Said  # noqa: F401
from .world import World, Passage  # noqa: F401
from .present import Present, Line  # noqa: F401
from .mind import Wake, Answer  # noqa: F401
from .pointer import Pointer  # noqa: F401
