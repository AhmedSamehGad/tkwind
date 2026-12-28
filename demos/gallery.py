"""Every class family in one window: the gallery `python -m tkwind` opens.

    python demos/gallery.py

Each example's own text is the class string that styled it, so a screen reader says
what produced what, and every example carries the describe marker: the window reads
itself out when it opens, Ctrl+Shift+D reads it again, and Ctrl+Shift+J and
Ctrl+Shift+K walk it one widget at a time.

It builds the same window as `python -m tkwind` and as `uc.demo()`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402


if __name__ == "__main__":
    uc.demo().mainloop()
