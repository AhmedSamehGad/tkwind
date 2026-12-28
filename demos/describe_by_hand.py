"""Print what a few styled widgets look like, one line at a time.

    python demos/describe_by_hand.py

The same descriptions the marker gives, asked for by hand and with no marker
anywhere: it builds a small window, calls describe() on every widget, prints the
descriptions and closes. Nothing has to be clicked and nothing has to be read on the
screen: the output is plain lines, one fact per line, so a screen reader can read
straight down it.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402


def build_window():
    """Build the window and return (root, [(heading, widget), ...])."""
    root = tk.Tk()
    root.title("tkwind describe test")
    root.geometry("560x480+0+0")

    page = tk.Frame(root)
    uc.apply(page, "bg-slate-100 p-6")
    page.pack(fill="both", expand=True)

    card = tk.Frame(page)
    uc.apply(card, "bg-white p-6 rounded-xl border border-slate-200")
    card.pack(fill="x")

    heading = tk.Label(card, text="Monthly report", anchor="w")
    uc.apply(heading, "bg-white fg-slate-900 text-2xl font-bold pb-2")
    heading.pack(fill="x")

    body = tk.Label(card, text="Every widget on this card describes itself.", anchor="w")
    uc.apply(body, "bg-white fg-slate-500 text-sm pb-4")
    body.pack(fill="x")

    row = tk.Frame(card)
    uc.apply(row, "bg-white flex flex-row gap-2")
    row.pack(fill="x")

    save = ttk.Button(row, text="Save changes")
    uc.apply(save, "bg-blue-600 fg-white text-sm font-bold px-4 py-2 rounded-lg "
                   "hover-bg-blue-700 focus-bg-blue-800")
    save.pack(side="left")

    cancel = ttk.Button(row, text="Cancel")
    uc.apply(cancel, "bg-white fg-slate-700 text-sm px-4 py-2 border border-slate-300 "
                     "rounded-lg hover-bg-slate-50")
    cancel.pack(side="left")

    send = tk.Button(row, text="Send", anchor="center")
    uc.apply(send, "bg-emerald-600 fg-white text-sm font-bold px-4 py-2 rounded-lg "
                   "hover-bg-emerald-700 focus-ring-2 focus-ring-emerald-300")
    send.pack(side="left")

    pill = tk.Label(card, text="Ready")
    uc.apply(pill, "bg-emerald-100 fg-emerald-800 text-xs font-bold px-3 py-1 rounded-full")
    pill.pack(anchor="w", pady=(16, 0))

    root.update_idletasks()
    root.update()
    return root, [
        ("The page behind everything", page),
        ("The card", card),
        ("The heading", heading),
        ("The body text", body),
        ("The row of buttons", row),
        ("The save button", save),
        ("The cancel button", cancel),
        ("The send button", send),
        ("The status pill", pill),
    ]


def main():
    try:
        root, widgets = build_window()
    except tk.TclError as error:
        print("This needs a screen to build its window on: %s" % error)
        return
    try:
        print("tkwind describe: what the widgets in this window look like.")
        print("")
        for heading, widget in widgets:
            print(heading)
            for line in uc.describe(widget, lines=True):
                print("    " + line)
            print("")
        print("That is every widget in the window.")
    finally:
        root.destroy()


if __name__ == "__main__":
    main()
