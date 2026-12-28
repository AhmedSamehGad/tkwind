"""A scratch pad: change a class string, run it again, hear what happened.

    python demos/playground.py

A column, a heading that grows on a wide window, a card and two buttons, all of them
described by their own class strings. Nothing here is finished; it is the file to
edit when trying a class string out.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402

root = tk.Tk()
root.title("test")
root.geometry("800x600")
uc.apply(root, "bg-slate-900")

# A column that lays out its children top to bottom
column = tk.Frame(root)
uc.apply(column, "flex flex-col gap-3 p-6 bg-slate-900")
column.pack(fill="both", expand=True)

# A title that grows on a wide window
title = tk.Label(column, text="tkwind playground")
uc.apply(title, "bg-slate-900 fg-slate-100 text-2xl font-bold xl:text-4xl")

# A card, also a column, stretched across the page
card = tk.Frame(column)
uc.apply(card, "flex flex-col gap-3 bg-slate-800 p-4 border border-slate-700 w-full")

# A row of buttons, centred across the card
row = tk.Frame(card)
uc.apply(row, "flex flex-row gap-2 bg-slate-800 justify-center w-full")

one = tk.Button(row, text="One")
uc.apply(one, "bg-blue-600 fg-white text-sm font-bold px-4 py-2")

two = tk.Button(row, text="Two")
uc.apply(two, "bg-slate-700 fg-slate-200 text-sm font-bold px-4 py-2 border border-slate-600")

three = tk.Button(row, text="Three")
uc.apply(three, "bg-amber-400 fg-slate-900 text-sm font-bold px-4 py-2 underline")

# A wrapping row that becomes a plain column on a wide window
tags = tk.Frame(card)
uc.apply(tags, "flex flex-row flex-wrap gap-2 bg-slate-800 w-full lg:flex-col")

for name in ("component", "variant", "disabled", "hover", "active",
             "selected", "loading", "error", "success", "warning"):
    tag = tk.Label(tags, text=name)
    uc.apply(tag, "bg-slate-700 fg-slate-200 text-xs px-3 py-1")

if __name__ == "__main__":
    root.mainloop()
