"""A window with four deliberate accessibility problems, and what audit says about it.

    python demos/audit_demo.py
    python demos/audit_demo.py --fixed

The card has text too faint to read on its background, a line of text far too small,
a button too small to hit, and a rounded button that shows nothing when it takes the
keyboard. `uc.audit()` prints one finding for each, three lines each: what is wrong,
why it matters, and the class string to paste instead.

With --fixed the classes it suggested are applied to the window and the audit runs
again, so the fixes can be heard to work: the same window, no problems found.
"""

import os
import sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402


def build():
    """The card, carrying one of each problem the audit reports."""
    window = tk.Tk()
    window.title("tkwind audit")
    window.geometry("460x300+0+0")

    card = tk.Frame(window)
    uc.apply(card, "bg-white p-6")
    card.pack(fill="both", expand=True)

    heading = tk.Label(card, text="Sign in to your account", anchor="w")
    uc.apply(heading, "bg-white fg-slate-900 text-lg font-bold pb-2")
    heading.pack(fill="x")

    # too faint on white: 2.6 to 1, where WCAG AA asks for 4.5
    hint = tk.Label(card, text="Use the email you signed up with", anchor="w")
    uc.apply(hint, "bg-white fg-slate-400 text-sm pb-2")
    hint.pack(fill="x")

    # too small to read comfortably: 10 pixels, under the 12 pixel floor
    terms = tk.Label(card, text="By continuing you accept the terms", anchor="w")
    uc.apply(terms, "bg-white fg-slate-600 text-[10] pb-3")
    terms.pack(fill="x")

    # too small to hit: 12 by 21 pixels, against a 24 by 24 minimum
    close = tk.Button(card, text="x")
    uc.apply(close, "bg-slate-100 fg-slate-900 px-0 py-0")
    close.pack(anchor="w")

    # nothing visible on focus: the rounded corners took Tk's own ring away
    save = tk.Button(card, text="Continue")
    uc.apply(save, "bg-blue-600 fg-white px-4 py-2 rounded-lg")
    save.pack(anchor="w", pady=(8, 0))

    window.update()
    return window


def main():
    window = build()
    findings = uc.audit(window)
    if "--fixed" in sys.argv and findings:
        for finding in findings:
            uc.apply(window.nametowidget(finding["widget"]), finding["classes"])
        window.update()
        print()
        print("The same window with every class it suggested applied:")
        print()
        uc.audit(window)
    window.mainloop()


if __name__ == "__main__":
    main()
