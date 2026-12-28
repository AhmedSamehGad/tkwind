"""A small window that reads itself out when it opens.

    python demos/describe_demo.py

Every widget carries the describe marker, so nothing in this file prints anything:
the window speaks through NVDA on Windows, and prints the same lines anywhere else.
Ctrl+Shift+D reads the whole window again, Ctrl+Shift+J and Ctrl+Shift+K walk it one
widget at a time, and uc.stop_describe() takes the marker off every widget at once.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402

root = tk.Tk()
root.title("tkwind describe")
root.geometry("480x320+0+0")

page = tk.Frame(root)
uc.apply(page, "bg-slate-100 p-6 describe")
page.pack(fill="both", expand=True)

title = tk.Label(page, text="Monthly report", anchor="w")
uc.apply(title, "bg-slate-100 fg-slate-900 text-xl font-bold pb-2 describe")
title.pack(fill="x")

body = tk.Label(page, text="Styled by class strings, not by hand.")
uc.apply(body, "bg-slate-100 fg-slate-500 text-sm pb-4 describe")
body.pack(fill="x")

name = tk.Entry(page)
uc.apply(name, "bg-white fg-slate-900 text-sm p-2 border border-slate-300 rounded-md describe")
name.pack(fill="x")

save = ttk.Button(page, text="Save changes")
uc.apply(save, "bg-blue-600 fg-white text-sm font-bold px-4 py-2 rounded-lg "
               "hover-bg-blue-700 focus-bg-blue-800 describe")
save.pack(anchor="w", pady=(16, 0))

if __name__ == "__main__":
    root.mainloop()
