"""Rounded corners, side by side, on two backgrounds and at three widths.

Run it from the repository root:

    python demos/rounded_corners.py

The footer says which painter this machine used: "image" when Pillow rendered the
corner masks, "canvas" when it was missing and the shape was drawn with Canvas
items instead. Set TKWIND_ROUND_BACKEND=canvas to force the fallback.
"""

import os
import sys
import tkinter as tk
from tkinter import ttk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkwind as uc  # noqa: E402

RADII = ["rounded-sm", "rounded-md", "rounded-lg", "rounded-xl",
         "rounded-2xl", "rounded-3xl", "rounded-full"]


def card(master, radius, fill, under, border="", label=None,
         fg="fg-slate-900", muted="fg-slate-400", width=132, height=92):
    """One card: a Frame with one class string, its two labels centred inside."""
    frame = tk.Frame(master, width=width, height=height)
    frame.pack_propagate(False)
    uc.apply(frame, f"{fill} {radius} p-4 {border}".strip())

    inner = tk.Frame(frame)
    uc.apply(inner, fill)
    inner.place(relx=0.5, rely=0.5, anchor="center")

    name = tk.Label(inner, text=label or radius)
    uc.apply(name, f"{fill} {muted} text-xs")
    name.pack()
    big = tk.Label(inner, text="Aa")
    uc.apply(big, f"{fill} {fg} text-2xl font-bold")
    big.pack()
    return frame


def strip(master, classes, title, fg="fg-slate-400"):
    frame = tk.Frame(master)
    uc.apply(frame, classes)
    frame.pack(fill="x", pady=(0, 1))
    heading = tk.Label(frame, text=title, anchor="w")
    uc.apply(heading, f"{classes.split()[0]} {fg} text-xs font-bold")
    heading.pack(fill="x", pady=(0, 14))
    return frame


def row(master, bg):
    """A wrapping row, so the cards reflow instead of running off a narrow window."""
    frame = tk.Frame(master)
    uc.apply(frame, f"{bg} flex flex-row flex-wrap gap-3")
    frame.pack(fill="x")
    return frame


def build():
    root = tk.Tk()
    root.title("tkwind rounded corners")
    root.geometry("1180x740+0+0")
    uc.apply(root, "bg-slate-50")

    page = tk.Frame(root)
    uc.apply(page, "bg-slate-50 p-8")
    page.pack(fill="both", expand=True)

    header = tk.Frame(page)
    uc.apply(header, "bg-slate-50")
    header.pack(fill="x", pady=(0, 20))
    title = tk.Label(header, text="Rounded corners", anchor="w")
    uc.apply(title, "bg-slate-50 fg-slate-900 text-3xl font-bold")
    title.pack(fill="x")
    subtitle = tk.Label(header, anchor="w",
                        text="One class string per widget: bg-*, border-* and rounded-* "
                             "on tk and ttk widgets alike.")
    uc.apply(subtitle, "bg-slate-50 fg-slate-500 text-sm")
    subtitle.pack(fill="x", pady=(4, 0))

    # White cards on a light background
    light = strip(page, "bg-slate-100 p-6", "on bg-slate-100")
    light_row = row(light, "bg-slate-100")
    for radius in RADII:
        card(light_row, radius, "bg-white", "bg-slate-100")

    # Dark cards, with and without a border
    dark = strip(page, "bg-slate-900 p-6", "on bg-slate-900", fg="fg-slate-500")
    dark_row = row(dark, "bg-slate-900")
    dark_fg = dict(fg="fg-slate-100", muted="fg-slate-400")
    card(dark_row, "rounded-xl", "bg-slate-800", "bg-slate-900",
         label="rounded-xl", **dark_fg)
    card(dark_row, "rounded-xl", "bg-slate-800", "bg-slate-900",
         border="border border-slate-600", label="+ border", **dark_fg)
    card(dark_row, "rounded-2xl", "bg-slate-800", "bg-slate-900",
         border="border-2 border-blue-500", label="+ border-2", **dark_fg)
    card(dark_row, "rounded-full", "bg-emerald-500", "bg-slate-900",
         label="rounded-full", fg="fg-white", muted="fg-emerald-100")

    # Buttons and pills, which are leaves rather than containers
    controls = strip(page, "bg-white p-6",
                     "buttons and labels: padding follows the radius, tk and ttk",
                     fg="fg-slate-400")
    controls_row = row(controls, "bg-white")

    classic = tk.Button(controls_row, text="tk Button")
    uc.apply(classic, "bg-blue-600 fg-white text-sm font-bold px-6 py-3 rounded-lg "
                      "hover-bg-blue-700")

    themed = ttk.Button(controls_row, text="ttk Button")
    uc.apply(themed, "bg-emerald-600 fg-white text-sm font-bold px-6 py-3 rounded-full "
                     "hover-bg-emerald-700")

    outline = ttk.Button(controls_row, text="bordered")
    uc.apply(outline, "bg-white fg-slate-700 text-sm font-bold px-6 py-3 rounded-xl "
                      "border border-slate-300 hover-bg-slate-50")

    # No padding class at all: tkwind raises the padding to the radius, so the
    # text stays out of the corner cut without being asked.
    tight = tk.Button(controls_row, text="no padding")
    uc.apply(tight, "bg-rose-600 fg-white text-sm font-bold rounded-2xl")

    for text, classes in (("New", "bg-sky-100 fg-sky-700"),
                          ("Confirmed", "bg-emerald-100 fg-emerald-700"),
                          ("Pending", "bg-amber-100 fg-amber-800")):
        pill = tk.Label(controls_row, text=text)
        uc.apply(pill, f"{classes} text-xs font-bold px-3 py-1 rounded-full")

    backend = uc.rounded_backend()
    notes = {
        "image": "Pillow, antialiased edges",
        "canvas": "no Pillow, Canvas items with hard edges",
        "canvas-no-imagetk": "Pillow without ImageTk, Canvas items with hard edges",
    }
    footer = tk.Label(page, anchor="w",
                      text=f"corner painter on this machine: {backend} "
                           f"({notes.get(backend, '')})")
    uc.apply(footer, "bg-slate-50 fg-slate-400 text-xs")
    footer.pack(fill="x", pady=(16, 0))

    root.update_idletasks()
    return root


if __name__ == "__main__":
    build().mainloop()
