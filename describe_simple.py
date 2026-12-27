"""A few styled widgets, each one printed in words.

Run it from the tkwind folder:

    py describe_simple.py
"""

import tkinter as tk
from tkinter import ttk

import tkwind as uc

root = tk.Tk()
root.title("tkwind describe")
root.geometry("480x320+0+0")

page = tk.Frame(root)
uc.apply(page, "bg-slate-100 p-6")
page.pack(fill="both", expand=True)

title = tk.Label(page, text="Monthly report", anchor="w")
uc.apply(title, "bg-slate-100 fg-slate-900 text-xl font-bold pb-2")
title.pack(fill="x")

body = tk.Label(page, text="Styled by class strings, not by hand.")
uc.apply(body, "bg-slate-100 fg-slate-500 text-sm pb-4")
body.pack(fill="x")

name = tk.Entry(page)
uc.apply(name, "bg-white fg-slate-900 text-sm p-2 border border-slate-300 rounded-md")
name.pack(fill="x")

save = ttk.Button(page, text="Save changes")
uc.apply(save, "bg-blue-600 fg-white text-sm font-bold px-4 py-2 rounded-lg "
                  "hover-bg-blue-700 focus-bg-blue-800")
save.pack(anchor="w", pady=(16, 0))

root.update()

print(uc.describe(page))
print()
print(uc.describe(title))
print()
print(uc.describe(body))
print()
print(uc.describe(name))
print()
print(uc.describe(save))

root.destroy()
