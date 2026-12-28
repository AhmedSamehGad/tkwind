"""Which shade of each colour passes on a white page, and which on a dark one.

    python demos/contrast_chart.py

The audit asks for 4.5 to 1 (WCAG AA), or 3 to 1 for text of 24 pixels or more.
This prints, for every colour family in the theme, the first shade that reaches
4.5 to 1 on white and the first that reaches it on slate-900, with the ratio, so a
colour can be picked by ear before it is written into a class string. "from 600"
means that shade and every darker one; "from 300" on the dark background means that
shade and every lighter one.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402

WHITE = "#ffffff"
DARK = uc.THEME["colors"]["slate"][900]


def first_passing(shades, background, ascending=True):
    """The first shade that reaches AA on this background, and its ratio."""
    for shade in sorted(shades, reverse=not ascending):
        ratio = uc.contrast_ratio(shades[shade], background)
        if ratio >= uc.AA_TEXT:
            return shade, ratio
    return None, None


def phrase(shades, background, where, ascending=True):
    shade, ratio = first_passing(shades, background, ascending)
    if shade is None:
        return "no shade reaches it %s" % where
    return "%s from %s (%.1f to 1)" % (where, shade, ratio)


def main():
    print("WCAG AA asks for %g to 1, or %g to 1 for text of %d pixels or more."
          % (uc.AA_TEXT, uc.AA_LARGE_TEXT, uc.LARGE_TEXT_PX))
    print()
    for family, shades in uc.THEME["colors"].items():
        if not isinstance(shades, dict):
            continue
        print("%s: %s, and %s." % (
            family,
            phrase(shades, WHITE, "on white"),
            phrase(shades, DARK, "on slate-900", ascending=False)))


if __name__ == "__main__":
    main()
