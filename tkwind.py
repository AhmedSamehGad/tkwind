"""
Tailwind-style utility classes for Tkinter.

    import tkwind as uc
    uc.apply(button, "bg-blue-600 fg-white px-4 py-2 text-sm font-bold hover-bg-blue-700")

rounded-* paints real rounded corners: four corner masks over the widget, drawn as
antialiased images when Pillow is installed and as Canvas items when it is not.
See README.md for the full explanation.

describe(widget) says what a widget looks like in words, so a screen reader can
read a window back to the person who built it. audit(window) says what is wrong
with a window and what class string puts it right.
"""

from __future__ import annotations

import colorsys
import ctypes
import hashlib
import json
import math
import os
import sys
import time
import warnings
import weakref
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

# Keep in step with pyproject.toml when the version changes
__version__ = "0.2.1"

# Theme: Tailwind v3.4 defaults, all values in pixels (1rem = 16px)
THEME = {
    "font_family": "DejaVu Sans",
    "colors": {
        "slate": {
            50: "#f8fafc", 100: "#f1f5f9", 200: "#e2e8f0", 300: "#cbd5e1",
            400: "#94a3b8", 500: "#64748b", 600: "#475569", 700: "#334155",
            800: "#1e293b", 900: "#0f172a", 950: "#020617",
        },
        "gray": {
            50: "#f9fafb", 100: "#f3f4f6", 200: "#e5e7eb", 300: "#d1d5db",
            400: "#9ca3af", 500: "#6b7280", 600: "#4b5563", 700: "#374151",
            800: "#1f2937", 900: "#111827", 950: "#030712",
        },
        "zinc": {
            50: "#fafafa", 100: "#f4f4f5", 200: "#e4e4e7", 300: "#d4d4d8",
            400: "#a1a1aa", 500: "#71717a", 600: "#52525b", 700: "#3f3f46",
            800: "#27272a", 900: "#18181b", 950: "#09090b",
        },
        "neutral": {
            50: "#fafafa", 100: "#f5f5f5", 200: "#e5e5e5", 300: "#d4d4d4",
            400: "#a3a3a3", 500: "#737373", 600: "#525252", 700: "#404040",
            800: "#262626", 900: "#171717", 950: "#0a0a0a",
        },
        "stone": {
            50: "#fafaf9", 100: "#f5f5f4", 200: "#e7e5e4", 300: "#d6d3d1",
            400: "#a8a29e", 500: "#78716c", 600: "#57534e", 700: "#44403c",
            800: "#292524", 900: "#1c1917", 950: "#0c0a09",
        },
        "red": {
            50: "#fef2f2", 100: "#fee2e2", 200: "#fecaca", 300: "#fca5a5",
            400: "#f87171", 500: "#ef4444", 600: "#dc2626", 700: "#b91c1c",
            800: "#991b1b", 900: "#7f1d1d", 950: "#450a0a",
        },
        "orange": {
            50: "#fff7ed", 100: "#ffedd5", 200: "#fed7aa", 300: "#fdba74",
            400: "#fb923c", 500: "#f97316", 600: "#ea580c", 700: "#c2410c",
            800: "#9a3412", 900: "#7c2d12", 950: "#431407",
        },
        "amber": {
            50: "#fffbeb", 100: "#fef3c7", 200: "#fde68a", 300: "#fcd34d",
            400: "#fbbf24", 500: "#f59e0b", 600: "#d97706", 700: "#b45309",
            800: "#92400e", 900: "#78350f", 950: "#451a03",
        },
        "yellow": {
            50: "#fefce8", 100: "#fef9c3", 200: "#fef08a", 300: "#fde047",
            400: "#facc15", 500: "#eab308", 600: "#ca8a04", 700: "#a16207",
            800: "#854d0e", 900: "#713f12", 950: "#422006",
        },
        "lime": {
            50: "#f7fee7", 100: "#ecfccb", 200: "#d9f99d", 300: "#bef264",
            400: "#a3e635", 500: "#84cc16", 600: "#65a30d", 700: "#4d7c0f",
            800: "#3f6212", 900: "#365314", 950: "#1a2e05",
        },
        "green": {
            50: "#f0fdf4", 100: "#dcfce7", 200: "#bbf7d0", 300: "#86efac",
            400: "#4ade80", 500: "#22c55e", 600: "#16a34a", 700: "#15803d",
            800: "#166534", 900: "#14532d", 950: "#052e16",
        },
        "emerald": {
            50: "#ecfdf5", 100: "#d1fae5", 200: "#a7f3d0", 300: "#6ee7b7",
            400: "#34d399", 500: "#10b981", 600: "#059669", 700: "#047857",
            800: "#065f46", 900: "#064e3b", 950: "#022c22",
        },
        "teal": {
            50: "#f0fdfa", 100: "#ccfbf1", 200: "#99f6e4", 300: "#5eead4",
            400: "#2dd4bf", 500: "#14b8a6", 600: "#0d9488", 700: "#0f766e",
            800: "#115e59", 900: "#134e4a", 950: "#042f2e",
        },
        "cyan": {
            50: "#ecfeff", 100: "#cffafe", 200: "#a5f3fc", 300: "#67e8f9",
            400: "#22d3ee", 500: "#06b6d4", 600: "#0891b2", 700: "#0e7490",
            800: "#155e75", 900: "#164e63", 950: "#083344",
        },
        "sky": {
            50: "#f0f9ff", 100: "#e0f2fe", 200: "#bae6fd", 300: "#7dd3fc",
            400: "#38bdf8", 500: "#0ea5e9", 600: "#0284c7", 700: "#0369a1",
            800: "#075985", 900: "#0c4a6e", 950: "#082f49",
        },
        "blue": {
            50: "#eff6ff", 100: "#dbeafe", 200: "#bfdbfe", 300: "#93c5fd",
            400: "#60a5fa", 500: "#3b82f6", 600: "#2563eb", 700: "#1d4ed8",
            800: "#1e40af", 900: "#1e3a8a", 950: "#172554",
        },
        "indigo": {
            50: "#eef2ff", 100: "#e0e7ff", 200: "#c7d2fe", 300: "#a5b4fc",
            400: "#818cf8", 500: "#6366f1", 600: "#4f46e5", 700: "#4338ca",
            800: "#3730a3", 900: "#312e81", 950: "#1e1b4b",
        },
        "violet": {
            50: "#f5f3ff", 100: "#ede9fe", 200: "#ddd6fe", 300: "#c4b5fd",
            400: "#a78bfa", 500: "#8b5cf6", 600: "#7c3aed", 700: "#6d28d9",
            800: "#5b21b6", 900: "#4c1d95", 950: "#2e1065",
        },
        "purple": {
            50: "#faf5ff", 100: "#f3e8ff", 200: "#e9d5ff", 300: "#d8b4fe",
            400: "#c084fc", 500: "#a855f7", 600: "#9333ea", 700: "#7e22ce",
            800: "#6b21a8", 900: "#581c87", 950: "#3b0764",
        },
        "fuchsia": {
            50: "#fdf4ff", 100: "#fae8ff", 200: "#f5d0fe", 300: "#f0abfc",
            400: "#e879f9", 500: "#d946ef", 600: "#c026d3", 700: "#a21caf",
            800: "#86198f", 900: "#701a75", 950: "#4a044e",
        },
        "pink": {
            50: "#fdf2f8", 100: "#fce7f3", 200: "#fbcfe8", 300: "#f9a8d4",
            400: "#f472b6", 500: "#ec4899", 600: "#db2777", 700: "#be185d",
            800: "#9d174d", 900: "#831843", 950: "#500724",
        },
        "rose": {
            50: "#fff1f2", 100: "#ffe4e6", 200: "#fecdd3", 300: "#fda4af",
            400: "#fb7185", 500: "#f43f5e", 600: "#e11d48", 700: "#be123c",
            800: "#9f1239", 900: "#881337", 950: "#4c0519",
        },
        "white": "#ffffff",
        "black": "#000000",
        "transparent": "transparent",
    },
    "spacing": {
        "px": 1, "0": 0, "0.5": 2, "1": 4, "1.5": 6, "2": 8,
        "2.5": 10, "3": 12, "3.5": 14, "4": 16, "5": 20, "6": 24,
        "7": 28, "8": 32, "9": 36, "10": 40, "11": 44, "12": 48,
        "14": 56, "16": 64, "20": 80, "24": 96, "28": 112, "32": 128,
        "36": 144, "40": 160, "44": 176, "48": 192, "52": 208, "56": 224,
        "60": 240, "64": 256, "72": 288, "80": 320, "96": 384,
    },
    "font_sizes": {
        "xs": 12, "sm": 14, "base": 16, "lg": 18, "xl": 20, "2xl": 24,
        "3xl": 30, "4xl": 36, "5xl": 48, "6xl": 60, "7xl": 72, "8xl": 96,
        "9xl": 128,
    },
    "font_weights": {
        "thin": 100, "extralight": 200, "light": 300, "normal": 400, "medium": 500,
        "semibold": 600, "bold": 700, "extrabold": 800, "black": 900,
    },
    "border_widths": {"0": 0, "": 1, "2": 2, "4": 4, "8": 8},
    "border_default": "#e5e7eb",
    "ring_default": "#3b82f6",
    "radius": {
        "none": 0, "sm": 2, "": 4, "md": 6, "lg": 8, "xl": 12,
        "2xl": 16, "3xl": 24, "full": 9999,
    },
}


# Breakpoints: the only widths the library reacts to. No sm, no xs, no phone.
BREAKPOINTS = (("md", 768), ("lg", 1024), ("xl", 1280), ("2xl", 1536))

# A resize is re-evaluated once this many milliseconds after the last Configure
RESIZE_DEBOUNCE_MS = 120

# Rounded corners: Tk cannot antialias a Canvas polygon and cannot clip a widget's
# own rectangle, so a rounded widget gets four corner masks. Each mask is a small
# Canvas over one corner, inside the widget's parent, painting the area outside the
# corner arc in the colour of whatever sits behind the widget. The widget keeps its
# own background, its text and its children; only its four corners are repainted.
#
# Pillow draws each mask as an antialiased image and comes with tkwind. If it is
# missing or fails to import, the same shape is drawn with Canvas items instead:
# right geometry, hard pixel edges. That is a safety net, not a second look.
#
# ImageTk is imported on its own because some distro packages ship Pillow without
# it: on Ubuntu, python3-pil has no ImageTk, python3-pil.imagetk has it. Treating
# that as "no Pillow" would give a user jagged corners on a machine where Pillow
# is installed and they have no way to see why, so it is reported as its own case.
try:
    from PIL import Image as _Image
    from PIL import ImageDraw as _ImageDraw
except Exception:  # noqa: BLE001 - a broken Pillow install is the same as no Pillow
    _Image = _ImageDraw = None

try:
    from PIL import ImageTk as _ImageTk
except Exception:  # noqa: BLE001 - includes "Pillow is there, ImageTk is not"
    _ImageTk = None

# Pillow moved the resampling constants; both spellings are in the wild.
# A box filter averages the supersampled corner without the halo a sharper
# filter rings around the arc.
_RESAMPLE = getattr(_Image, "Resampling", _Image)
_DOWNSCALE = getattr(_RESAMPLE, "BOX", None) or getattr(_RESAMPLE, "LANCZOS", None)

# rounded-full is stored as a huge radius and resolved against the widget's size
_FULL_RADIUS = THEME["radius"]["full"]

# The straight runs of a border, one per side
_EDGES = ("top", "bottom", "left", "right")

# One mask per corner, placed against the widget it belongs to
_CORNERS = {
    "nw": ("nw", 0.0, 0.0),
    "ne": ("ne", 1.0, 0.0),
    "sw": ("sw", 0.0, 1.0),
    "se": ("se", 1.0, 1.0),
}

# Rendered corner images, keyed by everything they depend on
_ROUND_CACHE = {}
_ROUND_CACHE_LIMIT = 256


def _round_backend():
    forced = os.environ.get("TKWIND_ROUND_BACKEND", "").strip().lower()
    if forced == "canvas":
        return "canvas"
    if _Image is None:
        return "canvas"
    if _ImageTk is None:
        return "canvas-no-imagetk"
    return "image"


# Which painter this machine is using, decided once at import
ROUND_BACKEND = _round_backend()

# A corner cut is a quarter circle, so text that starts closer to an edge than
# the radius can land inside it. tkwind raises a text widget's padding to the
# radius so the class string alone is enough; TKWIND_ROUND_PADDING=0 turns that
# off and keeps the padding you set, corners reaching the text and all.
ROUND_PADDING = os.environ.get("TKWIND_ROUND_PADDING", "1").strip().lower() not in (
    "0", "off", "false", "no")

# Set the first time a rounded widget is drawn without ImageTk, so the note is
# printed once and not once per widget.
_IMAGETK_WARNED = False


def _warn_missing_imagetk():
    global _IMAGETK_WARNED
    if _IMAGETK_WARNED:
        return
    _IMAGETK_WARNED = True
    warnings.warn(
        "tkwind: Pillow is installed but PIL.ImageTk is not, so rounded corners "
        "are drawn without antialiasing. Some distro packages split ImageTk into "
        "its own package (Ubuntu: python3-pil.imagetk); a pip install of Pillow "
        "includes it.",
        RuntimeWarning,
        # Point at the caller's apply(): _apply_round, _apply_style, apply
        stacklevel=5,
    )


def rounded_backend():
    """Return the painter rounded corners are using on this machine.

    Three values, because two of them look the same and have different causes:

    "image"             Pillow drew the corners, antialiased. What a normal
                        ``pip install tkwind`` gets.
    "canvas"            Pillow is not installed (or TKWIND_ROUND_BACKEND=canvas
                        forced it), so the shape is drawn with Canvas items:
                        right geometry, hard pixel edges.
    "canvas-no-imagetk" Pillow is installed but PIL.ImageTk is not, which some
                        distro packages split out. Also Canvas items, and tkwind
                        warns once when it first draws a rounded corner.

    Nothing else about your code changes; the shape is the same either way.
    """
    return ROUND_BACKEND


class UnknownUtility(ValueError):
    pass


# Parser: class string in, one merged style dict out
_STATES = ("hover", "focus", "disabled")

# Longest prefix first, so px- is not swallowed by p-
_PADDING = (("px-", "x"), ("py-", "y"), ("pt-", "y"), ("pb-", "y"),
            ("pl-", "x"), ("pr-", "x"), ("p-", "both"))

# A margin is padx/pady on the geometry manager's call, so each side keeps its own
# key and a later class can override one side without clearing the others.
_MARGIN = (("mx-", ("ml", "mr")), ("my-", ("mt", "mb")), ("mt-", ("mt",)),
           ("mr-", ("mr",)), ("mb-", ("mb",)), ("ml-", ("ml",)),
           ("m-", ("mt", "mr", "mb", "ml")))

_SPACE = (("space-x-", "space_x"), ("space-y-", "space_y"))

_EXACT = {"border": {"border_width": 1}}

# Tailwind cursor names, mapped to Tk cursor names
_CURSORS = {
    "pointer": "hand2", "hand": "hand2", "default": "arrow", "arrow": "arrow",
    "text": "xterm", "wait": "watch", "progress": "watch", "move": "fleur",
    "crosshair": "crosshair", "help": "question_arrow", "not-allowed": "X_cursor",
    "none": "none",
}

# Only these widget classes take width and height in pixels
_PIXEL_SIZE_CLASSES = {"Frame", "Toplevel", "Canvas"}


def parse(classes, strict=True):
    """Return the merged style dict for a class string. Later classes win."""
    base, states, responsive, unknown = {}, {}, {}, []
    for token in (classes or "").split():
        state, breakpoint, name = None, None, token
        for bp, _min_width in BREAKPOINTS:
            if name.startswith(bp + ":"):
                breakpoint, name = bp, name[len(bp) + 1:]
                break
        for prefix in _STATES:
            for sep in ("-", ":"):
                if name.startswith(prefix + sep):
                    state, name = prefix, name[len(prefix) + 1:]
                    break
            if state:
                break
        rule = _utility(name)
        if rule is None:
            unknown.append(token)
            continue
        rule = _normalize(dict(rule))
        if breakpoint:
            target = responsive.setdefault(breakpoint, {})
            if state is not None:
                # md:hover-bg-blue-700 is a hover colour that only exists above the
                # breakpoint, not a background colour that arrives with it
                target = target.setdefault("states", {}).setdefault(state, {})
            target.update(rule)
            continue
        target = base if state is None else states.setdefault(state, {})
        target.update(rule)

    if unknown and strict:
        raise UnknownUtility("unknown utility class(es): " + ", ".join(unknown))

    style = dict(base)
    if states:
        style["states"] = states
    if responsive:
        style["responsive"] = responsive
    if unknown:
        style["unknown"] = unknown
    return _normalize(style)


# One class token to style-dict keys
def _utility(name):
    if "[" in name and name.endswith("]"):
        prefix, _, value = name.partition("[")
        return _arbitrary(prefix.rstrip("-"), value[:-1].strip())

    rule = _margin_rule(name)
    if rule is not None:
        return rule

    rule = _space_rule(name)
    if rule is not None:
        return rule

    if name.startswith("font-"):
        return _font_rule(name[5:])

    if name in _EXACT:
        return dict(_EXACT[name])

    for prefix, key in (("bg-", "bg"), ("fg-", "fg")):
        if name.startswith(prefix):
            color = _color(name[len(prefix):])
            return {key: color} if color else None

    if name in ("text-left", "text-center", "text-right"):
        return {"align_x": {"left": "w", "center": "center", "right": "e"}[name[5:]]}

    if name.startswith("text-"):
        size = THEME["font_sizes"].get(name[5:])
        return {"font_size": size} if size else None

    for prefix, axis in _PADDING:
        if name.startswith(prefix):
            value = _spacing(name[len(prefix):])
            if value is None:
                return None
            rule = {}
            if axis in ("both", "x"):
                rule["padx"] = value
            if axis in ("both", "y"):
                rule["pady"] = value
            return rule

    if name.startswith("border-"):
        rest = name[7:]
        if rest in THEME["border_widths"]:
            return {"border_width": THEME["border_widths"][rest]}
        color = _color(rest)
        return {"border_color": color} if color else None

    if name == "rounded" or name.startswith("rounded-"):
        rest = "" if name == "rounded" else name[8:]
        if rest in THEME["radius"]:
            return {"rounded": THEME["radius"][rest]}
        return None

    if name == "w-full":
        return {"w_full": True}

    if name == "h-full":
        return {"h_full": True}

    for prefix, key in (("w-", "width"), ("h-", "height")):
        if name.startswith(prefix):
            rest = name[len(prefix):]
            value = _spacing(rest)
            return {key: value} if value is not None else None

    if name == "flex":
        return {"flex": True}

    if name in ("flex-row", "flex-col"):
        return {"flex": True, "flex_dir": "row" if name == "flex-row" else "col"}

    if name == "flex-wrap":
        return {"flex": True, "wrap": True}

    if name == "grid":
        return {"grid": True}

    if name.startswith("grid-cols-"):
        count = _grid_count(name[10:])
        return {"grid": True, "grid_cols": count} if count else None

    if name.startswith("col-span-"):
        count = _grid_count(name[9:])
        return {"col_span": count} if count else None

    if name.startswith("row-span-"):
        count = _grid_count(name[9:])
        return {"row_span": count} if count else None

    if name.startswith("gap-"):
        rest = name[4:]
        for prefix, key in (("x-", "gap_x"), ("y-", "gap_y")):
            if rest.startswith(prefix):
                value = _spacing(rest[len(prefix):])
                return {key: value} if value is not None else None
        value = _spacing(rest)
        return {"gap": value} if value is not None else None

    if name in ("items-start", "items-center", "items-end", "items-stretch"):
        return {"items": name[6:]}

    if name in ("justify-start", "justify-center", "justify-end", "justify-between"):
        return {"justify": name[8:]}

    if name == "underline":
        return {"underline": True}

    if name == "line-through":
        return {"overstrike": True}

    if name == "shadow" or name.startswith("shadow-"):
        widths = {"": 2, "sm": 1, "md": 2, "lg": 3, "xl": 4, "2xl": 5}
        width = widths.get(name[7:] if name != "shadow" else "")
        return {"relief": "raised", "border_width": width} if width else None

    if name == "ring" or name.startswith("ring-"):
        rest = "" if name == "ring" else name[5:]
        widths = {"": 3, "0": 0, "1": 1, "2": 2, "4": 4, "8": 8}
        if rest in widths:
            return {"ring_width": widths[rest]}
        color = _color(rest)
        return {"ring_color": color} if color else None

    if name.startswith("leading-"):
        value = _spacing(name[8:])
        return {"leading": value} if value is not None else None

    if name.startswith("cursor-"):
        cursor = _CURSORS.get(name[7:])
        return {"cursor": cursor} if cursor else None

    if name == "truncate":
        return {"truncate": True}

    if name == "describe":
        # Not a utility: a marker. The widget prints its own description when the
        # window opens. See the describe marker section below.
        return {"describe": True}

    if name.startswith("order-"):
        rest = name[6:]
        if rest == "first":
            return {"order": -9999}
        if rest == "last":
            return {"order": 9999}
        if rest == "none":
            return {"order": 0}
        return {"order": int(rest)} if rest.isdigit() else None

    return None


# Margin sides: m-4 sets all four, mt-2 sets one, auto means "centre on this axis"
def _margin_rule(name):
    for prefix, keys in _MARGIN:
        if not name.startswith(prefix):
            continue
        rest = name[len(prefix):]
        if rest == "auto":
            return {key: "auto" for key in keys}
        value = _spacing(rest)
        return {key: value for key in keys} if value is not None else None
    return None


def _space_rule(name):
    for prefix, key in _SPACE:
        if name.startswith(prefix):
            value = _spacing(name[len(prefix):])
            return {key: value} if value is not None else None
    return None


# Font weights, collapsed onto the two weights Tk can draw
def _font_rule(rest):
    if rest == "italic":
        return {"font_slant": "italic"}
    if rest == "not-italic":
        return {"font_slant": "roman"}
    weight = THEME["font_weights"].get(rest)
    if weight is None:
        return None
    return {"font_weight": "bold" if weight >= 600 else "normal"}


# Arbitrary values: bg-[#1da1f2], p-[13], text-[15], w-[200], border-[3]
def _arbitrary(prefix, value):
    if prefix in ("bg", "fg"):
        color = _literal_color(value)
        return {prefix: color} if color else None
    if prefix == "border":
        number = _number(value)
        if number is not None:
            return {"border_width": number}
        color = _literal_color(value)
        return {"border_color": color} if color else None
    if prefix in ("text", "rounded"):
        number = _number(value)
        if number is None:
            return None
        return {"font_size" if prefix == "text" else "rounded": number}
    if prefix in ("w", "h"):
        number = _number(value)
        return {("width" if prefix == "w" else "height"): number} if number is not None else None
    if prefix == "gap":
        number = _number(value)
        return {"gap": number} if number is not None else None
    for name, key in (("gap-x", "gap_x"), ("gap-y", "gap_y")):
        if prefix == name:
            number = _number(value)
            return {key: number} if number is not None else None
    for name, keys in _MARGIN:
        if prefix == name.rstrip("-"):
            if value.strip().lower() == "auto":
                return {key: "auto" for key in keys}
            number = _number(value)
            return {key: number for key in keys} if number is not None else None
    for name, key in _SPACE:
        if prefix == name.rstrip("-"):
            number = _number(value)
            return {key: number} if number is not None else None
    for name, axis in _PADDING:
        if prefix == name.rstrip("-"):
            number = _number(value)
            if number is None:
                return None
            rule = {}
            if axis in ("both", "x"):
                rule["padx"] = number
            if axis in ("both", "y"):
                rule["pady"] = number
            return rule
    return None


# A number from a bracket value: 13, 13px, 1.5rem
def _number(value):
    text = value.strip().lower()
    scale = 16 if text.endswith("rem") else 1
    text = text.removesuffix("rem").removesuffix("px")
    try:
        return int(round(float(text) * scale))
    except ValueError:
        return None


# A colour written out: #rgb, #rrggbb, or an X11 name Tk knows
def _literal_color(value):
    if value.startswith("#"):
        digits = value[1:]
        if len(digits) in (3, 6, 9) and all(c in "0123456789abcdefABCDEF" for c in digits):
            return value
        return None
    if value == "transparent":
        return "transparent"
    return value if value.replace("-", "").isalpha() else None


# Tk paints every background, so transparent is accepted and then never set
def _paintable(color):
    return bool(color) and color != "transparent"


def _rgb(widget, color):
    """Any colour Tk knows, as #rrggbb.

    Tk hands back names as well as hex. On Windows a widget's default background is
    "SystemButtonFace", and Pillow cannot parse that: it raises ValueError unknown
    color specifier. Asking Tk for the numbers turns every name it understands into
    something Pillow does understand, on every platform.
    """
    if not color or color.startswith("#"):
        return color
    try:
        red, green, blue = widget.winfo_rgb(color)
    except (tk.TclError, ValueError):
        return color
    return "#%02x%02x%02x" % (red >> 8, green >> 8, blue >> 8)


# Colour names: "white", "black", "blue-600", "slate-100"
def _color(name):
    if not name:
        return None
    if name in THEME["colors"]:
        value = THEME["colors"][name]
        return value if isinstance(value, str) else None
    family, _, shade = name.rpartition("-")
    shades = THEME["colors"].get(family)
    if not isinstance(shades, dict):
        return None
    if shade.isdigit() and int(shade) in shades:
        return shades[int(shade)]
    return shades.get(shade)


def _spacing(name):
    return THEME["spacing"].get(name)


def _normalize(style):
    if style.get("border_width") and "border_color" not in style:
        style["border_color"] = THEME["border_default"]
    return style


def _merge(style, extra):
    merged = {k: v for k, v in style.items() if k != "states"}
    merged.update(extra)
    return merged


# One class string folded into what a widget already carries: a class named twice
# keeps the later value, a class named once stays until something takes it away
def _absorb(style, extra):
    merged = dict(style)
    for key, value in extra.items():
        if key == "unknown":
            continue
        if key == "states":
            merged["states"] = _absorb_states(merged.get("states"), value)
        elif key == "responsive":
            responsive = dict(merged.get("responsive") or {})
            for name, rule in value.items():
                target = dict(responsive.get(name) or {})
                if "states" in rule:
                    target["states"] = _absorb_states(target.get("states"),
                                                      rule["states"])
                    rule = {k: v for k, v in rule.items() if k != "states"}
                target.update(rule)
                responsive[name] = target
            merged["responsive"] = responsive
        else:
            merged[key] = value
    return merged


def _absorb_states(current, extra):
    states = dict(current or {})
    for name, rule in extra.items():
        states[name] = dict(states.get(name) or {}, **rule)
    return states


# Applying a style: one entry point for tk and ttk widgets
STYLE_BUILD_COUNT = 0


# Fonts that carry an underline or a strike, cached by their settings
_FONT_CACHE = {}


def _decorated_font(widget, style):
    family = style.get("font_family", THEME["font_family"])
    size = style.get("font_size", THEME["font_sizes"]["base"])
    weight = style.get("font_weight", "normal")
    slant = style.get("font_slant", "roman")
    underline = 1 if style.get("underline") else 0
    overstrike = 1 if style.get("overstrike") else 0
    # A Tk font belongs to one interpreter, so that is part of the key: a font made
    # for a window that has since been destroyed is a name the next window does not
    # know, and Tk then quietly falls back to the default font, underline and all.
    key = (id(widget.tk), family, size, weight, slant, underline, overstrike)
    cached = _FONT_CACHE.get(key)
    if cached is not None and getattr(cached, "_tk", None) is not widget.tk:
        cached = None
    if cached is None:
        cached = tkfont.Font(root=widget, family=family, size=-int(size), weight=weight,
                             slant=slant, underline=underline, overstrike=overstrike)
        _FONT_CACHE[key] = cached
    return cached


# Flex containers: the frame remembers direction, gap, alignment and distribution,
# and its children pack themselves the first time they are styled.
def _flex_config(style):
    if not style.get("flex"):
        return None
    gap = style.get("gap", 0)
    return {"dir": style.get("flex_dir", "row"),
            "gap": gap,
            "gap_x": style.get("gap_x", gap),
            "gap_y": style.get("gap_y", gap),
            "items": style.get("items"),
            "justify": style.get("justify", "start"),
            "bg": style.get("bg"),
            "wrap": bool(style.get("wrap")),
            "count": 0,
            "spacers": [],
            "tail": None,
            "last_width": None,
            "last_height": None,
            "height_before": None}


# A spacer is an empty frame that soaks up the free space pack cannot distribute
def _spacer(master, config, side):
    frame = tk.Frame(master, bd=0, highlightthickness=0, width=1, height=1)
    frame._uc_spacer = True
    if config.get("bg"):
        frame.configure(bg=config["bg"])
    if side == "top":
        frame.pack(side="top", expand=True, fill="y")
    else:
        frame.pack(side="left", expand=True, fill="x")
    config["spacers"].append(frame)
    return frame


# w-full and h-full outside a flex container are a plain pack fill
def _apply_full(widget, style):
    if widget.winfo_manager():
        return
    if style.get("w_full") and style.get("h_full"):
        widget.pack(fill="both")
    elif style.get("w_full"):
        widget.pack(fill="x")
    elif style.get("h_full"):
        widget.pack(fill="y")


# Margins, space-* and gap outside flex
#
# None of these is the widget's own padding. Tk's padding sits inside the widget and
# never separates it from its neighbours, so m-* has to become padx/pady on the
# geometry manager's call instead, which is the one place pack and grid both read.
# tkwind keeps the widget's own pack and grid methods and wraps them once, so the
# same class string works on a widget you pack yourself and on one the flex layout
# packs for it.

_SIDES = ("top", "right", "bottom", "left")
_SIDE_KEYS = (("top", "mt"), ("right", "mr"), ("bottom", "mb"), ("left", "ml"))


def _margins(style):
    """Each side's margin: pixels, "auto", or None when the side is unset."""
    return {side: style.get(key) for side, key in _SIDE_KEYS}


def _pad_pair(value):
    """One Tk pad option as a (first, second) pair: an int, a list, or nothing."""
    if value is None:
        return (0, 0)
    if isinstance(value, (tuple, list)):
        first = int(value[0]) if value else 0
        return (first, int(value[1])) if len(value) > 1 else (first, first)
    try:
        return (int(value), int(value))
    except (TypeError, ValueError):
        return (0, 0)


def _geo_info(widget, manager):
    try:
        return getattr(widget, manager + "_info")()
    except tk.TclError:
        return {}


def _bind_geometry(widget):
    """Send this widget's pack() and grid() through the margin rules, once."""
    if getattr(widget, "_uc_geometry_bound", False):
        return
    widget._uc_geometry_bound = True
    originals = {}
    for name in ("pack", "pack_configure", "grid", "grid_configure"):
        # a Tk root has neither, and a widget in a canvas window has no pack
        original = getattr(widget, name, None)
        if original is None:
            continue
        originals[name] = original
        setattr(widget, name, _geometry_wrapper(widget, name, original))
    widget._uc_geometry = originals


def _geometry_wrapper(widget, name, original):
    manager = "grid" if name.startswith("grid") else "pack"

    def call(*args, **kwargs):
        pads = _apply_geometry(widget, manager, kwargs)
        widget.__dict__.setdefault("_uc_geo_applied", {})[manager] = pads
        return original(*args, **kwargs)

    call.__name__ = name
    call.__doc__ = original.__doc__
    return call


def _remember_base(widget, manager, kwargs):
    """What the caller asked the geometry manager for, kept for the next rebuild.

    A margin is added to this, never instead of it: your own padx and anchor stay
    yours, and a class that stops applying can put them back.
    """
    store = getattr(widget, "_uc_geo_base", None)
    if store is None:
        store = widget._uc_geo_base = {}
    base = store.get(manager)
    if base is None:
        current = _geo_info(widget, manager)
        base = (_pad_pair(current.get("padx")), _pad_pair(current.get("pady")),
                current.get("anchor"))
    if "padx" in kwargs or "pady" in kwargs or "anchor" in kwargs:
        base = (_pad_pair(kwargs["padx"]) if "padx" in kwargs else base[0],
                _pad_pair(kwargs["pady"]) if "pady" in kwargs else base[1],
                kwargs.get("anchor", base[2]))
    store[manager] = base
    return base


def _spacing_pads(widget, manager, side, kwargs):
    """What the widget's margin and its container's spacing add on each side."""
    pads = dict.fromkeys(_SIDES, 0)
    style = getattr(widget, "_uc_resolved", None) or {}
    for name, value in _margins(style).items():
        if isinstance(value, int):
            pads[name] += value
    parent = getattr(widget, "master", None)
    if parent is None:
        return pads
    gap = getattr(parent, "_uc_gap", None) or {}
    space = getattr(parent, "_uc_space", None) or {}
    first = _is_first_child(widget, manager, parent)
    if manager == "grid":
        info = _geo_info(widget, "grid")
        row = _as_int(kwargs.get("row", info.get("row")))
        column = _as_int(kwargs.get("column", info.get("column")))
        if column:
            pads["left"] += _gap_value(gap, "x")
        if row:
            pads["top"] += _gap_value(gap, "y")
    elif not first:
        # A plain pack stacks along the side it was given, and that is the axis a
        # bare gap-* has to space
        axis = "y" if (side or "top") in ("top", "bottom") else "x"
        pads["left" if axis == "x" else "top"] += _gap_value(gap, axis)
    if not first:
        pads["left"] += _as_int(space.get("x"))
        pads["top"] += _as_int(space.get("y"))
    return pads


def _gap_value(gap, axis):
    value = gap.get(axis)
    if value is None:
        value = gap.get("both")
    return _as_int(value)


def _as_int(value):
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _is_first_child(widget, manager, parent):
    """True for the child that opens the layout, which gets no leading space."""
    flex = getattr(parent, "_tkwind_flex", None)
    if flex is not None and manager == "pack":
        index = getattr(widget, "_uc_flex_index", None)
        if index is not None:
            return index == 0
    for child in parent.winfo_children():
        if child is widget:
            return True
        if getattr(child, "_uc_spacer", False) or _is_overlay(child):
            continue
        if child.winfo_manager() == manager:
            return False
    return True


def _auto_anchor(widget, manager, side):
    """The pack anchor that mx-auto and my-auto stand for."""
    if manager != "pack":
        # grid centres in its cell by itself, so an auto margin only means "no pad"
        return None
    margin = _margins(getattr(widget, "_uc_resolved", None) or {})
    horizontal = margin["left"] == "auto" and margin["right"] == "auto"
    vertical = margin["top"] == "auto" and margin["bottom"] == "auto"
    if horizontal and vertical:
        return "center"
    if horizontal:
        return "s" if side == "bottom" else "n"
    if vertical:
        return "e" if side == "right" else "w"
    return None


def _apply_geometry(widget, manager, kwargs):
    """Add the margin and the container's spacing to one pack or grid call."""
    base = _remember_base(widget, manager, kwargs)
    side = kwargs.get("side") or _geo_info(widget, manager).get("side")
    pads = _spacing_pads(widget, manager, side, kwargs)
    padx = (base[0][0] + pads["left"], base[0][1] + pads["right"])
    pady = (base[1][0] + pads["top"], base[1][1] + pads["bottom"])
    if padx != base[0]:
        kwargs["padx"] = padx
    if pady != base[1]:
        kwargs["pady"] = pady
    anchor = _auto_anchor(widget, manager, side)
    if anchor:
        kwargs["anchor"] = anchor
    elif base[2] is not None:
        kwargs["anchor"] = base[2]
    return (padx, pady, kwargs.get("anchor"))


def _refresh_geometry(widget):
    """Re-apply the pads this widget's margin and its container's spacing ask for."""
    manager = widget.winfo_manager()
    originals = getattr(widget, "_uc_geometry", None)
    if manager not in ("pack", "grid") or not originals:
        return
    base = _remember_base(widget, manager, {})
    kwargs = {"padx": base[0], "pady": base[1]}
    if base[2] is not None:
        kwargs["anchor"] = base[2]
    pads = _apply_geometry(widget, manager, kwargs)
    applied = getattr(widget, "_uc_geo_applied", None)
    if applied is None:
        applied = widget._uc_geo_applied = {}
    if applied.get(manager) == pads:
        return
    applied[manager] = pads
    try:
        originals[manager + "_configure"](**kwargs)
    except tk.TclError:
        pass


def _apply_spacing(widget, style):
    """Record the space this container puts between its children, then apply it."""
    space = {}
    for axis in ("x", "y"):
        value = style.get("space_" + axis)
        if value is not None:
            space[axis] = int(value)
    widget._uc_space = space or None
    if style.get("flex"):
        # the flex layout applies gap itself, per direction and per line
        widget._uc_gap = None
    else:
        gap = {"x": style.get("gap_x"), "y": style.get("gap_y"),
               "both": style.get("gap")}
        widget._uc_gap = gap if any(v is not None for v in gap.values()) else None
    has = bool(widget._uc_space or widget._uc_gap)
    if has:
        _bind_spacing(widget)
    if has or getattr(widget, "_uc_spacing", False):
        _sync_spacing(widget)
    widget._uc_spacing = has
    _refresh_geometry(widget)


def _bind_spacing(container):
    """Catch children that are packed after the container was styled."""
    if getattr(container, "_uc_spacing_bound", False):
        return
    container._uc_spacing_bound = True
    container.bind("<Configure>",
                   lambda event: _on_spacing_configure(container, event), add="+")


def _on_spacing_configure(container, event):
    if event.widget is not container:
        return
    if getattr(container, "_uc_spacing_after", None):
        return
    container._uc_spacing_after = container.after_idle(
        lambda: _on_spacing_settled(container))


def _on_spacing_settled(container):
    container._uc_spacing_after = None
    try:
        _sync_spacing(container)
    except tk.TclError:
        pass


def _sync_spacing(container):
    """Give every child the pads the container's spacing now asks for."""
    for child in container.winfo_children():
        if getattr(child, "_uc_spacer", False) or _is_overlay(child):
            continue
        _bind_geometry(child)
        _refresh_geometry(child)


# Wrapping is row-only: a column would wrap into columns, and the height of the
# container is computed by the library, so that would chase its own tail.
def _wrapping(config):
    return bool(config.get("wrap")) and config.get("dir") == "row"

# An option Tk was never told about comes back as a Tcl pixel object, not an int
def _pixels(widget, option):
    try:
        return int(str(widget.cget(option)))
    except (tk.TclError, ValueError):
        return 0


def _start_wrap(container, config):
    if config.get("height_before") is None and "height" in container.keys():
        config["height_before"] = container.cget("height")
    _bind_wrap(container)
    for child in container.pack_slaves():
        if getattr(child, "_uc_spacer", False):
            child.destroy()
        else:
            child.pack_forget()
    config["count"] = 0
    config["spacers"] = []
    config["tail"] = None
    for child in container.winfo_children():
        if not getattr(child, "_uc_spacer", False) and not _is_overlay(child):
            child._uc_flex_packed = True
    _wrap_layout(container, config)


def _stop_wrap(container, config):
    for child in container.winfo_children():
        if child.winfo_manager() == "place" and not _is_overlay(child):
            child.place_forget()
    if config.get("height_before") is not None and "height" in container.keys():
        try:
            container.configure(height=config["height_before"])
        except tk.TclError:
            pass
    config["last_width"] = None
    config["last_height"] = None


def _bind_wrap(container):
    if getattr(container, "_uc_wrap_bound", False):
        return
    container._uc_wrap_bound = True
    container.bind("<Configure>",
                   lambda event: _on_wrap_configure(container, event), add="+")


def _on_wrap_configure(container, event):
    if event.widget is not container:
        return
    config = getattr(container, "_tkwind_flex", None)
    if not config or not _wrapping(config):
        return
    pending = getattr(container, "_uc_wrap_after", None)
    if pending:
        try:
            container.after_cancel(pending)
        except tk.TclError:
            pass
    container._uc_wrap_after = container.after(
        RESIZE_DEBOUNCE_MS, lambda: _wrap_layout(container, config, event.width))


# Lines of children, placed by hand because pack has no way to wrap
def _wrap_layout(container, config, width=None):
    if not _wrapping(config):
        return
    children = sorted((c for c in container.winfo_children()
                       if not getattr(c, "_uc_spacer", False)
                       and not _is_overlay(c)),
                      key=lambda c: getattr(c, "_uc_order", None) or 0)
    if not children:
        return
    container.update_idletasks()
    if not width or width <= 1:
        width = container.winfo_width()
    if width <= 1:
        width = container.winfo_reqwidth()
    # The container's own p-* padding and border, which place does not apply itself
    padx = _pixels(container, "padx")
    pady = _pixels(container, "pady")
    border = _pixels(container, "bd") + _pixels(container, "highlightthickness")
    inset_x = padx + border
    inset_y = pady + border
    width = max(width - 2 * inset_x, 1)
    gap_x = config.get("gap_x", config.get("gap", 0))
    gap_y = config.get("gap_y", config.get("gap", 0))
    space = getattr(container, "_uc_space", None) or {}
    # space-x is the space between items, and in a row the only place space-y can go
    # without staggering the items is between the lines
    space_x = _as_int(space.get("x"))
    space_y = _as_int(space.get("y"))
    lines, line, used = [], [], 0
    for position, child in enumerate(children):
        margin = _margins(getattr(child, "_uc_resolved", None) or {})
        pads = tuple(value if isinstance(value, int) else 0
                     for value in (margin["top"], margin["right"],
                                   margin["bottom"], margin["left"]))
        if position:
            pads = (pads[0], pads[1], pads[2], pads[3] + space_x)
        child_width = child.winfo_reqwidth()
        if line and used + pads[3] + child_width > width:
            lines.append(line)
            line, used = [], 0
        line.append((child, child_width, child.winfo_reqheight(), pads))
        used += pads[3] + child_width + pads[1] + gap_x
    if line:
        lines.append(line)
    items = config.get("items")
    y = 0
    for line in lines:
        line_height = max(height + pads[0] + pads[2]
                          for _child, _width, height, pads in line)
        x = 0
        for child, child_width, child_height, pads in line:
            offset = pads[0]
            if items == "center":
                offset = pads[0] + (line_height - pads[0] - pads[2] - child_height) // 2
            elif items == "end":
                offset = line_height - pads[2] - child_height
            child.place(x=inset_x + x + pads[3], y=inset_y + y + offset)
            x += pads[3] + child_width + pads[1] + gap_x
        y += line_height + gap_y + space_y
    # Lines, plus the gaps between them, plus the container's own padding and border
    total = y - gap_y - space_y + 2 * inset_y
    config["last_width"] = width
    if config.get("last_height") != total and "height" in container.keys():
        config["last_height"] = total
        try:
            container.configure(height=total)
        except tk.TclError:
            pass


def _apply_flex(widget, style):
    fresh = _flex_config(style)
    if not fresh:
        config = getattr(widget, "_tkwind_flex", None)
        if config is not None:
            # the class is gone, so the container goes back to plain packing
            _stop_flex(widget, config)
    if fresh:
        config = getattr(widget, "_tkwind_flex", None)
        if config is None:
            widget._tkwind_flex = fresh
            config = fresh
            if config["wrap"]:
                _start_wrap(widget, config)
        else:
            keys = ("dir", "gap", "gap_x", "gap_y", "items", "justify", "bg", "wrap")
            changed = any(config.get(k) != fresh.get(k) for k in keys)
            for key in keys:
                config[key] = fresh[key]
            if changed:
                if _wrapping(config):
                    _start_wrap(widget, config)
                else:
                    _stop_wrap(widget, config)
                    _rebuild_flex(widget, config)
            elif _wrapping(config):
                _wrap_layout(widget, config)
    parent = getattr(getattr(widget, "master", None), "_tkwind_flex", None)
    if not parent:
        _apply_full(widget, style)
        return
    # A child that changes its order makes the container pack itself again
    order = style.get("order")
    if getattr(widget, "_uc_order", None) != order:
        widget._uc_order = order
        if _wrapping(parent):
            _wrap_layout(widget.master, parent)
            return
        _rebuild_flex(widget.master, parent)
    if _wrapping(parent):
        if getattr(widget, "_uc_flex_packed", False) and widget.winfo_manager() == "pack":
            widget.pack_forget()
        widget._uc_flex_packed = True
        _wrap_layout(widget.master, parent)
        return
    if getattr(widget, "_uc_flex_packed", False) and widget.winfo_manager() == "pack":
        _pack_into_flex(widget, parent, style, update=True)
        return
    if widget.winfo_manager():
        return
    _pack_into_flex(widget, parent, style)
    if _has_order(widget.master):
        # a new child lands at the end of the row, which is the wrong place when
        # something already in it carries an order-*
        _rebuild_flex(widget.master, parent)


# A flex child packs itself once, then updates its own options in place
def _pack_into_flex(widget, parent, style, update=False):
    side = "top" if parent.get("dir") == "col" else "left"
    justify = parent.get("justify", "start")
    index = getattr(widget, "_uc_flex_index", parent.get("count", 0))
    # Spacers stand in for justify-content, which pack has no concept of
    if not update:
        if justify == "end" and index == 0:
            _spacer(widget.master, parent, side)
        elif justify == "center" and index == 0:
            # one spacer in front and the tail spacer behind, so the children stay
            # together in the middle; a spacer per child would spread them out
            _spacer(widget.master, parent, side)
        elif justify == "between" and index > 0:
            _spacer(widget.master, parent, side)
    opts = {"side": side, "anchor": "center", "fill": "none", "padx": 0, "pady": 0}
    items = parent.get("items")
    if items == "start":
        opts["anchor"] = "n" if side == "left" else "w"
    elif items == "center":
        opts["anchor"] = "center"
    elif items == "end":
        opts["anchor"] = "s" if side == "left" else "e"
    elif items == "stretch":
        opts["fill"] = "y" if side == "left" else "x"
    if style.get("w_full") and style.get("h_full"):
        opts["fill"] = "both"
    elif style.get("w_full"):
        opts["fill"] = "x"
    elif style.get("h_full"):
        opts["fill"] = "y"
    gap = parent.get("gap_x" if side == "left" else "gap_y", 0)
    pad = gap if index > 0 else 0
    if pad:
        if side == "left":
            opts["padx"] = (pad, 0)
        else:
            opts["pady"] = (pad, 0)
    widget._uc_flex_index = index
    if update:
        widget.pack_configure(**opts)
        return
    widget.pack(**opts)
    widget._uc_flex_packed = True
    widget._uc_order = style.get("order")
    parent["count"] = index + 1
    _bind_flex_destroy(widget)
    # A centred row needs a closing spacer that stays last as children arrive
    if justify == "center":
        tail = parent.get("tail")
        if tail is None:
            parent["tail"] = _spacer(widget.master, parent, side)
        else:
            tail.pack_forget()
            tail.pack(side=side, expand=True, fill="y" if side == "top" else "x")


def _stop_flex(container, config):
    """Undo flex: drop the spacers and hand the children back to a plain pack.

    A flex container that loses its class, which is what happens when md:flex stops
    applying, has to stop laying its children out, or the layout stays where the
    last breakpoint put it.
    """
    if _wrapping(config):
        _stop_wrap(container, config)
    for child in list(container.winfo_children()):
        if getattr(child, "_uc_spacer", False):
            child.destroy()
            continue
        if not getattr(child, "_uc_flex_packed", False):
            continue
        child._uc_flex_packed = False
        child._uc_flex_index = None
        try:
            if child.winfo_manager() == "place":
                child.place_forget()
            elif child.winfo_manager() == "pack":
                child.pack_forget()
            # explicit zero padding clears the gap the flex layout put on it
            child.pack(padx=(0, 0), pady=(0, 0))
        except tk.TclError:
            pass
    container._tkwind_flex = None


def _has_order(container):
    return any(getattr(child, "_uc_order", None) is not None
               for child in container.winfo_children()
               if getattr(child, "_uc_flex_packed", False))


# A child that goes away leaves a gap in the row it was in: the gap it carried
# moves to whoever follows it, and a spacer it owned stays behind
def _bind_flex_destroy(widget):
    if getattr(widget, "_uc_flex_destroy_bound", False):
        return
    widget._uc_flex_destroy_bound = True
    widget.bind("<Destroy>", lambda event: _on_flex_child_destroy(widget, event), add="+")


def _on_flex_child_destroy(widget, event):
    if event.widget is not widget:
        return
    parent = getattr(widget, "master", None)
    if parent is None or not getattr(parent, "_tkwind_flex", None):
        return
    # The widget is still in the container while its <Destroy> runs, so the layout
    # is rebuilt once it has actually gone
    try:
        parent.after_idle(lambda: _relayout_flex(parent))
    except tk.TclError:
        pass


def _relayout_flex(container):
    config = getattr(container, "_tkwind_flex", None)
    if not config:
        return
    try:
        if not container.winfo_exists():
            return
        if _wrapping(config):
            _wrap_layout(container, config)
        else:
            _rebuild_flex(container, config)
    except tk.TclError:
        pass


# A direction, gap or alignment change re-packs every child, spacers included
def _rebuild_flex(container, config):
    # Only the children the library packed move; a manual pack keeps its options
    # Creation order is the tie breaker, so clearing order-* puts things back
    children = sorted((c for c in container.winfo_children()
                       if getattr(c, "_uc_flex_packed", False)),
                      key=lambda c: getattr(c, "_uc_order", None) or 0)
    for child in container.pack_slaves():
        if getattr(child, "_uc_spacer", False):
            child.destroy()
        elif getattr(child, "_uc_flex_packed", False):
            child.pack_forget()
            child._uc_flex_packed = False
    config["count"] = 0
    config["spacers"] = []
    config["tail"] = None
    for child in children:
        child._uc_flex_index = config["count"]
        _pack_into_flex(child, config, getattr(child, "_uc_resolved", None) or {})


# --------------------------------------------------------------- grid layout

# Tailwind stops at twelve columns, and so does this
_GRID_MAX = 12


def _grid_count(text):
    """The number in a grid-cols-*, col-span-* or row-span-* class, or None."""
    if text.isdigit():
        count = int(text)
        if 1 <= count <= _GRID_MAX:
            return count
    return None


def _grid_config(style):
    """How many columns a container asks for, or None when it is not a grid."""
    if not style.get("grid"):
        return None
    return {"cols": style.get("grid_cols") or 1}


def _apply_grid(widget, style):
    """Lay a grid container's children out, and put a child in its parent's grid."""
    fresh = _grid_config(style)
    if not fresh:
        config = getattr(widget, "_tkwind_grid", None)
        if config is not None:
            _stop_grid(widget, config)
    else:
        config = getattr(widget, "_tkwind_grid", None)
        if config is None:
            widget._tkwind_grid = fresh
            _grid_columns(widget, fresh)
        elif config["cols"] != fresh["cols"]:
            config["cols"] = fresh["cols"]
            _grid_columns(widget, fresh)
        _grid_place(widget, fresh)
    parent = getattr(getattr(widget, "master", None), "_tkwind_grid", None)
    if parent:
        # a span this child just gained or lost moves everything after it
        _grid_place(widget.master, parent)


def _grid_columns(container, config):
    """Equal-width columns, and every column the container no longer has let go."""
    cols = config["cols"]
    for index in range(_GRID_MAX):
        wanted = index < cols
        try:
            container.grid_columnconfigure(
                index, weight=1 if wanted else 0,
                uniform="tkwind" if wanted else "")
        except tk.TclError:
            return


def _grid_place(container, config):
    """Fill the grid row by row in creation order, the way CSS auto-placement does.

    A child takes the first cell that is free and that its col-span-* and
    row-span-* fit in. The margin and the container's gap are added by the same
    geometry wrapper that handles a plain grid, so a gap lands between cells and
    not around the outside.
    """
    cols = max(1, config["cols"])
    occupied = set()
    row = 0
    column = 0
    for child in container.winfo_children():
        if _is_overlay(child) or getattr(child, "_uc_spacer", False):
            continue
        if not getattr(child, "_uc_grid_placed", False):
            manager = child.winfo_manager()
            if manager:
                # the application placed this one itself, so it keeps its place and
                # the cells it covers stay out of the auto-placement
                info = child.grid_info() if manager == "grid" else {}
                if info:
                    occupied |= {(info.get("row", 0) + down,
                                  info.get("column", 0) + across)
                                 for down in range(info.get("rowspan", 1))
                                 for across in range(info.get("columnspan", 1))}
                continue
        style = getattr(child, "_uc_resolved", None) or {}
        span_x = min(int(style.get("col_span") or 1), cols)
        span_y = max(1, int(style.get("row_span") or 1))
        while True:
            if column + span_x > cols:
                row += 1
                column = 0
                continue
            cells = {(row + down, column + across)
                     for down in range(span_y) for across in range(span_x)}
            if cells & occupied:
                column += 1
                continue
            break
        occupied |= cells
        try:
            child.grid(row=row, column=column, rowspan=span_y, columnspan=span_x,
                       sticky="nsew")
        except tk.TclError:
            continue
        child._uc_grid_placed = True
        _bind_grid_destroy(child)
        column += span_x


def _stop_grid(container, config):
    """Undo the grid: the children it placed go back to plain geometry."""
    for child in container.winfo_children():
        if not getattr(child, "_uc_grid_placed", False):
            continue
        child._uc_grid_placed = False
        try:
            if child.winfo_manager() == "grid":
                child.grid_forget()
        except tk.TclError:
            pass
    _grid_columns(container, {"cols": 0})
    container._tkwind_grid = None


def _bind_grid_destroy(widget):
    if getattr(widget, "_uc_grid_destroy_bound", False):
        return
    widget._uc_grid_destroy_bound = True
    widget.bind("<Destroy>", lambda event: _on_grid_child_destroy(widget, event),
                add="+")


def _on_grid_child_destroy(widget, event):
    if event.widget is not widget:
        return
    parent = getattr(widget, "master", None)
    if parent is None or not getattr(parent, "_tkwind_grid", None):
        return
    # the widget is still in the container while its <Destroy> runs, so the grid is
    # filled again once it has actually gone
    widget._uc_grid_placed = False
    try:
        parent.after_idle(lambda: _relayout_grid(parent))
    except tk.TclError:
        pass


def _relayout_grid(container):
    config = getattr(container, "_tkwind_grid", None)
    if not config:
        return
    try:
        if container.winfo_exists():
            _grid_place(container, config)
    except tk.TclError:
        pass


# One record per styled widget, weak so a destroyed widget leaves nothing behind
_STYLED = weakref.WeakKeyDictionary()


# The window width decides which breakpoint is live, never the screen width
# The window width decides which breakpoint is live, never the screen width
def _window_width(widget):
    top = widget.winfo_toplevel()
    width = getattr(top, "_uc_width", None)
    if not width or width <= 1:
        width = top.winfo_width()
    return width if width > 1 else 0


def _active_breakpoint(width):
    active = None
    for name, min_width in BREAKPOINTS:
        if width >= min_width:
            active = name
    return active


# Base style, then every breakpoint at or below the current width, in order
def _resolve(style, width):
    resolved = {k: v for k, v in style.items() if k != "responsive"}
    responsive = style.get("responsive") or {}
    for name, min_width in BREAKPOINTS:
        if width >= min_width and name in responsive:
            extra = dict(responsive[name])
            states = extra.pop("states", None)
            resolved.update(extra)
            if states:
                # a state inside a breakpoint adds to the states outside it
                merged = dict(resolved.get("states") or {})
                for key, value in states.items():
                    merged[key] = dict(merged.get(key) or {}, **value)
                resolved["states"] = merged
    resolved["breakpoint"] = _active_breakpoint(width)
    return _normalize(resolved)


def _bind_resize(widget):
    root = widget.winfo_toplevel()
    if getattr(root, "_uc_resize_bound", False):
        return
    root._uc_resize_bound = True
    root.bind("<Configure>", lambda event: _on_configure(root, event), add="+")
    root.bind("<Destroy>", lambda event: _on_destroy_root(root, event), add="+")


# A window going away must not leave a refresh queued against it
def _on_destroy_root(root, event):
    if event.widget is not root:
        return
    pending = getattr(root, "_uc_resize_after", None)
    if pending:
        try:
            root.after_cancel(pending)
        except tk.TclError:
            pass
        root._uc_resize_after = None
    # A window closed before it has settled still has its reading waiting to run,
    # and an after() that outlives its window prints a Tcl error nobody asked for
    describe_after = _DESCRIBE_PENDING.pop(root, None)
    if describe_after:
        try:
            root.after_cancel(describe_after)
        except tk.TclError:
            pass
    _WALK.pop(root, None)


# Configure fires for every child too, so filter to the window and debounce
def _on_configure(root, event):
    if event.widget is not root:
        return
    root._uc_width = event.width
    pending = getattr(root, "_uc_resize_after", None)
    if pending:
        try:
            root.after_cancel(pending)
        except tk.TclError:
            pass
    root._uc_resize_after = root.after(RESIZE_DEBOUNCE_MS, lambda: _refresh(root))


def _refresh(root):
    root._uc_resize_after = None
    width = getattr(root, "_uc_width", None) or root.winfo_width()
    for widget, record in list(_STYLED.items()):
        try:
            if widget.winfo_toplevel() is not root:
                continue
            resolved = _resolve(record["style"], width)
            if resolved.get("breakpoint") == record.get("active"):
                continue
            record["active"] = resolved.get("breakpoint")
            _apply_style(widget, resolved, reset=True)
        except tk.TclError:
            _STYLED.pop(widget, None)
    # A breakpoint can change the colour behind a widget as well as the widget
    # itself, so the corner masks are repainted once every background has settled.
    for widget in list(_STYLED):
        if not getattr(widget, "_uc_round", None):
            continue
        try:
            if widget.winfo_toplevel() is root:
                _apply_round(widget, widget._uc_resolved)
        except tk.TclError:
            pass


# Truncate: shorten the text until it fits the width the widget was given
def _bind_truncate(widget):
    if getattr(widget, "_uc_truncate_bound", False):
        return
    # A Frame, a Canvas, a Listbox or a Text has no text option to shorten. The class
    # is accepted and skipped, the way w-* is skipped on a widget with no pixel width,
    # rather than raising out of apply() for a widget it cannot apply to.
    if "text" not in widget.keys():
        return
    widget._uc_truncate_bound = True
    widget._uc_truncate_full = widget.cget("text")
    widget.bind("<Configure>", lambda event: _apply_truncate(widget), add="+")
    # The first Configure can arrive before the widget has a width, so try again
    widget.after(1, lambda: _apply_truncate(widget))


def _apply_truncate(widget):
    full = getattr(widget, "_uc_truncate_full", None)
    if not full:
        return
    try:
        _shorten_to_fit(widget, full)
    except tk.TclError:
        # The widget was destroyed between the callback being queued and it running
        pass


def _shorten_to_fit(widget, full):
    try:
        font_name = widget.cget("font")
    except tk.TclError:
        font_name = ""
    padx = _pixels(widget, "padx")
    try:
        font = tkfont.Font(font=font_name) if font_name else tkfont.nametofont("TkDefaultFont")
    except tk.TclError:
        return
    available = widget.winfo_width() - 2 * padx - 2
    if available <= 1:
        return
    if font.measure(full) <= available:
        if widget.cget("text") != full:
            widget.configure(text=full)
        return
    low, high = 0, len(full)
    while low < high:
        middle = (low + high + 1) // 2
        if font.measure(full[:middle] + "...") <= available:
            low = middle
        else:
            high = middle - 1
    shortened = full[:low] + "..."
    if widget.cget("text") != shortened:
        widget.configure(text=shortened)


# Rounded corners: four masks, one per corner ---------------------------------

def _is_overlay(widget):
    """True for the corner masks tkwind adds, so layout code can skip them."""
    return bool(getattr(widget, "_uc_round_overlay", False))


def _cget_bg(widget):
    try:
        return widget.cget("bg")
    except tk.TclError:
        return None


def _widget_fill(widget, style):
    """The colour the widget paints its own background with, as #rrggbb."""
    for color in (style.get("bg"), _cget_bg(widget)):
        if _paintable(color):
            return _rgb(widget, color)
    return None


def _behind(widget):
    """The colour visible where the widget's corners are cut away, as #rrggbb."""
    parent = widget.master
    if parent is None:
        return None
    record = getattr(parent, "_uc_resolved", None)
    if record and _paintable(record.get("bg")):
        return _rgb(widget, record["bg"])
    color = _cget_bg(parent)
    if _paintable(color):
        return _rgb(widget, color)
    try:
        color = ttk.Style(widget).lookup(parent.winfo_class(), "background")
    except tk.TclError:
        return None
    return _rgb(widget, color) if _paintable(color) else None


def _round_supported(widget):
    """A window has nothing behind it to paint with, so it is not rounded."""
    try:
        return widget is not widget.winfo_toplevel() and widget.master is not None
    except tk.TclError:
        return False


def _round_inside(widget):
    """A container takes the masks inside, under its children, so nothing is covered.

    A Label or a Button has no children to sit under, so its masks go on top and
    cover an r by r square at each corner. Keep the padding at least as large as
    the radius on those and the content never reaches a mask.
    """
    return isinstance(widget, (tk.Frame, tk.LabelFrame, ttk.Frame))


def _radius_for(widget, radius):
    """The radius actually drawn: rounded-full and small widgets are clamped."""
    width = widget.winfo_width()
    height = widget.winfo_height()
    if width <= 1:
        width = widget.winfo_reqwidth()
    if height <= 1:
        height = widget.winfo_reqheight()
    limit = max(min(width, height) // 2, 1)
    if radius >= _FULL_RADIUS:
        return limit
    return max(1, min(radius, limit))


# Widgets that paint text of their own; a container's text is in its children
_TEXT_CLASSES = {"Label", "Button", "Checkbutton", "Radiobutton", "Menubutton"}


def _has_text(widget):
    """True for a leaf widget that paints its own text, tk or ttk."""
    name = widget.winfo_class()
    return name in _TEXT_CLASSES or (name[:1] == "T" and name[1:] in _TEXT_CLASSES)


def _content_size(widget):
    """The widget's own request with the padding this rule added taken back out.

    The request, not the placed size: a wrap container places a child at the size
    it measured, so the size it was given can lag the request by a frame, and the
    padding is ours anyway, so it must not feed back into the decision that set it.
    """
    width, height = widget.winfo_reqwidth(), widget.winfo_reqheight()
    added = getattr(widget, "_uc_round_add", (0, 0))
    return max(width - 2 * added[0], 1), max(height - 2 * added[1], 1)


def _round_pad_floor(widget, style):
    """The minimum padding a rounded text widget needs, as (x, y) pixels.

    A mask is an opaque square of side r sitting on each corner, so text has to
    stay out of those squares: padding of r on either axis clears the corner, and
    padding of r on both clears all four. That is the whole rule, minimum padding
    = the radius.

    rounded-full is the exception, because its radius is half the widget's own
    height and raising the vertical padding would raise the radius with it. So it
    keeps the vertical padding you set and widens the horizontal one to the
    radius instead, which clears the two ends of the pill and leaves the pill the
    shape you asked for.
    """
    if not ROUND_PADDING or not style.get("rounded"):
        return 0, 0
    if _round_inside(widget) or not _has_text(widget):
        return 0, 0
    radius = style["rounded"]
    if radius < _FULL_RADIUS:
        return int(radius), int(radius)
    padx, pady = _pad_of(widget, style, "x"), _pad_of(widget, style, "y")
    _, content = _content_size(widget)
    # The ends are half the height, and a stretched widget is taller than its
    # request, so take whichever height is larger. Padding never changes it.
    height = max(widget.winfo_height(), content + 2 * pady)
    pill = height // 2
    return max(pill, padx), pady


def _pad_of(widget, style, axis):
    """The padding on one axis that the caller asked for, not what we added."""
    key = "pad" + axis
    if key in style:
        return int(style[key])
    added = getattr(widget, "_uc_round_add", (0, 0))[0 if axis == "x" else 1]
    return max(_pixels(widget, key) - added, 0)


def _pad_for_round(widget, style):
    """Copy of style with padding raised to the corner radius, never lowered."""
    floor_x, floor_y = _round_pad_floor(widget, style)
    added = getattr(widget, "_uc_round_add", (0, 0))
    if not floor_x and not floor_y:
        widget._uc_round_pad = (0, 0)
        if not any(added):
            return style
        # rounded-* has gone: put back the padding the caller asked for
        style = dict(style)
        base = (_pad_of(widget, style, "x"), _pad_of(widget, style, "y"))
        widget._uc_round_add = (0, 0)
        style.setdefault("padx", base[0])
        style.setdefault("pady", base[1])
        return style
    base = (_pad_of(widget, style, "x"), _pad_of(widget, style, "y"))
    target = (max(base[0], floor_x), max(base[1], floor_y))
    widget._uc_round_pad = (floor_x, floor_y)
    widget._uc_round_add = (target[0] - base[0], target[1] - base[1])
    if target == base:
        return style
    style = dict(style)
    style["padx"], style["pady"] = target
    return style


def _corner_image(radius, thickness, fill, under, border, corner):
    """One corner mask as an image, drawn four times larger and scaled down."""
    scale = 4
    size = radius * scale
    image = _Image.new("RGB", (size, size), under)
    draw = _ImageDraw.Draw(image)
    # The widget's corner sits at the far corner of this square, so the arc is a
    # quarter of a circle centred there: border ring first, then the fill inside it.
    draw.ellipse([0, 0, 2 * size, 2 * size], fill=border if thickness else fill)
    inner = (radius - thickness) * scale
    if inner > 0:
        draw.ellipse([size - inner, size - inner, size + inner, size + inner], fill=fill)
    image = image.resize((radius, radius), _DOWNSCALE)
    if corner == "ne":
        image = image.transpose(_Image.FLIP_LEFT_RIGHT)
    elif corner == "sw":
        image = image.transpose(_Image.FLIP_TOP_BOTTOM)
    elif corner == "se":
        image = image.transpose(_Image.ROTATE_180)
    return image


def _corner_photo(widget, radius, thickness, fill, under, border, corner):
    """The Tk image for one corner mask, cached by everything it depends on."""
    # A Tk image belongs to one interpreter, so that is part of the key too
    key = (id(widget.tk), radius, thickness, fill, under, border, corner)
    photo = _ROUND_CACHE.get(key)
    if photo is not None:
        return photo
    photo = _ImageTk.PhotoImage(
        _corner_image(radius, thickness, fill, under, border, corner), master=widget)
    if len(_ROUND_CACHE) >= _ROUND_CACHE_LIMIT:
        _ROUND_CACHE.clear()
    _ROUND_CACHE[key] = photo
    return photo


def _corner_items(canvas, radius, thickness, fill, under, border, corner):
    """The same mask without Pillow: two filled polygons, hard edges."""
    canvas.delete("uc_round")
    flip_x = corner in ("ne", "se")
    flip_y = corner in ("sw", "se")

    def point(x, y):
        return (radius - x if flip_x else x, radius - y if flip_y else y)

    # The area outside the arc: from the widget corner, along the top edge to the
    # arc, around the arc, and back along the side edge.
    steps = max(8, radius // 2)
    outside = [point(0, 0), point(radius, 0)]
    for step in range(steps + 1):
        angle = (math.pi / 2) * step / steps
        outside.append(point(radius - radius * math.sin(angle),
                             radius - radius * math.cos(angle)))
    outside.append(point(0, radius))
    canvas.create_polygon(outside, fill=under, outline=under, tags="uc_round")
    if thickness:
        # The border ring as a filled band from radius r down to r-thickness, not a
        # stroked line: a 1px stroke has to pick a pixel row, which leaves a step
        # where the arc meets the straight run, and a Canvas arc item leaves gaps
        # where it runs nearly flat. Filling the band puts the outer edge exactly on
        # the widget edge, the same place the image path puts it.
        steps = max(16, radius * 3)
        inset = max(radius - thickness, 0)
        outer, inner = [], []
        for step in range(steps + 1):
            angle = (math.pi / 2) * step / steps
            outer.append(point(radius - radius * math.sin(angle),
                               radius - radius * math.cos(angle)))
            inner.append(point(radius - inset * math.sin(angle),
                               radius - inset * math.cos(angle)))
        # No outline: Tk would draw one pixel outside the band as well as inside,
        # which comes out three times the weight of the straight run.
        canvas.create_polygon(outer + inner[::-1], fill=border, outline="",
                              tags="uc_round")


def _hover_enter(widget):
    actions = getattr(widget, "_uc_hover", None)
    if actions:
        actions[0]()


def _hover_leave(widget):
    actions = getattr(widget, "_uc_hover", None)
    if not actions:
        return
    # A corner mask sits on top of the widget, so stepping onto one sends the
    # widget a Leave while the pointer is still inside it. Only a real exit counts.
    if getattr(widget, "_uc_round", None) and _pointer_inside(widget):
        return
    actions[1]()


def _pointer_inside(widget):
    try:
        x, y = widget.winfo_pointerxy()
        left, top = widget.winfo_rootx(), widget.winfo_rooty()
        return (left <= x < left + widget.winfo_width()
                and top <= y < top + widget.winfo_height())
    except tk.TclError:
        return False


# States: hover while the pointer is over the widget, focus while it holds the
# keyboard. A state class changes the look and nothing else, and the two stack:
# a focused button that is hovered shows the focus colours with the hover ones
# on top of them, so hover is applied last.
_LIVE_STATES = ("focus", "hover")


def _states_on(widget):
    return getattr(widget, "_uc_on", ())


def _state_style(widget):
    """The resolved style with every state that is on right now folded in."""
    style = getattr(widget, "_uc_resolved", None) or {}
    merged = _merge(style, {})
    states = style.get("states") or {}
    for name in _LIVE_STATES:
        if name in _states_on(widget):
            merged.update(states.get(name) or {})
    return merged, states


def _state_tag(widget):
    """A short tag naming the states that are on: '', 'h', 'f' or 'hf'."""
    return "".join(name[0] for name in _LIVE_STATES if name in _states_on(widget))


def _set_state(widget, name, on):
    """Turn one state on or off and paint the widget as it looks now."""
    active = set(_states_on(widget))
    if on == (name in active):
        return
    if on:
        active.add(name)
    else:
        active.discard(name)
    widget._uc_on = active
    _show_state(widget)


def _show_state(widget):
    """Paint the widget as its base style plus the states that are on."""
    style, states = _state_style(widget)
    if not style:
        return
    if isinstance(widget, ttk.Widget):
        widget.configure(style=_ttk_style(widget, style, variant=_state_tag(widget),
                                          states=states))
    else:
        _tk_configure(widget, style)
    _apply_round(widget, style)


def _bind_states(widget, style):
    """Bind hover and focus where the style has them, drop them where it has not."""
    states = style.get("states") or {}
    if states.get("hover"):
        _bind_hover(widget,
                    lambda: _set_state(widget, "hover", True),
                    lambda: _set_state(widget, "hover", False))
    else:
        _clear_hover(widget)
    if states.get("focus"):
        _bind_focus(widget,
                    lambda: _set_state(widget, "focus", True),
                    lambda: _set_state(widget, "focus", False))
    else:
        _clear_focus(widget)


# Tk sends FocusIn to a widget's parents as well as to the widget itself, so the
# widget that really holds the keyboard is the one to ask.
def _has_focus(widget):
    try:
        return widget.focus_get() is widget
    except (tk.TclError, KeyError):
        return False


def _focus_enter(widget):
    actions = getattr(widget, "_uc_focus", None)
    if actions and _has_focus(widget):
        actions[0]()


def _focus_leave(widget):
    actions = getattr(widget, "_uc_focus", None)
    if actions and not _has_focus(widget):
        actions[1]()


def _bind_focus(widget, on_enter, on_leave):
    widget._uc_focus = (on_enter, on_leave)
    old = getattr(widget, "_uc_focus_ids", ())
    if old:
        widget.unbind("<FocusIn>", old[0])
        widget.unbind("<FocusOut>", old[1])
    enter_id = widget.bind("<FocusIn>", lambda _e: _focus_enter(widget), add="+")
    leave_id = widget.bind("<FocusOut>", lambda _e: _focus_leave(widget), add="+")
    widget._uc_focus_ids = (enter_id, leave_id)


def _clear_focus(widget):
    widget._uc_focus = None
    old = getattr(widget, "_uc_focus_ids", ())
    if old:
        widget.unbind("<FocusIn>", old[0])
        widget.unbind("<FocusOut>", old[1])
        widget._uc_focus_ids = ()


def _forward_click(widget, event, sequence):
    """A click on a corner belongs to the widget underneath it."""
    if event is None:
        return
    try:
        widget.event_generate(sequence,
                              x=event.x_root - widget.winfo_rootx(),
                              y=event.y_root - widget.winfo_rooty())
    except tk.TclError:
        pass


def _bind_overlay(widget, canvas):
    # A destroyed mask can be handed an event-less callback, so every handler
    # takes the event as optional rather than raising inside Tk's callback.
    canvas.bind("<Enter>", lambda _event=None: _hover_enter(widget), add="+")
    canvas.bind("<Leave>", lambda _event=None: _hover_leave(widget), add="+")
    for sequence in ("<Button-1>", "<ButtonRelease-1>"):
        canvas.bind(sequence,
                    lambda event=None, seq=sequence: _forward_click(widget, event, seq),
                    add="+")


def _raise_overlay(canvas):
    """Canvas.lift raises a tag, not the window, so ask Tk directly."""
    try:
        tk.Misc.tkraise(canvas)
    except tk.TclError:
        pass


def _make_overlays(widget, fill):
    inside = _round_inside(widget)
    master = widget if inside else widget.master
    corners = {}
    for corner, (anchor, relx, rely) in _CORNERS.items():
        canvas = tk.Canvas(master, width=1, height=1, bd=0, bg=fill,
                           highlightthickness=0, takefocus=0)
        canvas._uc_round_overlay = True
        if inside:
            canvas.place(relx=relx, rely=rely, anchor=anchor, width=1, height=1,
                         bordermode="outside")
            tk.Misc.lower(canvas)
        else:
            canvas.place(in_=widget, relx=relx, rely=rely, anchor=anchor,
                         width=1, height=1, bordermode="outside")
        _bind_overlay(widget, canvas)
        corners[corner] = canvas
    # A border's straight runs sit between the arcs, which only cover r of each side
    edges = {}
    for edge in _EDGES:
        canvas = tk.Canvas(master, width=1, height=1, bd=0, bg=fill,
                           highlightthickness=0, takefocus=0)
        canvas._uc_round_overlay = True
        _bind_overlay(widget, canvas)
        edges[edge] = canvas
    return {"corners": corners, "edges": edges, "radius": None, "inside": inside}


def _place_edges(widget, state, size, thickness, border):
    """The straight runs of the border, from one corner arc to the next.

    Placed with relative width and a negative offset rather than a measured size, so
    a run follows the widget through a resize without being re-measured.
    """
    edges = state.get("edges") or {}
    inside = state.get("inside")
    if thickness <= 0:
        for canvas in edges.values():
            try:
                canvas.place_forget()
            except tk.TclError:
                pass
        return
    places = {
        "top": {"relx": 0.0, "rely": 0.0, "anchor": "nw", "x": size, "y": 0,
                "relwidth": 1.0, "width": -2 * size, "height": thickness},
        "bottom": {"relx": 0.0, "rely": 1.0, "anchor": "sw", "x": size, "y": 0,
                   "relwidth": 1.0, "width": -2 * size, "height": thickness},
        "left": {"relx": 0.0, "rely": 0.0, "anchor": "nw", "x": 0, "y": size,
                 "width": thickness, "relheight": 1.0, "height": -2 * size},
        "right": {"relx": 1.0, "rely": 0.0, "anchor": "ne", "x": 0, "y": size,
                  "width": thickness, "relheight": 1.0, "height": -2 * size},
    }
    for edge, canvas in edges.items():
        canvas.configure(bg=border)
        options = dict(places[edge], bordermode="outside")
        try:
            if inside:
                canvas.place(**options)
                tk.Misc.lower(canvas)
            else:
                canvas.place(in_=widget, **options)
                _raise_overlay(canvas)
        except tk.TclError:
            pass


def _bind_round(widget):
    if getattr(widget, "_uc_round_bound", False):
        return
    widget._uc_round_bound = True
    widget.bind("<Configure>", lambda event: _on_round_configure(widget, event), add="+")
    widget.bind("<Destroy>", lambda event: _on_round_destroy(widget, event), add="+")


def _on_round_configure(widget, event):
    if event.widget is not widget or not getattr(widget, "_uc_round", None):
        return
    pending = getattr(widget, "_uc_round_after", None)
    if pending:
        try:
            widget.after_cancel(pending)
        except tk.TclError:
            pass
    widget._uc_round_after = widget.after(RESIZE_DEBOUNCE_MS,
                                          lambda: _refresh_round(widget))


def _refresh_round(widget):
    """Settle the masks once the widget has a real size.

    Called from the debounced <Configure> on the widget. It re-places them every time
    rather than only when the radius changed: a widget styled before it was laid out
    gets its size here, and its masks were placed against a one-pixel box until now.
    """
    widget._uc_round_after = None
    style = getattr(widget, "_uc_resolved", None)
    if style is None:
        return
    try:
        base = getattr(widget, "_uc_pad_base", None)
        if base is not None:
            # The padding floor moves with the widget, so a resize can need more
            floor = _round_pad_floor(widget, base)
            if floor != getattr(widget, "_uc_round_pad", (0, 0)):
                _apply_style(widget, base)
                return
        _apply_round(widget, style)
    except tk.TclError:
        pass


def _on_round_destroy(widget, event):
    if event.widget is not widget:
        return
    pending = getattr(widget, "_uc_round_after", None)
    if pending:
        try:
            widget.after_cancel(pending)
        except tk.TclError:
            pass
        widget._uc_round_after = None
    _clear_round(widget)


def _clear_round(widget):
    state = getattr(widget, "_uc_round", None)
    if not state:
        return
    widget._uc_round = None
    for canvas in list(state["corners"].values()) + list(state.get("edges", {}).values()):
        try:
            canvas.destroy()
        except tk.TclError:
            pass
    state["corners"] = {}
    state["edges"] = {}


def _apply_round(widget, style):
    radius = style.get("rounded") or 0
    fill = _widget_fill(widget, style)
    if not radius or not fill or not _round_supported(widget):
        _clear_round(widget)
        return
    if ROUND_BACKEND == "canvas-no-imagetk":
        _warn_missing_imagetk()
    under = _behind(widget)
    if not under:
        _clear_round(widget)
        return
    thickness = style.get("border_width") or 0
    border = style.get("border_color")
    if not _paintable(border):
        thickness, border = 0, fill
    else:
        border = _rgb(widget, border)
    state = getattr(widget, "_uc_round", None)
    if state is None:
        state = _make_overlays(widget, fill)
        widget._uc_round = state
        _bind_round(widget)
    size = _radius_for(widget, radius)
    if size <= 1:
        return  # nothing to draw until the widget has a size; <Configure> comes
    thickness = min(thickness, size)
    for corner, canvas in state["corners"].items():
        canvas.configure(bg=fill)
        canvas.place_configure(width=size, height=size)
        if ROUND_BACKEND == "image":
            try:
                photo = _corner_photo(widget, size, thickness, fill, under, border,
                                      corner)
                canvas.delete("uc_round")
                canvas.create_image(0, 0, anchor="nw", image=photo, tags="uc_round")
                canvas._uc_photo = photo
            except (tk.TclError, RuntimeError, ValueError):
                # An image Tk or Pillow will not take is not a reason to break the
                # app: draw the corner with Canvas items instead
                _corner_items(canvas, size, thickness, fill, under, border, corner)
        else:
            _corner_items(canvas, size, thickness, fill, under, border, corner)
        if state.get("inside"):
            tk.Misc.lower(canvas)
        else:
            _raise_overlay(canvas)
    _place_edges(widget, state, size, thickness, border)
    state.update({"radius": size, "fill": fill, "under": under,
                  "thickness": thickness, "border": border})


def _apply_style(widget, style, reset=False):
    widget._uc_pad_base = style
    _bind_geometry(widget)
    style = _pad_for_round(widget, style)
    if isinstance(widget, ttk.Widget):
        _apply_ttk(widget, style, reset)
    else:
        _apply_tk(widget, style, reset)
    widget._uc_resolved = style
    if style.get("truncate"):
        _bind_truncate(widget)
    _apply_flex(widget, style)
    _apply_grid(widget, style)
    _apply_spacing(widget, style)
    _apply_round(widget, style)
    if _states_on(widget):
        # A state that was on when the classes changed is painted again
        _show_state(widget)


# --- where a widget was styled ----------------------------------------------
#
# An audit that says "a label reading Monthly report" is not enough for someone who
# cannot see the window: the next step is the line in their own file that put the
# class string on the widget, so they can go and change it. apply() records the
# caller's file and line the first time a widget is styled, and the audit reads it
# back. A widget this library styles itself, as the demo does, reports the nearest
# line in the caller's own file: the line that asked for the window.

# This library's own file, and the standard library's directory: a frame in either
# is not the caller's line, so the walk past it goes on
_THIS_FILE = os.path.normcase(os.path.abspath(__file__))
_STDLIB_DIR = os.path.normcase(os.path.dirname(os.path.abspath(os.__file__)))


def _inside_library(filename):
    """True for a frame in this file or in the standard library."""
    path = os.path.normcase(os.path.abspath(filename))
    return path == _THIS_FILE or path.startswith(_STDLIB_DIR + os.sep)


def _call_site(depth=1):
    """The first frame outside this library and the standard library, as (file, line).

    Walking the frames costs a couple of microseconds and nothing else: no source is
    read, and no traceback is built. See the note in apply() for the measurement.
    """
    frame = sys._getframe(depth)
    while frame is not None:
        filename = frame.f_code.co_filename
        if not _inside_library(filename):
            return filename, frame.f_lineno
        frame = frame.f_back
    return None


# On by default: the walk is cheap and the location is what makes a finding usable
_CAPTURE_SITES = True


def capture_sites(on=None):
    """Turn recording where each widget was styled on or off, and report which it is.

    With no argument it says whether the recording is on. On, which is the default,
    every widget styled from now on remembers the file and line of the apply() call,
    and audit() reports it; off, nothing is recorded and no location is reported.
    Turning it on again records from that point, so widgets styled while it was off
    have no location.
    """
    global _CAPTURE_SITES
    if on is not None:
        _CAPTURE_SITES = bool(on)
    return _CAPTURE_SITES


def _site_of(widget):
    """Where a widget was styled, as (file, line), or None when it is not known.

    It rides on the widget itself rather than in a table keyed by widget: an
    attribute costs one dictionary store, where a WeakKeyDictionary costs a weak
    reference and its callback on every styled widget in the application.
    """
    return getattr(widget, "_uc_site", None)


def _short_path(filename):
    """A path as an editor would open it: relative to here when that is shorter."""
    try:
        path = os.path.relpath(filename)
    except (ValueError, OSError):
        path = filename
    if path.startswith(".."):
        path = os.path.basename(filename)
    return path


def _site_words(site):
    """'app.py line 42': the file as an editor would open it, and the line."""
    return "%s line %d" % (_short_path(site[0]), site[1])


def apply(widget, classes="", **overrides):
    """Style a widget from a class string and return the resolved style.

    A second call adds to the first: a class the new string names overrides the one
    before it, and a class the new string does not mention keeps what it had. Only
    an empty class string takes anything away, and a breakpoint that stops applying
    still drops its own classes.

    The first time a widget is styled, the caller's file and line are recorded, so
    audit() can point at the line that put the class string on it. That is a walk of
    one or two frames and a tuple on the widget, not a traceback: measured at about
    5 microseconds per styled widget, against 65 for a bare apply() on a virtual
    display, so a 200 widget window pays about a millisecond once and nothing after
    that. uc.capture_sites(False) turns it off for an application that would rather
    not pay it; audit() then reports no location.
    """
    if _CAPTURE_SITES and getattr(widget, "_uc_site", None) is None:
        site = _call_site()
        if site is not None:
            widget._uc_site = site
    parsed = parse(classes)
    record = getattr(widget, "_uc_record", None)
    if record is None:
        record = {"classes": "", "style": {}, "active": None}
        widget._uc_record = record
    if parsed or overrides:
        record["style"] = _absorb(record["style"], parsed)
        record["classes"] = " ".join(part for part in (record["classes"], classes)
                                     if part)
    else:
        # an empty class string with no overrides is how a widget is cleared
        record["style"] = {}
        record["classes"] = ""
    style = record["style"]
    if overrides:
        states = style.get("states")
        style = _merge(style, overrides)
        if states:
            style["states"] = states
        record["style"] = style
    _STYLED[widget] = record
    _bind_resize(widget)
    resolved = _resolve(style, _window_width(widget))
    record["active"] = resolved.get("breakpoint")
    # What is left in the style is what the widget should look like, so anything a
    # breakpoint has just dropped goes back to the value it had before tkwind
    _apply_style(widget, resolved, reset=True)
    if record["style"].get("describe"):
        _mark(widget)
    else:
        _MARKED.discard(widget)
    _bind_keys(widget)
    return resolved


# --- describe: what a widget looks like, in words ---------------------------
#
# A blind developer should be able to hear a screen. describe() turns the style a
# widget is carrying into sentences: a colour is named and then described, a size
# carries its unit, and every state says what changes in it. It never reads a hex
# code out on its own.

# The theme's colour families, in words
_FAMILY_WORDS = {
    "slate": "grey-blue", "gray": "grey", "zinc": "cool grey", "neutral": "grey",
    "stone": "warm grey", "red": "red", "orange": "orange", "amber": "amber",
    "yellow": "yellow", "lime": "lime green", "green": "green",
    "emerald": "emerald green", "teal": "teal", "cyan": "cyan", "sky": "sky blue",
    "blue": "blue", "indigo": "indigo", "violet": "violet", "purple": "purple",
    "fuchsia": "fuchsia", "pink": "pink", "rose": "rose",
}

# How light a shade of a family is, in words
_SHADE_WORDS = {
    50: "very light", 100: "very light", 200: "light", 300: "light",
    400: "medium", 500: "mid", 600: "deep", 700: "dark", 800: "very dark",
    900: "very dark", 950: "near-black",
}

# Hues by degree, for a colour that is not one of the theme's
_HUE_WORDS = (
    (15, "red"), (40, "orange"), (65, "yellow"), (95, "lime green"),
    (150, "green"), (175, "teal"), (195, "cyan"), (220, "sky blue"),
    (265, "blue"), (290, "indigo"), (320, "violet"), (345, "magenta"),
    (361, "red"),
)

# Tk cursor names, in words
_CURSOR_WORDS = {
    "hand2": "a hand", "arrow": "an arrow", "xterm": "a text bar",
    "watch": "a watch", "fleur": "a four-way arrow", "crosshair": "a crosshair",
    "X_cursor": "a cross", "question_arrow": "a question mark", "none": "nothing",
}

# What a widget is called out loud
_WIDGET_WORDS = {
    "Button": "button", "Label": "label", "Frame": "frame", "Canvas": "canvas",
    "Entry": "text field", "Text": "text box", "Listbox": "list",
    "Toplevel": "window", "Checkbutton": "checkbox", "Radiobutton": "radio button",
    "Menubutton": "menu button", "Scale": "slider", "Scrollbar": "scrollbar",
    "Spinbox": "spin box", "Message": "text block",
    "TButton": "button", "TLabel": "label", "TFrame": "frame", "TEntry": "text field",
    "TCombobox": "drop-down list", "TNotebook": "tabbed panel",
    "TTreeview": "tree view", "TProgressbar": "progress bar", "TScale": "slider",
    "TCheckbutton": "checkbox", "TRadiobutton": "radio button",
    "TScrollbar": "scrollbar", "TSpinbox": "spin box", "TLabelFrame": "group box",
    "TPanedwindow": "split panel", "TSeparator": "divider",
}

# The four sides of a box, in the order the padding and margin classes set them
_SIDE_NAMES = ("top", "right", "bottom", "left")

_ALIGN_WORDS = {"w": "on the left", "center": "in the middle", "e": "on the right"}

_JUSTIFY_WORDS = {
    "start": "packed to the start", "center": "centred", "end": "packed to the end",
    "between": "spread out to the edges",
}

# How each state is announced, and what its classes change
_STATE_OPENERS = {
    "hover": "When the pointer is over it",
    "focus": "When it has keyboard focus",
    "disabled": "When it is disabled",
}

_COLOUR_INDEX = None


def _colour_index():
    """Every colour in the theme, keyed by hex, as (name, words)."""
    global _COLOUR_INDEX
    if _COLOUR_INDEX is None:
        index = {}
        for family, value in THEME["colors"].items():
            if isinstance(value, dict):
                for shade, hexv in value.items():
                    words = "%s %s" % (_SHADE_WORDS.get(shade, "mid"),
                                       _FAMILY_WORDS.get(family, family))
                    index.setdefault(hexv.lower(), ("%s-%s" % (family, shade), words))
            elif isinstance(value, str) and value.startswith("#"):
                index.setdefault(value.lower(), (family, family))
        _COLOUR_INDEX = index
    return _COLOUR_INDEX


def _join(pieces):
    """'a', 'a and b', 'a, b and c'."""
    pieces = [piece for piece in pieces if piece]
    if len(pieces) < 2:
        return pieces[0] if pieces else ""
    return ", ".join(pieces[:-1]) + " and " + pieces[-1]


def _article(words):
    return ("an " if words[:1].lower() in "aeiou" else "a ") + words


def _lightness_words(lightness):
    if lightness < 0.25:
        return "very dark"
    if lightness < 0.42:
        return "dark"
    if lightness < 0.58:
        return "mid"
    if lightness < 0.72:
        return "light"
    if lightness < 0.88:
        return "very light"
    return "pale"


def _words_for_hex(hexv):
    """Words for any #rrggbb: 'mid grey-blue', 'bright blue', 'dark grey'."""
    try:
        red, green, blue = (int(hexv[start:start + 2], 16) / 255
                            for start in (1, 3, 5))
    except (ValueError, TypeError):
        return ""
    hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    if lightness < 0.07:
        return "near-black"
    if lightness > 0.96:
        return "near-white"
    shade = _lightness_words(lightness)
    if saturation < 0.08:
        return shade + " grey"
    word = next(name for limit, name in _HUE_WORDS if hue * 360 <= limit)
    if saturation > 0.8 and 0.35 < lightness < 0.7:
        return "bright " + word
    if saturation < 0.3:
        word = "muted " + word
    return shade + " " + word


def _colour_phrase(widget, colour):
    """A colour as a name and then as words: 'slate-500, a mid grey-blue'."""
    if not colour:
        return ""
    text = str(colour)
    if text == "transparent":
        return "transparent, so whatever is behind it shows through"
    hexv = str(_rgb(widget, text) if widget is not None else text).lower()
    name, words = _colour_index().get(hexv, (None, None))
    if name is None:
        if not hexv.startswith("#"):
            return text
        name, words = hexv, _words_for_hex(hexv)
    if not words or words == name:
        return name
    if not words.startswith(("a ", "an ")):
        words = _article(words)
    return "%s, %s" % (name, words)


def _side_phrase(sides):
    """'on all sides', 'on the left and right', 'above and below', 'on the top'."""
    sides = set(sides)
    if sides == set(_SIDE_NAMES):
        return "on all sides"
    if sides == {"left", "right"}:
        return "on the left and right"
    if sides == {"top", "bottom"}:
        return "above and below"
    if len(sides) == 1:
        side = sides.pop()
        return {"top": "above", "bottom": "below"}.get(side, "on the " + side)
    named = [side for side in _SIDE_NAMES if side in sides]
    return "on the " + _join(named)


def _widget_words(widget):
    """'ttk button', 'label', 'frame'."""
    name = widget.winfo_class()
    word = _WIDGET_WORDS.get(name, name.lower())
    return "ttk " + word if isinstance(widget, ttk.Widget) else word


def _identity_words(widget):
    """'A ttk button reading "Save changes"', with no full stop of its own."""
    words = _widget_words(widget)
    shown = _shown_text(widget)
    if not shown:
        return "A " + words
    return "A %s %s" % (words, shown)


def _identity(widget):
    """'A ttk button reading "Save changes".'"""
    sentence = _identity_words(widget)
    # a quote closes on the text's own full stop, so only add one when it is open
    return sentence if sentence.endswith(('"', ".")) else sentence + "."


def _size_sentence(widget):
    try:
        width, height = widget.winfo_width(), widget.winfo_height()
    except tk.TclError:
        return None
    if width <= 1 or height <= 1:
        return None
    return "It is %s." % _pixel_words(width, height)


def _background_sentence(widget, style):
    colour = style.get("bg")
    if colour == "transparent":
        return "No background of its own, so whatever is behind it shows through."
    if _paintable(colour):
        return "Background %s." % _colour_phrase(widget, colour)
    return None


def _text_colour_sentence(widget, style):
    if _paintable(style.get("fg")):
        return "Text %s." % _colour_phrase(widget, style["fg"])
    return None


def _font_sentence(style):
    size = style.get("font_size")
    family = style.get("font_family")
    extras = []
    if style.get("font_weight") == "bold":
        extras.append("bold")
    if style.get("font_slant") == "italic":
        extras.append("in italics")
    if style.get("underline"):
        extras.append("underlined")
    if style.get("overstrike"):
        extras.append("struck through")
    if not size and not family and not extras:
        return None
    if size:
        head = "Text at %d pixels" % int(size)
        if family:
            head = "Text in %s at %d pixels" % (family, int(size))
    elif family:
        head = "Text in " + family
    else:
        head = "The text is"
    if not extras:
        return head + "."
    return head + (", " if size or family else " ") + _join(extras) + "."


def _align_sentence(style):
    align = style.get("align_x")
    if not align:
        return None
    return "Text lined up %s." % _ALIGN_WORDS.get(align, align)


def _padding_sentence(style):
    padx = int(style.get("padx") or 0)
    pady = int(style.get("pady") or 0)
    if not padx and not pady:
        if "padx" in style or "pady" in style:
            return "No padding."
        return None
    if padx == pady:
        return "%d pixels of padding %s." % (padx, _side_phrase(_SIDE_NAMES))
    pieces = []
    if padx:
        pieces.append("%d pixels on the left and right" % padx)
    if pady:
        pieces.append("%d pixels above and below" % pady)
    return "Padding of %s." % _join(pieces)


def _margin_sentence(style):
    given = [(side, style.get("m" + side[0])) for side in _SIDE_NAMES]
    given = [(side, value) for side, value in given if value]
    if not given:
        return None
    pieces = []
    numbers = {}
    for side, value in given:
        if value != "auto":
            numbers.setdefault(int(value), []).append(side)
    for value, sides in numbers.items():
        pieces.append("a margin of %d pixels %s" % (value, _side_phrase(sides)))
    auto = [side for side, value in given if value == "auto"]
    if auto:
        pieces.append("an automatic margin %s centres it" % _side_phrase(auto))
    sentence = _join(pieces)
    return sentence[:1].upper() + sentence[1:] + "."


def _border_sentence(widget, style):
    width = style.get("border_width")
    if not width:
        return None
    sentence = "A %d pixel border" % int(width)
    if _paintable(style.get("border_color")):
        sentence += " in " + _colour_phrase(widget, style["border_color"])
    relief = style.get("relief")
    if relief in ("raised", "sunken", "groove", "ridge"):
        sentence += ", drawn as a %s edge" % relief
    return sentence + "."


def _corner_sentence(style):
    radius = style.get("rounded")
    if radius is None:
        return None
    if radius >= _FULL_RADIUS:
        return "Fully rounded ends, so it is a pill shape."
    if not radius:
        return "Square corners."
    return "Rounded corners, %d pixel radius." % int(radius)


def _ring_sentence(widget, style):
    width = style.get("ring_width")
    if width is None:
        return None
    if not width:
        return "No ring."
    if widget is not None and isinstance(widget, ttk.Widget):
        return ("A %d pixel ring was asked for, but a ttk widget draws no ring."
                % int(width))
    colour = style.get("ring_color") or THEME["ring_default"]
    return "A %d pixel ring in %s, just outside the edge." % (
        int(width), _colour_phrase(widget, colour))


def _cursor_sentence(style):
    cursor = style.get("cursor")
    if not cursor:
        return None
    return "The pointer turns into %s over it." % _CURSOR_WORDS.get(cursor, cursor)


def _truncate_sentence(widget, style):
    if not style.get("truncate"):
        return None
    if widget is not None and not _has_text(widget):
        return None
    return "Text that does not fit is shortened and ends in three dots."


def _fill_sentence(style):
    pieces = []
    if style.get("w_full"):
        pieces.append("the width of its parent")
    if style.get("h_full"):
        pieces.append("the height of its parent")
    if not pieces:
        return None
    return "It fills %s." % _join(pieces)


def _flex_sentence(style):
    if not style.get("flex"):
        return None
    direction = "column" if style.get("flex_dir") == "col" else "row"
    pieces = []
    if style.get("justify"):
        pieces.append(_JUSTIFY_WORDS.get(style["justify"], style["justify"]))
    sentence = "Its children sit in a %s" % direction
    if pieces:
        sentence += ", " + _join(pieces)
    if style.get("gap"):
        sentence += ", with %d pixels between them" % int(style["gap"])
    if style.get("wrap"):
        sentence += ", and they wrap onto a new line when the row runs out of room"
    return sentence + "."


def _state_changes(widget, key, value):
    """What one key of a state's rule changes, in words."""
    if key in ("bg", "fg", "border_color", "ring_color"):
        label = {"bg": "the background", "fg": "the text colour",
                 "border_color": "the border colour",
                 "ring_color": "the ring colour"}[key]
        return "%s becomes %s" % (label, _colour_phrase(widget, value))
    if key in ("border_width", "ring_width"):
        label = "border" if key == "border_width" else "ring"
        if not value:
            return "the %s goes" % label
        return "the %s becomes %d pixels wide" % (label, int(value))
    if key == "rounded":
        if value >= _FULL_RADIUS:
            return "the ends become fully rounded"
        if not value:
            return "the corners become square"
        return "the corners become rounded to %d pixels" % int(value)
    if key == "font_weight":
        return "the text becomes %s" % value
    if key == "font_size":
        return "the text becomes %d pixels" % int(value)
    if key in ("padx", "pady"):
        axis = "on the left and right" if key == "padx" else "above and below"
        return "the padding %s becomes %d pixels" % (axis, int(value))
    if key == "cursor":
        return "the pointer becomes " + _CURSOR_WORDS.get(value, value)
    if key == "align_x":
        return "the text lines up " + _ALIGN_WORDS.get(value, value)
    if key == "underline":
        return ("the text becomes underlined" if value
                else "the text stops being underlined")
    if key == "relief":
        return "the edge becomes %s" % value
    return "%s becomes %s" % (str(key).replace("_", " "), value)


def _state_sentence(widget, style, name, ttk_widget):
    rule = (style.get("states") or {}).get(name)
    if not rule:
        return None
    changes = [_state_changes(widget, key, value) for key, value in rule.items()
               if key != "unknown"]
    if not changes:
        return None
    sentence = "%s, %s." % (_STATE_OPENERS.get(name, "When it is " + name),
                            _join(changes))
    if name == "disabled" and not ttk_widget:
        sentence += " Only ttk widgets show that one."
    return sentence


def _describe_parts(widget, style):
    """Every sentence that describes one style, in the order a person reads it."""
    ttk_widget = widget is not None and isinstance(widget, ttk.Widget)
    sentences = [
        _background_sentence(widget, style),
        _text_colour_sentence(widget, style),
        _font_sentence(style),
        _align_sentence(style),
        _padding_sentence(style),
        _margin_sentence(style),
        _border_sentence(widget, style),
        _corner_sentence(style),
        _ring_sentence(widget, style),
        _cursor_sentence(style),
        _truncate_sentence(widget, style),
        _fill_sentence(style),
        _flex_sentence(style),
    ]
    for name in ("hover", "focus", "disabled"):
        sentences.append(_state_sentence(widget, style, name, ttk_widget))
    return [sentence for sentence in sentences if sentence]


def describe(widget, lines=False):
    """Say what a styled widget looks like, in sentences.

    The sentences are written to be listened to: a colour is named and then
    described ("slate-500, a mid grey-blue"), a size carries its unit, and every
    state the widget has says what changes in it. `lines=True` returns the
    sentences as a list, one per line, which a screen reader can read straight
    down; the default is one paragraph.
    """
    parts = [_identity(widget)]
    size = _size_sentence(widget)
    if size:
        parts.append(size)
    style = getattr(widget, "_uc_resolved", None)
    if style:
        parts.extend(_describe_parts(widget, style))
    else:
        parts.append("It has no tkwind classes on it.")
    classes = (getattr(widget, "_uc_record", None) or {}).get("classes") or ""
    # the marker is not a class that paints anything, so it is not read out
    classes = " ".join(part for part in classes.split() if part != "describe")
    if classes:
        parts.append("Styled by " + classes + ".")
    return parts if lines else " ".join(parts)


def describe_classes(classes, lines=False):
    """Say what a class string would look like, without building a widget.

    Useful for checking a class string quickly, and for tests: no window is
    opened, so it works on a machine with no display.
    """
    parts = _describe_parts(None, parse(classes))
    if not parts:
        parts = ["Those classes change nothing that can be seen."]
    return parts if lines else " ".join(parts)


# --- the describe marker ---------------------------------------------------
#
# The word "describe" inside a class string marks a widget:
#
#     uc.apply(save, "bg-blue-600 fg-white describe")
#
# When the window opens, the window itself is read out and then every marked
# widget in it, so a screen can be heard without a print call in the
# application. Two keys read it again at any moment: one describes the whole
# window, the other walks it widget by widget. One call, stop_describe(), takes
# the marker off every widget and stops all of it.

# How long the window is left to settle before it is read out on opening
OPENING_DELAY_MS = 600

# What is said between the shape of the window and the detail of each widget, so
# the two phases can be told apart by ear
DETAIL_BRIDGE = "Now the details, one widget at a time."

# The whole window, the audit of it, the fixes it suggests, and the walk through it
# one widget at a time. The walk sits on J and K: they are next to each other on the
# home row, J carries the physical bump, and both are under the hand without looking.
# The three readings of the window sit together on D, A and F, so the same hand finds
# the picture, the problems and the repair. Ctrl+Tab is taken by ttk's own Notebook,
# which cycles its tabs with it, and a bare letter is never bound because it would be
# typed into an Entry and lost. NVDA only takes a key while its own modifier is held,
# so these reach the application.
DESCRIBE_WINDOW_KEY = "Ctrl+Shift+D"
AUDIT_WINDOW_KEY = "Ctrl+Shift+A"
FIX_WINDOW_KEY = "Ctrl+Shift+F"
WALK_FORWARD_KEY = "Ctrl+Shift+J"
WALK_BACK_KEY = "Ctrl+Shift+K"

# The function keys keep working as a second way to walk, for anyone used to them
WALK_FORWARD_ALSO = ("F8",)
WALK_BACK_ALSO = ("Shift+F8",)

# The modifier bits of a Tk key event. Caps Lock is a bit of its own and is
# deliberately not looked at: it is the NVDA key for anyone using a screen reader
# that way, so it is on all the time.
SHIFT_STATE = 0x0001
CONTROL_STATE = 0x0004
ALT_STATE = 0x0008

# Which letter does what. The key is the lowercased keysym, because the keyboard
# reports a shifted letter in whichever case it likes: with Caps Lock on it is
# the lower one, and on this machine it is the upper one.
DESCRIBE_LETTERS = {"d": "window", "a": "audit", "f": "fix",
                   "j": "forward", "k": "back"}

# The last keypress each window ran, so a key bound both plainly and with Caps
# Lock held is still one step where a platform runs both patterns
_KEYS_LAST = weakref.WeakKeyDictionary()

# Widgets carrying the marker, weak so a destroyed widget leaves nothing behind
_MARKED = weakref.WeakSet()

# Windows that have been read out already, and the after() id waiting to read them
_DESCRIBE_PRINTED = weakref.WeakSet()
_DESCRIBE_PENDING = {}

# Windows with the marker bound to them, so stop_describe() can let them go
_DESCRIBE_ROOTS = weakref.WeakSet()

# Windows that hold a marked widget, so the whole-window keys know where they apply.
# The audit and fix keys do not need this: they answer on every window tkwind styles.
_ARMED_ROOTS = weakref.WeakSet()

# One switch for the whole process: stop_describe() turns it off for good
_DESCRIBE_ON = True

# Where each window's walk has got to: its widgets and the one it last read
_WALK = {}


def _mark(widget):
    """Mark a widget for the automatic description."""
    if not _DESCRIBE_ON:
        return
    _MARKED.add(widget)
    _arm_describe(widget)
    _bind_describe_focus(widget)


def _arm_describe(widget):
    """Arrange for this widget's window to be read out when it opens."""
    root = widget.winfo_toplevel()
    _DESCRIBE_ROOTS.add(root)
    _ARMED_ROOTS.add(root)
    _bind_describe_keys(root)
    if root in _DESCRIBE_PRINTED or root in _DESCRIBE_PENDING:
        return
    if not getattr(root, "_uc_describe_bound", False):
        root._uc_describe_bound = True
        root._uc_describe_map_id = root.bind(
            "<Map>", lambda event: _on_describe_map(root, event), add="+")
    if root.winfo_ismapped():
        # the window is already open: the map event has been and gone
        _schedule_describe(root)


def _on_describe_map(root, event):
    if event.widget is root:
        _schedule_describe(root)


def _schedule_describe(root):
    """Read the window out once it has settled, so the sizes in it are real."""
    if root in _DESCRIBE_PRINTED or root in _DESCRIBE_PENDING:
        return
    try:
        _DESCRIBE_PENDING[root] = root.after(
            OPENING_DELAY_MS, lambda: _print_marked(root))
    except tk.TclError:
        pass


def _print_marked(root):
    """Read the window out in two phases: its shape first, then each widget in full.

    Every widget in the window is read, whether or not it can take the keyboard: a
    Label never gets focus, and it still belongs in the picture. The voice is
    cancelled once, at the start, and the lines are then queued in order with
    nothing cancelled in between, so none of them is lost. Any of the describe
    keys cancels what is left of the run and does what that key says, so a big
    window cannot talk at him for minutes.
    """
    _DESCRIBE_PENDING.pop(root, None)
    if root in _DESCRIBE_PRINTED:
        return
    _DESCRIBE_PRINTED.add(root)
    _take_focus(root)
    try:
        root.update_idletasks()
    except tk.TclError:
        return
    widgets = [widget for widget in _widgets_in(root) if _alive(widget)]
    lines, spoken = _opening_lines(root, widgets)
    _read_out(lines, spoken)
    _restart_walk(root)


def _take_focus(root):
    """Give the window the keyboard, so a script started from a console is heard.

    A window launched from a terminal does not always get the keyboard: the
    terminal keeps it, and the window then sits there answering no key at all.
    Someone who cannot see cannot click the window to give it the keyboard, so a
    window that carries the marker takes it when it opens. An application without
    the marker is left alone.
    """
    try:
        root.lift()
        root.focus_force()
    except tk.TclError:
        return
    if os.name != "nt":
        return
    # Windows keeps the keyboard with the front window, and a window started from
    # a console is not it. Asking to be the front window for a moment is what
    # hands the keyboard over; the request is dropped again straight away.
    try:
        root.attributes("-topmost", True)
        root.after(200, lambda: _drop_topmost(root))
    except tk.TclError:
        pass


def _drop_topmost(root):
    """Let the window back into the ordinary stack, once it has the keyboard."""
    try:
        root.attributes("-topmost", False)
        root.focus_force()
    except tk.TclError:
        pass


def _opening_lines(window, widgets):
    """The two phases of the opening run, and the widget each line is about.

    Phase one is short: the window itself, then one line for each widget in layout
    order, so the shape of the window arrives quickly. Phase two is the full
    description of each widget, the same text the walk gives for it. `spoken` runs
    parallel to the lines: the widget each line describes, or None for a line
    about the window itself.
    """
    lines = [_window_sentence(window)]
    spoken = [None]
    for widget in widgets:
        lines.append(_overview_sentence(window, widget))
        spoken.append(widget)
    lines.append(DETAIL_BRIDGE)
    spoken.append(None)
    for widget in widgets:
        lines.append(_detail_sentence(window, widget))
        spoken.append(widget)
    return lines, spoken


def _read_out(lines, spoken=()):
    """Say these lines out loud, or print them when there is no voice to say them.

    A widget whose line has just been queued is marked as read, so the keyboard
    landing on it straight afterwards does not say the same thing again.
    """
    voice = _voice()
    if voice is None:
        for index, line in enumerate(lines):
            if index:
                print()
            print(line)
        return
    voice.cancel()
    now = time.monotonic()
    for index, line in enumerate(lines):
        widget = spoken[index] if index < len(spoken) else None
        if widget is not None:
            _SPOKEN_AT[widget] = now
        voice.speak(line)


def _widgets_in(window):
    """Every widget inside a window, in layout order, the corner masks left out."""
    try:
        children = window.winfo_children()
    except tk.TclError:
        return
    for child in children:
        if _is_overlay(child) or getattr(child, "_uc_spacer", False):
            continue
        yield child
        yield from _widgets_in(child)


def _shown_text(widget):
    """'reading "Save changes".', or "" when the widget shows no text of its own."""
    text = ""
    try:
        if "text" in widget.keys():
            text = str(widget.cget("text") or "")
        elif widget.winfo_class() in ("Entry", "TEntry"):
            text = str(widget.get() or "")
    except (tk.TclError, AttributeError):
        text = ""
    text = text.split("\n")[0].strip()
    if not text:
        return ""
    if len(text) > 60:
        text = text[:57].rstrip() + "..."
    # the quote closes on the text's own full stop when it has one
    ending = "" if text.endswith((".", "!", "?")) else "."
    return 'reading "%s"%s' % (text, ending)


def _pixel_words(width, height):
    """'480 by 320 pixels', and '480 by 1 pixel' where the height is a single pixel."""
    return "%d by %d pixel%s" % (width, height, "" if height == 1 else "s")


def _percent_words(part, whole):
    """How much of the window one side of a widget takes, in words."""
    if whole <= 0:
        return "none of"
    share = int(round(part * 100.0 / whole))
    if share <= 0:
        return "less than 1 percent of"
    return "%d percent of" % share


_POSITION_WORDS = {
    ("top", "left"): "at the top left",
    ("top", "centre"): "across the top",
    ("top", "right"): "at the top right",
    ("middle", "left"): "down the left side",
    ("middle", "centre"): "in the middle",
    ("middle", "right"): "down the right side",
    ("bottom", "left"): "at the bottom left",
    ("bottom", "centre"): "across the bottom",
    ("bottom", "right"): "at the bottom right",
}


def _position_words(window, widget):
    """Where a widget sits: top, middle or bottom, and left, centre or right."""
    win_width = max(window.winfo_width(), 1)
    win_height = max(window.winfo_height(), 1)
    try:
        left = widget.winfo_rootx() - window.winfo_rootx()
        top = widget.winfo_rooty() - window.winfo_rooty()
    except tk.TclError:
        return "somewhere in the window"
    across = left + widget.winfo_width() / 2.0
    down = top + widget.winfo_height() / 2.0
    side = ("left" if across < win_width / 3.0
            else "right" if across > win_width * 2 / 3.0 else "centre")
    band = ("top" if down < win_height / 3.0
            else "bottom" if down > win_height * 2 / 3.0 else "middle")
    return _POSITION_WORDS[(band, side)]


def _share_clause(window, widget):
    """How much of the window the widget takes, and where it sits, as a clause."""
    return "it takes %s the window's width and %s its height, %s" % (
        _percent_words(widget.winfo_width(), window.winfo_width()),
        _percent_words(widget.winfo_height(), window.winfo_height()),
        _position_words(window, widget))


def _share_sentence(window, widget):
    clause = _share_clause(window, widget)
    return clause[:1].upper() + clause[1:] + "."


def _overview_sentence(window, widget):
    """One short line for the shape of the window: what the widget is, and where."""
    words = _identity_words(widget)
    if words.endswith("."):
        words = words[:-1]
    return "%s, %s." % (words, _position_words(window, widget))


def _detail_sentence(window, widget):
    """One widget in full, with its share of the window: the text the walk gives."""
    return describe(widget) + " " + _share_sentence(window, widget)


def _window_sentence(window):
    """'The window "Monthly report", 480 by 320 pixels, holding 5 widgets.'"""
    try:
        title = str(window.title() or "").strip()
    except (tk.TclError, AttributeError):
        title = ""
    sentence = "The window"
    if title:
        sentence += ' "%s"' % title
    width, height = window.winfo_width(), window.winfo_height()
    if width > 1 and height > 1:
        sentence += ", %s" % _pixel_words(width, height)
    count = len(list(_widgets_in(window)))
    if count:
        sentence += ", holding %d widget%s" % (count, "" if count == 1 else "s")
    return sentence + "."


def _place_sentence(window, widget):
    """One widget in the window's picture: what it is, its size, its share, where."""
    sentence = _identity_words(widget)
    if sentence.endswith("."):
        sentence = sentence[:-1]
    sentence += ", %s, %s" % (
        _pixel_words(widget.winfo_width(), widget.winfo_height()),
        _share_clause(window, widget))
    return sentence + "."


def describe_window(window=None, lines=False):
    """Describe a whole window: the window itself, then everything inside it.

    Every widget comes in layout order with what it is, the text it shows, its own
    size, how much of the window's width and height it takes, and where it sits.
    With no window it takes the one the keyboard is in, or the default root.
    `lines=True` gives one sentence per line instead of one paragraph.
    """
    if window is None:
        window = _focus_window()
    if window is None:
        return [] if lines else ""
    try:
        window.update_idletasks()
    except tk.TclError:
        pass
    parts = [_window_sentence(window)]
    for widget in _widgets_in(window):
        parts.append(_place_sentence(window, widget))
    return parts if lines else " ".join(parts)


def _focus_window():
    """The window the keyboard is in, or the default root, or None."""
    root = getattr(tk, "_default_root", None)
    if root is None:
        return None
    try:
        focused = root.focus_get()
    except (tk.TclError, KeyError):
        focused = None
    return focused.winfo_toplevel() if focused is not None else root


def _bind_keys(widget):
    """Put the one keypress handler on a window, whether or not it is marked.

    The marker stays opt-in for the opening read-out, which is intrusive: a window
    that was never meant to speak should not start talking when it opens. The audit
    and fix keys only say anything when a key is pressed, so they belong on every
    window tkwind styles, and an application that never writes the marker still
    gets them.
    """
    if not _DESCRIBE_ON:
        return
    try:
        root = widget.winfo_toplevel()
    except tk.TclError:
        return
    _DESCRIBE_ROOTS.add(root)
    _bind_describe_keys(root)


def _bind_describe_keys(root):
    """Put one keypress handler on a window, for the window key and the walk."""
    if getattr(root, "_uc_describe_key_id", None):
        return
    root._uc_describe_key_id = root.bind(
        "<KeyPress>", lambda event: _on_describe_key(root, event), add="+")


def _unbind_describe_keys(root):
    funcid = getattr(root, "_uc_describe_key_id", None)
    if funcid:
        try:
            root.unbind("<KeyPress>", funcid)
        except tk.TclError:
            pass
    root._uc_describe_key_id = None
    _WALK.pop(root, None)


def _on_describe_key(root, event):
    """Read a keypress in code: which key it was, and which modifiers came with it.

    Nothing is left to Tk's own pattern matching. It treats Caps Lock as a
    modifier of its own and the keyboard reports a shifted letter in whichever
    case it likes, so the same physical keypress can fail to match the same
    pattern on another machine. Here the keysym is lowercased and the two bits
    that matter are looked at, and Caps Lock is not one of them.
    """
    keysym = (event.keysym or "").lower()
    state = event.state
    if keysym == "f8":
        _run_key(root, "back" if state & SHIFT_STATE else "forward", event)
        return
    if not (state & CONTROL_STATE and state & SHIFT_STATE):
        return
    if state & ALT_STATE:
        # AltGr arrives as Control and Alt together, and it is not this
        return
    action = DESCRIBE_LETTERS.get(keysym)
    if action is not None:
        _run_key(root, action, event)


def _run_key(root, action, event):
    """Run one key action, once for each keypress that asks for it.

    The audit and the fix answer on every window tkwind styles. Reading the window
    out and walking it are the marker's job: on a window with nothing marked they do
    nothing at all, because walking a window that was never meant to speak is not
    what the marker promised.
    """
    serial = getattr(event, "serial", None)
    if serial is not None and _KEYS_LAST.get(root) == serial:
        return
    _KEYS_LAST[root] = serial
    if action not in ("audit", "fix") and root not in _ARMED_ROOTS:
        return
    if action == "window":
        _read_window(root)
    elif action == "audit":
        _speak_audit(root)
    elif action == "fix":
        _fix_audit(root)
    elif action == "forward":
        _walk(root, 1)
    else:
        _walk(root, -1)


def _read_window(root):
    """Read the whole window out again, in the same two phases as the opening.

    The shape of the window comes first and then each widget in full, exactly as
    it does when the window opens, and the walk starts again from the top.
    """
    window = _focus_window() or root
    widgets = [widget for widget in _widgets_in(window) if _alive(widget)]
    lines, spoken = _opening_lines(window, widgets)
    _read_out(lines, spoken)
    _restart_walk(root)


def _restart_walk(root):
    """Start the walk again at the top of the window."""
    window = _focus_window() or root
    _WALK[root] = {"window": window, "widgets": list(_widgets_in(window)), "index": -1}


def _walk(root, step):
    """Read the next widget of the window out, or the one before it.

    The list is fixed when the walk starts, so pressing the key again goes on
    through the same widgets in the same order, and the real keyboard focus is
    never moved.
    """
    state = _WALK.get(root)
    if state is None:
        window = _focus_window() or root
        state = {"window": window, "widgets": list(_widgets_in(window)), "index": -1}
        _WALK[root] = state
    widgets = [widget for widget in state["widgets"] if _alive(widget)]
    if not widgets:
        return
    state["widgets"] = widgets
    if state["index"] < 0 and step < 0:
        state["index"] = len(widgets) - 1
    else:
        state["index"] = (state["index"] + step) % len(widgets)
    widget = widgets[state["index"]]
    _read_out([_detail_sentence(state["window"], widget)], [widget])


def _alive(widget):
    try:
        return bool(widget.winfo_exists())
    except tk.TclError:
        return False


# --- speaking the descriptions ----------------------------------------------
#
# NVDA ships a controller client, nvdaControllerClient64.dll, which lets another
# program make it talk. When it can be loaded, a description is spoken instead of
# printed, and a marked widget says itself again when it takes keyboard focus, so
# a window can be read by tabbing through it.
#
# No NVDA, no Windows, no DLL: that is an ordinary case, not an error. The
# descriptions are printed instead, exactly as they were before speech existed.

# How long a widget is left alone after it has been read out, so the opening run
# and the focus that follows it do not say the same thing twice
SPEECH_GUARD_SECONDS = 1.5

_SPEECH_UNTRIED = object()

# The voice, once found: a controller client, or None when there is no NVDA
_SPEECH = _SPEECH_UNTRIED

# On where a voice can be reached, off everywhere else, and off when he says so
_SPEECH_ON = True

# When each widget was last read out, so nothing is said twice in a row
_SPOKEN_AT = weakref.WeakKeyDictionary()


class _NVDAVoice:
    """NVDA's own controller client, so a description is spoken and not printed."""

    def __init__(self, dll):
        self.dll = dll
        self.dll.nvdaController_speakText.argtypes = [ctypes.c_wchar_p]
        self.dll.nvdaController_speakText.restype = ctypes.c_long
        self.dll.nvdaController_cancelSpeech.argtypes = []
        self.dll.nvdaController_cancelSpeech.restype = ctypes.c_long
        try:
            self.dll.nvdaController_testIfRunning.argtypes = []
            self.dll.nvdaController_testIfRunning.restype = ctypes.c_long
            self._can_test = True
        except AttributeError:
            # an older client without the check: trust it and try to speak
            self._can_test = False

    def running(self):
        """True while NVDA itself is up, so a closed NVDA is not a silent window."""
        if not self._can_test:
            return True
        try:
            return self.dll.nvdaController_testIfRunning() == 0
        except Exception:  # noqa: BLE001
            return False

    def speak(self, text):
        try:
            self.dll.nvdaController_speakText(text)
        except Exception:  # noqa: BLE001 - a voice that fails must not stop the app
            pass

    def cancel(self):
        try:
            self.dll.nvdaController_cancelSpeech()
        except Exception:  # noqa: BLE001
            pass


def _nvda_dirs():
    """Where NVDA may be installed, most likely first."""
    dirs = []
    configured = os.environ.get("NVDA_PATH")
    if configured:
        dirs.append(configured)
    if os.name != "nt":
        return dirs
    try:
        import winreg
    except ImportError:
        winreg = None
    if winreg is not None:
        path_key = (r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\nvda.exe")
        for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                with winreg.OpenKey(hive, path_key) as handle:
                    exe = winreg.QueryValue(handle, None)
            except OSError:
                continue
            if exe:
                dirs.append(os.path.dirname(exe))
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        if base:
            dirs.append(os.path.join(base, "NVDA"))
    seen, ordered = set(), []
    for directory in dirs:
        key = os.path.normcase(os.path.abspath(directory))
        if key not in seen:
            seen.add(key)
            ordered.append(directory)
    return ordered


def _nvda_client():
    """NVDA's controller client, or None when there is no NVDA to speak to."""
    global _SPEECH
    if _SPEECH is not _SPEECH_UNTRIED:
        return _SPEECH
    _SPEECH = None
    if os.name == "nt":
        bits = 64 if ctypes.sizeof(ctypes.c_void_p) == 8 else 32
        name = "nvdaControllerClient%d.dll" % bits
        for directory in _nvda_dirs():
            path = os.path.join(directory, name)
            if not os.path.isfile(path):
                continue
            try:
                _SPEECH = _NVDAVoice(ctypes.WinDLL(path))
            except Exception:  # noqa: BLE001 - a DLL that will not load is no voice
                _SPEECH = None
            if _SPEECH is not None:
                break
    return _SPEECH


def _voice():
    """The voice to speak with, or None when speech is off or there is no NVDA.

    A controller client that loads while NVDA itself is not running cannot say
    anything, so that counts as no voice: the descriptions are printed instead.
    """
    if not _SPEECH_ON:
        return None
    client = _nvda_client()
    if client is None or not client.running():
        return None
    return client


def _say(widget, text, interrupt=False):
    """Say one widget's description. False means there is no voice to say it with."""
    voice = _voice()
    if voice is None:
        return False
    now = time.monotonic()
    spoken_at = _SPOKEN_AT.get(widget)
    if spoken_at is not None and now - spoken_at < SPEECH_GUARD_SECONDS:
        return True
    if interrupt:
        voice.cancel()
    voice.speak(text)
    _SPOKEN_AT[widget] = now
    return True


def _bind_describe_focus(widget):
    """Let a marked widget say itself again when it takes the keyboard."""
    if getattr(widget, "_uc_describe_focus_id", None):
        return
    widget._uc_describe_focus_id = widget.bind(
        "<FocusIn>", lambda _event: _speak_on_focus(widget), add="+")


def _unbind_describe_focus(widget):
    funcid = getattr(widget, "_uc_describe_focus_id", None)
    if not funcid:
        return
    try:
        widget.unbind("<FocusIn>", funcid)
    except tk.TclError:
        pass
    widget._uc_describe_focus_id = None


def _speak_on_focus(widget):
    """Speak a marked widget as the keyboard reaches it."""
    if widget not in _MARKED:
        return
    # Tk sends FocusIn to the parents too, so ask who really holds the keyboard
    if not _has_focus(widget):
        return
    _say(widget, describe(widget), interrupt=True)


def describe_speech(on=None):
    """Turn speaking the descriptions on or off, and report which it is.

    With no argument it says whether a description will be spoken. With False it
    goes quiet, and the descriptions are printed instead; with True it speaks
    again. Speech is on by default wherever NVDA can be reached, and there is
    nothing to turn on where it cannot.
    """
    global _SPEECH_ON
    if on is None:
        return _voice() is not None
    _SPEECH_ON = bool(on)
    if not _SPEECH_ON:
        voice = _nvda_client()
        if voice is not None:
            voice.cancel()
    return _SPEECH_ON


def stop_describe():
    """Undo the describe marker: take it off every widget and stop the reading.

    After this the application behaves as if the word had never been written in
    a class string: nothing is read out, no key is bound, and no widget carries
    the marker.
    """
    global _DESCRIBE_ON
    _DESCRIBE_ON = False
    for widget in list(_MARKED):
        _unmark(widget)
    for root, after_id in list(_DESCRIBE_PENDING.items()):
        try:
            root.after_cancel(after_id)
        except tk.TclError:
            pass
        _DESCRIBE_PENDING.pop(root, None)
    for root in list(_DESCRIBE_ROOTS):
        _DESCRIBE_ROOTS.discard(root)
        _ARMED_ROOTS.discard(root)
        _DESCRIBE_PRINTED.discard(root)
        _unbind_describe(root)
        _unbind_describe_keys(root)
    voice = _nvda_client()
    if voice is not None:
        # a run that is still being spoken is cut, so nothing is left talking
        voice.cancel()


def _unbind_describe(root):
    funcid = getattr(root, "_uc_describe_map_id", None)
    if funcid:
        try:
            root.unbind("<Map>", funcid)
        except tk.TclError:
            pass
        root._uc_describe_map_id = None
    root._uc_describe_bound = False


def _unmark(widget):
    """Take the marker off one widget, out of its style and its class string."""
    _MARKED.discard(widget)
    _unbind_describe_focus(widget)
    record = getattr(widget, "_uc_record", None)
    if not record:
        return
    if "describe" in record["style"]:
        record["style"] = {key: value for key, value in record["style"].items()
                           if key != "describe"}
    record["classes"] = " ".join(part for part in record["classes"].split()
                                 if part != "describe")


# The name he asked for first, and the one he also wanted to work
undescribe = stop_describe


# --- audit: what is wrong, and what to write instead ------------------------
#
# A finding is three lines said once: what is wrong, why it matters, and the
# class string that puts it right. Nothing is reported that cannot be measured
# from what tkwind knows, and every fix named is a class tkwind has, picked by
# measuring the numbers it would produce.

# WCAG AA: 4.5 to 1 for ordinary text, 3 to 1 for large text. Large text is 18
# point, which is 24 pixels at the 96 dpi these numbers are quoted at, or 14
# point bold, which is 18.67 pixels.
AA_TEXT = 4.5
AA_LARGE_TEXT = 3.0
LARGE_TEXT_PX = 24
LARGE_BOLD_PX = 18.67

# WCAG 2.2 AA, Target Size (Minimum): 24 by 24 pixels
TARGET_SIZE_PX = 24

# Not a WCAG number: no rule sets a smallest text size. This is a floor of our
# own, the smallest size the theme itself offers (text-xs), so it only catches
# text set with an arbitrary value or by the application's own font.
TEXT_FLOOR_PX = 12

# What a focus fix adds: a two pixel edge in blue-600, drawn by the corner masks
# on a rounded widget and by Tk's own highlight ring on a square one
FOCUS_FIX_CLASSES = "focus:border-2 focus:border-blue-600"

# Widgets a pointer or a finger is meant to hit
_CLICKABLE_CLASSES = frozenset({
    "Button", "Checkbutton", "Radiobutton", "Menubutton",
    "TButton", "TCheckbutton", "TRadiobutton", "TMenubutton",
})

# Widgets that paint text of their own, so text colour and text size matter
_TEXT_SHOWING_CLASSES = frozenset({
    "Label", "Button", "Checkbutton", "Radiobutton", "Menubutton", "Message",
    "Entry", "Text", "Listbox", "Spinbox",
    "TLabel", "TButton", "TCheckbutton", "TRadiobutton", "TMenubutton",
    "TEntry", "TCombobox", "TSpinbox",
})

# Tk's own keyboard order, for a widget whose takefocus option is left empty
_FOCUSABLE_CLASSES = frozenset({
    "Button", "Checkbutton", "Entry", "Listbox", "Menubutton", "Radiobutton",
    "Scale", "Scrollbar", "Text", "Spinbox",
})

# Where "nothing changes when it takes the keyboard" is a real finding: classic
# widgets that do not show a caret or a selection. ttk widgets draw a focus
# indicator of their own that tkwind cannot measure, and an Entry shows a caret,
# so neither is judged here.
_FOCUS_CHECKED_CLASSES = frozenset({
    "Button", "Checkbutton", "Radiobutton", "Menubutton",
})

# What a focus rule has to change to be seen at all
_FOCUS_VISIBLE_KEYS = frozenset({
    "bg", "fg", "border_color", "border_width", "ring_width", "ring_color",
    "rounded", "underline", "relief", "font_size", "font_weight",
})

_KIND_WORDS = {
    "contrast": "contrast",
    "text-size": "text size",
    "target-size": "target size",
    "focus": "focus",
}


def contrast_ratio(one, two):
    """The WCAG contrast ratio between two colours, from 1 to 21.

    Both are anything the theme or Tk knows: "slate-700", "#334155", "white".
    """
    first = _luminance(_theme_hex(one))
    second = _luminance(_theme_hex(two))
    if first is None or second is None:
        raise ValueError("contrast_ratio needs two colours it can read")
    high, low = max(first, second), min(first, second)
    return (high + 0.05) / (low + 0.05)


def audit(window=None, out=True):
    """Check a window for accessibility problems and say how to fix each one.

    Every finding is three lines, so it can be heard once and acted on: what is
    wrong, why it matters, and the class string that puts it right, which is
    ready to paste into the widget's own class string. Each finding also names
    the file and line where the widget was styled, so the line to change can be
    gone straight to, and `file` and `line` are fields of the returned
    dictionary as well. `out=True` prints the findings; they are returned as a
    list of dictionaries either way, with the widget's path, the three lines, the
    class to paste, the file and line, and the numbers each was measured from.

    A window is the usual argument; a widget works too, and then it is checked
    along with everything inside it.

    In any window tkwind styles, marked or not, Ctrl+Shift+A says the same audit
    out loud: how many problems were found, each finding in its three lines, and
    the class to paste for the last one. Ctrl+Shift+F puts every class it
    suggested on the widget it belongs to, audits the window again, writes a
    corrected copy of the source beside the original, and says what it did. The
    printout is unchanged either way, and with no voice the terminal is all there
    is.

    Nothing here writes to a file: the location is reported so that the class can
    be pasted into the source by hand, which is the only way a running library
    could be sure it was editing the line it meant to.

    Only what tkwind can measure is checked: the contrast of text against the
    background actually painted, the size of anything clickable, a focusable
    widget with nothing to show when it takes the keyboard, and text smaller
    than the theme's own smallest size. A colour used as the only way to carry a
    meaning is not checked, because tkwind knows colours and not what they mean.
    """
    if window is None:
        window = _focus_window()
    if window is None:
        if out:
            print("There is no window to audit.")
        return []
    try:
        window.update_idletasks()
    except tk.TclError:
        return []
    top = window.winfo_toplevel()
    widgets = list(_widgets_in(window))
    if window is not top:
        # a widget was handed over rather than a window: check it as well as
        # everything inside it
        widgets.insert(0, window)
    findings = []
    for widget in widgets:
        if not _alive(widget):
            continue
        findings.extend(_audit_widget(top, widget))
    if out:
        _print_findings(findings)
    return findings


def _audit_widget(window, widget):
    """Every finding one widget has, in the order a person reads them."""
    style = getattr(widget, "_uc_resolved", None) or {}
    checks = (_contrast_finding, _text_size_finding, _target_finding,
              _focus_finding)
    found = []
    for check in checks:
        try:
            finding = check(window, widget, style)
        except tk.TclError:
            # a widget destroyed while the window is being walked
            return found
        if finding:
            found.append(finding)
    return found


def _finding(window, widget, kind, problem, why, fix, classes, replaces=None,
             measured=None):
    site = _site_of(widget)
    return {"widget": str(widget), "kind": kind, "problem": problem, "why": why,
            "fix": fix, "classes": classes, "replaces": replaces,
            "file": site[0] if site else None,
            "line": site[1] if site else None,
            "measured": measured or {}}


def _audit_name(window, widget):
    """A button reading "Save", plus where it is when it shows no text."""
    words = _identity_words(widget)
    if not _shown_text(widget):
        words += ", " + _position_words(window, widget)
    elif words.endswith('".'):
        # the full stop _shown_text adds after the closing quote, which a colon
        # in front of "its text is" would only double up
        words = words[:-1]
    site = _site_of(widget)
    if site is not None:
        # the line to change, so the finding can be acted on without hunting for it
        words += ", at " + _site_words(site)
    return words


# --- the four checks --------------------------------------------------------

def _contrast_finding(window, widget, style):
    if widget.winfo_class() not in _TEXT_SHOWING_CLASSES:
        return None
    if style.get("bg") == "transparent":
        # what shows through is not knowable from the widget itself
        return None
    text = _painted_colour(widget, style, "fg")
    behind = _painted_colour(widget, style, "bg")
    if text is None or behind is None:
        return None
    size, bold = _text_metrics(widget, style)
    required = AA_TEXT
    if size is not None and (size >= LARGE_TEXT_PX
                             or (bold and size >= LARGE_BOLD_PX)):
        required = AA_LARGE_TEXT
    ratio = contrast_ratio(text, behind)
    if ratio + 1e-9 >= required:
        return None
    classes, chosen, improved = _best_foreground(text, behind, required)
    if classes is None:
        return None
    named = _colour_class(text)
    replace = "fg-" + named if named else _class_in_use(
        widget, "fg-", lambda token: _color(token[3:]) == text)
    problem = "%s: its text is %s on %s, %s to 1." % (
        _audit_name(window, widget), _colour_name(text), _colour_name(behind),
        _ratio_words(ratio))
    why = ("WCAG AA asks for %s to 1 at this text size, so the letters are "
           "hard to make out." % _ratio_words(required))
    fix = ("Replace %s with %s." % (replace, classes) if replace
           else "Add %s." % classes)
    return _finding(window, widget, "contrast", problem, why, fix, classes,
                    replaces=replace,
                    measured={"ratio": round(ratio, 2),
                              "required": required,
                              "text_colour": text,
                              "background": behind,
                              "fix_colour": chosen,
                              "fix_ratio": round(improved, 2),
                              "text_size_px": size})


def _text_size_finding(window, widget, style):
    if widget.winfo_class() not in _TEXT_SHOWING_CLASSES:
        return None
    size, _bold = _text_metrics(widget, style)
    if size is None or size >= TEXT_FLOOR_PX:
        return None
    current = _class_in_use(
        widget, "text-",
        lambda token: (_utility(token) or {}).get("font_size") == size)
    if current is None:
        current = _size_class(size)
    classes = "text-xs"
    problem = "%s: its text is %d pixels tall, under the %d pixel floor." % (
        _audit_name(window, widget), size, TEXT_FLOOR_PX)
    why = ("Text that small is hard to read, especially for someone with low "
           "vision.")
    fix = ("Replace %s with %s." % (current, classes) if current
           else "Add %s." % classes)
    return _finding(window, widget, "text-size", problem, why, fix, classes,
                    replaces=current, measured={"text_size_px": size,
                                                "floor_px": TEXT_FLOOR_PX})


def _target_finding(window, widget, style):
    if widget.winfo_class() not in _CLICKABLE_CLASSES:
        return None
    size = _placed_size(widget)
    if size is None:
        return None
    width, height = size
    if width >= TARGET_SIZE_PX and height >= TARGET_SIZE_PX:
        return None
    classes = _padding_fix(widget, width, height)
    if not classes:
        return None
    problem = "%s: it is %d by %d pixels, under the %d by %d minimum." % (
        _audit_name(window, widget), width, height, TARGET_SIZE_PX,
        TARGET_SIZE_PX)
    why = ("A target that small is hard to hit with a mouse or a finger, and "
           "WCAG AA asks for %d by %d pixels." % (TARGET_SIZE_PX, TARGET_SIZE_PX))
    return _finding(window, widget, "target-size", problem, why,
                    "Add %s." % classes, classes,
                    measured={"width": width, "height": height,
                              "minimum": TARGET_SIZE_PX})


def _focus_finding(window, widget, style):
    if isinstance(widget, ttk.Widget):
        return None
    if widget.winfo_class() not in _FOCUS_CHECKED_CLASSES:
        return None
    if not _takes_focus(widget):
        return None
    if _focus_changes_something(style) or _tk_focus_ring(widget):
        return None
    classes = _focus_fix(style)
    problem = ("%s: nothing about it changes when it takes the keyboard." %
               _audit_name(window, widget))
    why = ("Someone moving through the window with the keyboard cannot see "
           "where they are, and WCAG AA asks for a visible focus indicator.")
    return _finding(window, widget, "focus", problem, why,
                    "Add %s." % classes, classes, measured={"focus_ring": 0})


def _focus_fix(style):
    """The classes to suggest: the ring back where it was switched off, an edge
    everywhere else, which a rounded widget draws as part of its own shape."""
    if style.get("ring_width") is not None and not style.get("rounded"):
        return "focus:ring-2 focus:ring-blue-600"
    return FOCUS_FIX_CLASSES


# --- measuring what is painted ----------------------------------------------

def _painted_colour(widget, style, key):
    """The colour a widget actually paints, as #rrggbb, or None when unknown."""
    option = "foreground" if key == "fg" else "background"
    for candidate in (style.get(key), _cget(widget, option),
                      _theme_option(widget, option)):
        hexv = _hex_of(widget, candidate)
        if hexv:
            return hexv
    return None


def _cget(widget, option):
    try:
        return widget.cget(option)
    except (tk.TclError, AttributeError):
        return None


def _theme_option(widget, option):
    """A colour a ttk theme supplies for this widget, or None."""
    if not isinstance(widget, ttk.Widget):
        return None
    try:
        style = ttk.Style(widget)
        name = widget.cget("style") or widget.winfo_class()
        value = style.lookup(name, option) or style.lookup(widget.winfo_class(),
                                                           option)
    except tk.TclError:
        return None
    return value or None


def _hex_of(widget, colour):
    if not _paintable(colour):
        return None
    text = str(_rgb(widget, colour)).lower()
    return text if _hex_channels(text) else None


def _hex_channels(hexv):
    text = str(hexv or "").strip().lower()
    if len(text) == 4 and text.startswith("#"):
        text = "#" + "".join(letter * 2 for letter in text[1:])
    if len(text) != 7 or not text.startswith("#"):
        return None
    try:
        return tuple(int(text[start:start + 2], 16) for start in (1, 3, 5))
    except ValueError:
        return None


def _theme_hex(colour):
    text = str(colour or "").strip()
    if text.startswith("#"):
        return text.lower() if _hex_channels(text) else None
    named = _color(text)
    return named if named and named.startswith("#") else None


def _luminance(hexv):
    channels = _hex_channels(hexv)
    if channels is None:
        return None
    def linear(value):
        value = value / 255.0
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
    red, green, blue = (linear(value) for value in channels)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _colour_class(hexv):
    """The theme's name for a colour, "slate-400", or None for one that is not."""
    entry = _colour_index().get(str(hexv).lower())
    return entry[0] if entry else None


def _colour_name(hexv):
    """'slate-400' for a colour in the theme, words for one that is not."""
    return _colour_class(hexv) or _words_for_hex(hexv) or str(hexv)


def _class_in_use(widget, prefix, matches):
    """A class the widget already carries that matches, for naming it back."""
    record = getattr(widget, "_uc_record", None) or {}
    for token in (record.get("classes") or "").split():
        if not token.startswith(prefix):
            continue
        if matches(token):
            return token
    return None


def _ratio_words(ratio):
    return ("%.1f" % ratio).rstrip("0").rstrip(".")


def _foreground_choices():
    """Every colour a fg- class can name, as (class suffix, #rrggbb)."""
    for family, value in THEME["colors"].items():
        if isinstance(value, dict):
            for shade in sorted(value):
                yield "%s-%s" % (family, shade), value[shade]
        elif isinstance(value, str) and value.startswith("#"):
            yield family, value


def _colour_distance(one, two):
    first, second = _hex_channels(one), _hex_channels(two)
    return sum((a - b) ** 2 for a, b in zip(first, second)) ** 0.5


def _best_foreground(text, behind, required):
    """The closest theme colour that reaches the required ratio on this background."""
    best = None
    for name, hexv in _foreground_choices():
        if contrast_ratio(hexv, behind) + 1e-9 < required:
            continue
        distance = _colour_distance(text, hexv)
        if best is None or distance < best[0]:
            best = (distance, "fg-" + name, hexv)
    if best is None:
        return None, None, None
    return best[1], best[2], contrast_ratio(best[2], behind)


# --- text size, in the pixels it is drawn at --------------------------------

def _text_metrics(widget, style):
    """(pixel size, bold) of the text a widget draws, or (None, False)."""
    size = style.get("font_size")
    bold = style.get("font_weight") == "bold"
    if size is None:
        font = _widget_font(widget)
        if font is not None:
            try:
                actual = font.actual()
            except tk.TclError:
                actual = {}
            raw = actual.get("size")
            if raw:
                if raw < 0:
                    size = -raw
                else:
                    size = int(round(raw * _tk_scaling(widget)))
            bold = bold or actual.get("weight") == "bold"
    return (int(size) if size else None, bold)


def _widget_font(widget):
    """The font a widget draws its text with, or None when it cannot be found."""
    try:
        name = widget.cget("font")
    except (tk.TclError, AttributeError):
        name = None
    if not name and isinstance(widget, ttk.Widget):
        name = _theme_option(widget, "font")
    try:
        if name:
            return tkfont.Font(root=widget, font=name)
        return tkfont.nametofont("TkDefaultFont", root=widget)
    except (tk.TclError, ValueError):
        return None


def _tk_scaling(widget):
    try:
        return float(widget.tk.call("tk", "scaling"))
    except tk.TclError:
        return 1.3333


def _size_class(size):
    """"text-[10]" for a size set out of the theme, "text-xs" for one in it."""
    for name, value in THEME["font_sizes"].items():
        if int(value) == int(size):
            return "text-" + name
    return "text-[%d]" % int(size)


# --- sizes and padding ------------------------------------------------------

def _placed_size(widget):
    """A widget's size in pixels, falling back to what it asks for before mapping."""
    try:
        width, height = widget.winfo_width(), widget.winfo_height()
        if width <= 1 or height <= 1:
            width, height = widget.winfo_reqwidth(), widget.winfo_reqheight()
    except tk.TclError:
        return None
    return int(width), int(height)


def _padding_fix(widget, width, height):
    """The padding class that brings a widget up to the minimum target size.

    Padding is added on both sides of an axis, so the padding already in use has
    to be known before a larger one can be asked for: a Tk button starts with
    padding of its own, and a smaller class would shrink it instead of growing it.
    """
    px = _padding_needed(widget, "x", width)
    py = _padding_needed(widget, "y", height)
    classes = []
    if px is not None:
        classes.append("px-" + px)
    if py is not None:
        classes.append("py-" + py)
    if not classes:
        return None
    if len(classes) == 2 and px == py:
        return "p-" + px
    return " ".join(classes)


def _padding_needed(widget, axis, size):
    """The smallest theme padding that reaches the minimum, as a class suffix."""
    short = max(0, TARGET_SIZE_PX - size)
    if not short:
        return None
    current = _current_padding(widget, axis)
    if current is None:
        return None
    wanted = current + (short + 1) // 2
    for name, value in sorted(THEME["spacing"].items(), key=lambda item: item[1]):
        if value >= wanted:
            return name
    return None


def _current_padding(widget, axis):
    """The padding a widget has on one axis, in pixels, or None when unknown."""
    option = "padx" if axis == "x" else "pady"
    if isinstance(widget, ttk.Widget):
        try:
            style = ttk.Style(widget)
            name = widget.cget("style") or widget.winfo_class()
            value = style.lookup(name, "padding")
        except tk.TclError:
            return None
        return _padding_pixels(widget, value, axis)
    value = _cget(widget, option)
    return _padding_pixels(widget, value, axis)


def _padding_pixels(widget, value, axis):
    """One axis of a Tk padding value, in pixels: 8, "3m", "4 2", (4, 2)."""
    if value in (None, ""):
        return None
    if isinstance(value, (tuple, list)):
        parts = [str(part) for part in value]
    else:
        parts = str(value).split()
    if not parts:
        return None
    # Tk's padding is one value for all sides, two for (x, y), or four sides
    if len(parts) >= 4:
        chosen = parts[1] if axis == "x" else parts[0]
    elif len(parts) == 2:
        chosen = parts[0] if axis == "x" else parts[1]
    else:
        chosen = parts[0]
    return _distance_pixels(widget, chosen)


def _distance_pixels(widget, value):
    """A Tk screen distance ("8", "3m", "2p") in pixels, or None."""
    try:
        return int(round(float(widget.tk.call("winfo", "fpixels", widget._w,
                                              str(value)))))
    except (tk.TclError, ValueError):
        return None


# --- focus ------------------------------------------------------------------

def _takes_focus(widget):
    value = _cget(widget, "takefocus")
    text = "" if value is None else str(value).strip().lower()
    if text in ("0", "false", "no"):
        return False
    if text in ("1", "true", "yes"):
        return True
    return widget.winfo_class() in _FOCUSABLE_CLASSES


def _focus_changes_something(style):
    rule = (style.get("states") or {}).get("focus") or {}
    return any(key in rule for key in _FOCUS_VISIBLE_KEYS)


def _tk_focus_ring(widget):
    """True when Tk itself draws a ring around the widget as it takes the keyboard."""
    try:
        thickness = int(str(widget.cget("highlightthickness")))
        colour = str(widget.cget("highlightcolor")).lower()
        behind = str(widget.cget("highlightbackground")).lower()
    except (tk.TclError, ValueError, TypeError):
        return False
    return thickness > 0 and colour != behind


# --- saying the findings ----------------------------------------------------

def _speak_audit(root):
    """Say this window's audit out loud, and print it as it has always printed.

    The printout is audit()'s own and is left exactly as it is: the key adds a
    voice to it rather than replacing it. With no voice there is nothing to add,
    and the terminal already has the findings.
    """
    findings = audit(root)
    _say_lines(_audit_spoken(findings))


def _fix_audit(root):
    """Put every class the audit suggests on the widget it belongs to, audit the
    window again, write a corrected copy of the source beside the original, and say
    in two lines what was fixed and where the copy went.

    This is demos/audit_demo.py --fixed, reachable from the window itself. The
    widgets are changed through apply(), and the source is never touched: the only
    file written is a new one, named <name>.audit-fixed<extension>, beside the file
    that styled the widget. A line whose class string is not there verbatim, because
    it was built from variables or spread over two calls, is left exactly as it was
    and counted as not placed.
    """
    window = root
    applied = []
    for finding in audit(window, out=False):
        try:
            widget = window.nametowidget(finding["widget"])
        except (tk.TclError, KeyError):
            continue
        record = getattr(widget, "_uc_record", None) or {}
        applied.append({"finding": finding, "widget": widget,
                        "classes": record.get("classes") or "",
                        "site": _site_of(widget)})
        apply(widget, finding["classes"])
    if not applied:
        print("Nothing to fix.")
        _say_lines(["Nothing to fix."])
        return
    try:
        window.update_idletasks()
    except tk.TclError:
        pass
    # the window as it is now, printed the same way an audit always prints
    remaining = audit(window)
    summary = _fixed_summary([entry["finding"]["classes"] for entry in applied],
                             remaining)
    copies = _write_fixed_copies(applied)
    print(summary)
    print(copies)
    _say_lines([summary, copies])


def _fixed_summary(fixed, remaining):
    """One line: how many were fixed, the class that went on each, and what is left."""
    classes = []
    for name in fixed:
        if name not in classes:
            classes.append(name)
    line = "%d problem%s fixed: %s." % (
        len(fixed), "" if len(fixed) == 1 else "s", _join(classes))
    if remaining:
        line += " %d problem%s left." % (
            len(remaining), "" if len(remaining) == 1 else "s")
    return line


# --- the corrected copy of the source ---------------------------------------
#
# A blind developer cannot look at the file to see whether the copy is right, so
# the copy is only ever made where the answer is certain: the widget's class string
# has to be on the recorded line exactly as it was written, once, and the class the
# finding names has to be in it. Anything else is left alone and said out loud.
# Nothing here opens the original for writing, and no other path in the library
# writes a file at all.

FIXED_SUFFIX = ".audit-fixed"


def _write_fixed_copies(applied):
    """Write a corrected copy beside each source file, and say where it went."""
    edits = {}
    sources = {}
    unplaced = 0
    for entry in applied:
        site = entry["site"]
        if site is None:
            unplaced += 1
            continue
        path, number = site
        lines = sources.get(path)
        if lines is None:
            lines = sources[path] = _source_lines(path)
        if lines is None or not 1 <= number <= len(lines):
            unplaced += 1
            continue
        key = (path, number)
        state = edits.get(key)
        if state is None:
            state = {"text": lines[number - 1], "classes": entry["classes"]}
        classes = _changed_classes(state["classes"], entry["finding"])
        if (classes is None or not state["classes"]
                or state["text"].count(state["classes"]) != 1):
            # built from variables, split over two calls, or two identical class
            # strings on one line: none of those can be placed without guessing
            unplaced += 1
            continue
        state["text"] = state["text"].replace(state["classes"], classes, 1)
        state["classes"] = classes
        edits[key] = state
    rewritten = 0
    written = []
    for (path, number), state in edits.items():
        if state["text"] == sources[path][number - 1]:
            continue
        rewritten += 1
        written.append(path)
    copies = []
    for path in dict.fromkeys(written):
        target = _copy_path(path)
        if target is None:
            continue
        lines = list(sources[path])
        for (other, number), state in edits.items():
            if other == path:
                lines[number - 1] = state["text"]
        try:
            with open(target, "w", encoding="utf-8", newline="") as handle:
                handle.write("".join(lines))
        except OSError:
            continue
        copies.append(target)
    return _copy_words(copies, rewritten, unplaced)


def _source_lines(path):
    """The lines of a source file, endings kept, or None when it cannot be read."""
    try:
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return handle.readlines()
    except (OSError, UnicodeDecodeError, ValueError):
        return None


def _changed_classes(classes, finding):
    """The class string with this finding's change written into it, or None."""
    tokens = classes.split()
    replaces = finding.get("replaces")
    if not replaces:
        # a class added rather than swapped, which goes on the end where it wins
        return classes + " " + finding["classes"]
    if replaces not in tokens:
        return None
    tokens[tokens.index(replaces)] = finding["classes"]
    return " ".join(tokens)


def _copy_path(path):
    """<name>.audit-fixed<extension> beside the original, never the original."""
    stem, extension = os.path.splitext(path)
    target = stem + FIXED_SUFFIX + extension
    if os.path.abspath(target) == os.path.abspath(path):
        return None
    return target


def _copy_words(copies, rewritten, unplaced):
    """One line about the copy: where it went, how much went in, what did not."""
    if not copies:
        if rewritten:
            # the lines were worked out but the file could not be written beside them
            return "The corrected copy could not be written beside the source."
        return ("No corrected copy was written: the class strings are not on their "
                "own line in the source.")
    where = _join([_short_path(path) for path in copies])
    line = "A corrected copy is in %s, %d line%s rewritten." % (
        where, rewritten, "" if rewritten == 1 else "s")
    if unplaced:
        line += " %d class%s could not be placed there." % (
            unplaced, "" if unplaced == 1 else "es")
    return line


def _say_lines(lines):
    """Speak these lines, if there is a voice. Printing is the caller's business."""
    voice = _voice()
    if voice is None:
        return
    voice.cancel()
    for line in lines:
        voice.speak(line)


def _audit_spoken(findings):
    """The audit as it is said: the count, then each finding in its three lines,
    then the class to paste for the last one."""
    if not findings:
        return ["No problems found."]
    lines = [_findings_summary(findings)]
    for finding in findings:
        lines.extend((finding["problem"], finding["why"], finding["fix"]))
    lines.append("The last class to paste is %s." % findings[-1]["classes"])
    return lines


def _print_findings(findings):
    if not findings:
        print("No problems found.")
        return
    for index, finding in enumerate(findings):
        if index:
            print()
        print(finding["problem"])
        print(finding["why"])
        print(finding["fix"])
    print()
    print(_findings_summary(findings))


def _findings_summary(findings):
    counts = {}
    for finding in findings:
        word = _KIND_WORDS.get(finding["kind"], finding["kind"])
        counts[word] = counts.get(word, 0) + 1
    parts = ["%d %s" % (count, word) for word, count in counts.items()]
    return "%d problem%s found: %s." % (
        len(findings), "" if len(findings) == 1 else "s", _join(parts))




# Font tuple for Tk; a negative size means pixels
def _font(style):
    if not any(k in style for k in ("font_size", "font_weight", "font_slant")):
        return None
    family = style.get("font_family", THEME["font_family"])
    size = style.get("font_size", THEME["font_sizes"]["base"])
    weight = style.get("font_weight", "normal")
    slant = style.get("font_slant", "roman")
    return (family, -int(size), weight, slant)


# Classic tk widgets: translate the style into widget options
def _tk_options(widget, style):
    opts = {}
    bg, fg = style.get("bg"), style.get("fg")
    if _paintable(bg):
        opts["bg"] = bg
    if _paintable(fg):
        opts["fg"] = fg
    font = _font(style)
    if font:
        opts["font"] = font
    if style.get("underline") or style.get("overstrike"):
        opts["font"] = _decorated_font(widget, style)
    for key in ("padx", "pady"):
        if key in style:
            opts[key] = style[key]
    if widget.winfo_class() in _PIXEL_SIZE_CLASSES:
        for key in ("width", "height"):
            if key in style:
                opts[key] = style[key]
    if style.get("rounded"):
        # A rounded widget draws its own edge, arcs and straight runs alike, so
        # Tk's square frame has to be off or it shows underneath the arcs.
        opts["bd"] = 0
        opts["relief"] = "flat"
    elif style.get("relief") and style.get("border_width"):
        opts["bd"] = style["border_width"]
        opts["relief"] = style["relief"]
    elif style.get("border_width") and _paintable(style.get("border_color")):
        opts["highlightthickness"] = style["border_width"]
        opts["highlightbackground"] = style["border_color"]
        opts["highlightcolor"] = style["border_color"]
    if style.get("align_x"):
        opts["anchor"] = style["align_x"]
        opts["justify"] = {"w": "left", "center": "center", "e": "right"}[style["align_x"]]
    if style.get("ring_width") is not None:
        # A ring is the highlight ring Tk already draws around a widget
        if style["ring_width"]:
            ring = style.get("ring_color") or THEME["ring_default"]
            opts["highlightthickness"] = style["ring_width"]
            opts["highlightbackground"] = ring
            opts["highlightcolor"] = ring
        else:
            opts["highlightthickness"] = 0
    if style.get("cursor"):
        opts["cursor"] = style["cursor"]
    if "leading" in style:
        opts["spacing2"] = style["leading"]
    if style.get("rounded") and "highlightthickness" not in opts:
        # A rounded widget draws its own edge. Tk's default highlight ring is a
        # square outline a pixel outside it, so it has to go.
        opts["highlightthickness"] = 0
    if widget.winfo_class() in ("Button", "Checkbutton", "Radiobutton"):
        # Classic buttons switch to activebackground while the pointer is over them,
        # which would hide any hover-* colour, so keep the two in step.
        opts["relief"] = "flat"
        opts["bd"] = 0
        if _paintable(bg):
            opts["activebackground"] = bg
        if _paintable(fg):
            opts["activeforeground"] = fg
    return opts


# Apply only the options this widget actually supports
def _tk_configure(widget, style, reset=False):
    supported = set(widget.keys())
    opts = _tk_options(widget, style)
    real = {k: v for k, v in opts.items() if k in supported}
    if reset:
        # Remember what an option was before the library first set it, so a
        # breakpoint that stops applying a class can put the old value back
        originals = widget.__dict__.setdefault("_uc_originals", {})
        for key in list(originals):
            if key not in real:
                try:
                    widget.configure(**{key: originals.pop(key)})
                except tk.TclError:
                    originals.pop(key, None)
        for key in real:
            if key not in originals:
                originals[key] = widget.cget(key)
    if real:
        widget.configure(**real)
    return real


def _apply_tk(widget, style, reset=False):
    _tk_configure(widget, style, reset)
    _bind_states(widget, style)


# ttk widgets: swap between two cached styles on hover
def _apply_ttk(widget, style, reset=False):
    _use_clam(widget)
    base_name = _ttk_style(widget, style)
    widget.configure(style=base_name)
    if style.get("cursor"):
        if getattr(widget, "_uc_cursor_before", None) is None:
            widget._uc_cursor_before = widget.cget("cursor")
        try:
            widget.configure(cursor=style["cursor"])
        except tk.TclError:
            pass
    elif getattr(widget, "_uc_cursor_before", None) is not None:
        # the class is gone, so put the widget's own cursor back
        try:
            widget.configure(cursor=widget._uc_cursor_before)
        except tk.TclError:
            pass
        widget._uc_cursor_before = None
    if style.get("underline") or style.get("overstrike"):
        # Not every ttk widget has a font option, so this is best effort
        try:
            if getattr(widget, "_uc_font_before", None) is None:
                widget._uc_font_before = widget.cget("font")
            widget.configure(font=_decorated_font(widget, style))
        except tk.TclError:
            pass
    elif getattr(widget, "_uc_font_before", None) is not None:
        try:
            widget.configure(font=widget._uc_font_before)
        except tk.TclError:
            pass
        widget._uc_font_before = None

    _bind_states(widget, style)


# Hover bindings, added without dropping the caller's own ones
def _bind_hover(widget, on_enter, on_leave):
    widget._uc_hover = (on_enter, on_leave)
    old = getattr(widget, "_uc_hover_ids", ())
    if old:
        widget.unbind("<Enter>", old[0])
        widget.unbind("<Leave>", old[1])
    enter_id = widget.bind("<Enter>", lambda _e: _hover_enter(widget), add="+")
    leave_id = widget.bind("<Leave>", lambda _e: _hover_leave(widget), add="+")
    widget._uc_hover_ids = (enter_id, leave_id)


def _clear_hover(widget):
    widget._uc_hover = None
    old = getattr(widget, "_uc_hover_ids", ())
    if old:
        widget.unbind("<Enter>", old[0])
        widget.unbind("<Leave>", old[1])
        widget._uc_hover_ids = ()


# clam is the only stock theme that honours background and foreground
def _use_clam(widget):
    root = widget.winfo_toplevel()
    if getattr(root, "_uc_theme_checked", False):
        return
    style = ttk.Style(widget)
    if style.theme_use() != "clam" and "clam" in style.theme_names():
        style.theme_use("clam")
    root._uc_theme_checked = True


# The style a generated one inherits from. A ttk style inherits from the style whose
# name it extends, so the generated name has to keep the widget's own style in front
# of it: a Progressbar and a Scale look their layout up under "Horizontal.TProgressbar"
# and "Horizontal.TScale", and a bare "UC1234.TProgressbar" finds no layout at all.
def _ttk_base(widget):
    try:
        current = widget.cget("style") or ""
    except tk.TclError:
        current = ""
    if current.startswith("UC") and "." in current:
        # our own name from an earlier apply: keep what it inherited from
        current = current.split(".", 1)[1]
    if current:
        return current
    # A widget with an orientation keeps its layout under "Horizontal.TScale" and
    # "Vertical.TProgressbar", so the orientation is part of the name it inherits
    try:
        orient = str(widget.cget("orient")).capitalize()
    except tk.TclError:
        orient = ""
    if orient in ("Horizontal", "Vertical"):
        return orient + "." + widget.winfo_class()
    return widget.winfo_class()


# Build a ttk style once per unique look, named by a hash of that look
def _ttk_style(widget, style, variant="", states=None):
    global STYLE_BUILD_COUNT
    root = widget.winfo_toplevel()
    cache = root.__dict__.setdefault("_uc_style_cache", {})

    if states is None:
        states = style.get("states") or {}
    payload = {"base": {k: v for k, v in style.items() if k != "states"},
               "disabled": states.get("disabled")}
    digest = hashlib.sha1(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:8]
    name = f"UC{variant}{digest}.{_ttk_base(widget)}"
    if name in cache:
        return name

    ttk_style = ttk.Style(widget)
    bg = style.get("bg", "") if _paintable(style.get("bg")) else ""
    fg = style.get("fg", "") if _paintable(style.get("fg")) else ""
    opts = {}
    if bg:
        opts["background"] = bg
    if fg:
        opts["foreground"] = fg
    font = _font(style)
    if font:
        opts["font"] = font
    if style.get("align_x"):
        opts["anchor"] = style["align_x"]
        opts["justify"] = {"w": "left", "center": "center", "e": "right"}[style["align_x"]]
    if "padx" in style or "pady" in style:
        opts["padding"] = (style.get("padx", 0), style.get("pady", 0))
    if "border_width" in style and not style.get("rounded"):
        opts["borderwidth"] = style["border_width"]
        opts["relief"] = "solid" if style["border_width"] else "flat"
        edge = style.get("border_color", bg)
        edge = edge if _paintable(edge) else bg
    else:
        # Rounded draws its own edge, so the ttk border element stays flat: two
        # frames would show as a doubled line where the arc leaves the straight run.
        opts["borderwidth"] = 0
        opts["relief"] = "flat"
        edge = bg
    opts.update(bordercolor=edge, lightcolor=edge, darkcolor=edge, focuscolor=bg or edge)
    ttk_style.configure(name, **opts)

    # Overwrite the state map inherited from the theme's own TButton
    disabled = states.get("disabled") or {}
    pressed = (states.get("hover") or {}).get("bg", bg)
    if bg:
        ttk_style.map(name, background=[("disabled", disabled.get("bg", bg)),
                                        ("pressed", pressed),
                                        ("active", bg)])
    if fg:
        ttk_style.map(name, foreground=[("disabled", disabled.get("fg", fg)),
                                        ("active", fg)])

    cache[name] = style
    STYLE_BUILD_COUNT += 1
    return name


# Demo window: a card, a heading, body text and two buttons
CARD_BG = "bg-white"


# The demo window: every class family in one place, each widget labelled with the
# class string that styled it, so a screen reader says what produced what.
DEMO_WIDTH = 1040
DEMO_HEIGHT = 900


def _demo_section(parent, title, note, row, column):
    """One boxed section of the demo: its heading, its note, and the box to fill."""
    frame = tk.Frame(parent)
    apply(frame, "bg-white p-2 m-1 border border-slate-200 rounded-lg describe")
    frame.grid(row=row, column=column, sticky="nsew", padx=4, pady=4)
    heading = tk.Label(frame, text=title, anchor="w")
    apply(heading, "bg-white fg-slate-900 text-lg font-bold pb-1")
    heading.pack(fill="x")
    if note:
        caption = tk.Label(frame, text=note, anchor="w", justify="left",
                           wraplength=430)
        apply(caption, "bg-white fg-slate-500 text-sm pb-2")
        caption.pack(fill="x")
    body = tk.Frame(frame)
    apply(body, "bg-white")
    body.pack(fill="both", expand=True)
    return body


def _demo_shows(parent, classes, extra="", widget=tk.Label):
    """A widget whose own text is the class string that styles it."""
    classes = classes.strip()
    extra = extra.strip()
    made = widget(parent, text=classes)
    style = " ".join(part for part in (classes, extra) if part)
    if "describe" not in style.split():
        style += " describe"
    apply(made, style)
    return made


def _demo_says(parent, classes):
    """A line naming a class string without applying it, for a container's classes."""
    label = tk.Label(parent, text=classes, anchor="w", justify="left")
    apply(label, "bg-white fg-slate-700 text-sm font-bold")
    return label


def demo():
    """Open one window showing every class family, labelled for a screen reader.

    Every widget's own text is the class string that styled it, and each of them
    carries the describe marker, so the window reads itself out when it opens. The
    colours, spacing, fonts, borders, hover and focus states, breakpoints, flex
    layout and the marker itself are all here.
    """
    root = tk.Tk()
    root.title("tkwind demo")
    root.geometry("%dx%d" % (DEMO_WIDTH, DEMO_HEIGHT))
    root.configure(bg=THEME["colors"]["slate"][100])

    page = tk.Frame(root)
    apply(page, "bg-slate-100 p-2")
    page.pack(fill="both", expand=True)

    title = tk.Label(page, text="tkwind: every class family in one window", anchor="w")
    apply(title, "bg-slate-100 fg-slate-900 text-2xl font-bold px-2 pt-2")
    title.pack(fill="x")

    intro = tk.Label(
        page, anchor="w", justify="left", wraplength=DEMO_WIDTH - 80,
        text="Every widget here says, in its own text, the class string that styled it. "
             "The window reads itself out when it opens. Ctrl+Shift+D reads it again, "
             "Ctrl+Shift+J and Ctrl+Shift+K walk it one widget at a time, and F8 and "
             "Shift+F8 walk it the same way.")
    apply(intro, "bg-slate-100 fg-slate-600 text-sm px-2 pb-2")
    intro.pack(fill="x")

    board = tk.Frame(page)
    apply(board, "bg-slate-100")
    board.pack(fill="both", expand=True)
    board.columnconfigure(0, weight=1)
    board.columnconfigure(1, weight=1)

    # Colours
    body = _demo_section(
        board, "Colours",
        "bg-* paints the background and fg-* the text. A colour is a Tailwind family "
        "and a shade.", 0, 0)
    for index, classes in enumerate((
            "bg-slate-900 fg-white", "bg-emerald-600 fg-white", "bg-rose-500 fg-white",
            "bg-amber-100 fg-slate-900", "bg-sky-700 fg-white",
            "bg-slate-200 fg-slate-900")):
        swatch = _demo_shows(body, classes, "px-2 py-1 m-1")
        swatch.grid(row=index // 2, column=index % 2, sticky="ew", padx=2, pady=2)

    # Fonts
    body = _demo_section(
        board, "Fonts",
        "text-* is the size and font-* the weight. Tk draws normal and bold only, so "
        "font-semibold and up all come out bold.", 0, 1)
    scale = tk.Frame(body)
    apply(scale, "bg-white")
    scale.pack(fill="x")
    for classes in ("text-xs", "text-sm", "text-lg", "text-xl", "text-2xl"):
        _demo_shows(scale, classes, "bg-white").pack(side="left", padx=(0, 8))

    # Spacing
    body = _demo_section(
        board, "Spacing",
        "p-* is the space inside a widget and m-* the space around it. A margin goes on "
        "the widget's own pack or grid call, so it works with either.", 1, 0)
    row = tk.Frame(body)
    apply(row, "bg-white")
    row.pack(fill="x")
    for classes in ("p-1", "p-2", "p-4"):
        _demo_shows(row, classes, "bg-slate-200 m-1").pack(side="left")
    _demo_shows(body, "mx-auto", "bg-slate-200 m-1").pack()

    # Borders and corners
    body = _demo_section(
        board, "Borders and corners",
        "border sets a width and border-{colour} the colour. rounded-* draws real "
        "rounded corners, antialiased through Pillow.", 1, 1)
    for index, classes in enumerate(("border", "border-2 border-blue-600",
                                     "rounded-lg border",
                                     "rounded-full border border-slate-400")):
        edge = _demo_shows(body, classes, "bg-white px-2 py-1 m-1")
        edge.grid(row=index // 2, column=index % 2, sticky="w", padx=2, pady=2)

    # Hover and focus
    body = _demo_section(
        board, "Hover and focus",
        "hover-* applies while the pointer is over the widget, focus-* while it holds the "
        "keyboard. Tab to the second button.", 2, 0)
    for classes in ("hover-bg-blue-700", "focus-bg-amber-200"):
        button = ttk.Button(body, text=classes)
        apply(button, "bg-slate-700 fg-white text-sm font-bold px-3 py-1 m-1 "
              + classes + " describe")
        button.pack(anchor="w")

    # Breakpoints
    body = _demo_section(
        board, "Breakpoints",
        "A prefixed class applies at that width and every wider one. Widen the window "
        "and watch both lines change.", 2, 1)
    _demo_shows(body, "md:text-xl lg:text-2xl 2xl:text-4xl").pack(anchor="w")
    status = tk.Label(body, text="", anchor="w", justify="left", wraplength=430)
    apply(status, "bg-white fg-slate-500 text-sm")
    status.pack(anchor="w")

    def say_width(_event=None):
        width = root.winfo_width()
        active = _active_breakpoint(width)
        status.configure(text="the window is %d pixels wide, so %s is on"
                         % (width, active or "no breakpoint"))

    root.bind("<Configure>", say_width, add="+")
    say_width()

    # Flex layout
    body = _demo_section(
        board, "Flex and grid layout",
        "flex makes a container lay its children out, flex-row and flex-col pick the "
        "direction. grid splits the container into equal columns, and col-span-* takes "
        "more than one.", 3, 0)
    _demo_says(body, "flex flex-row gap-2 justify-between").pack(fill="x")
    row = tk.Frame(body)
    apply(row, "flex flex-row gap-2 justify-between p-2 bg-slate-50")
    row.pack(fill="x")
    for name in ("one", "two", "three"):
        child = tk.Label(row, text=name)
        apply(child, "bg-slate-200 px-2 py-1 describe")
    _demo_says(body, "grid grid-cols-3 gap-2").pack(fill="x")
    grid_box = tk.Frame(body)
    apply(grid_box, "grid grid-cols-3 gap-2 p-2 bg-slate-50")
    grid_box.pack(fill="x")
    for name in ("one", "two", "three"):
        child = tk.Label(grid_box, text=name)
        apply(child, "bg-slate-200 px-2 py-1 describe")
    wide = tk.Label(grid_box, text="col-span-2")
    apply(wide, "bg-slate-300 px-2 py-1 col-span-2 describe")

    # Describe
    body = _demo_section(
        board, "Describe",
        "Write describe in a class string and the widget says itself. On Windows it speaks "
        "through NVDA; anywhere else the lines are printed.", 3, 1)
    _demo_shows(body, "describe", "bg-slate-200 px-2 py-1").pack(anchor="w")

    again = ttk.Button(body, text="Read the window again")
    apply(again, "bg-blue-600 fg-white text-sm font-bold px-3 py-1 m-1 describe")
    again.configure(command=lambda: _read_window(root))
    again.pack(anchor="w")

    stop = ttk.Button(body, text="stop_describe()")
    apply(stop, "bg-white fg-slate-700 text-sm font-bold px-3 py-1 m-1 "
                "border border-slate-300 describe")
    stop.configure(command=stop_describe)
    stop.pack(anchor="w")

    root.update_idletasks()
    # the window is as tall as the sections need, so no section is cut off
    root.geometry("%dx%d" % (DEMO_WIDTH, max(DEMO_HEIGHT, root.winfo_reqheight())))
    root.update_idletasks()
    return root


def build_demo():
    """Build the demo window and return (root, widgets)."""
    root = tk.Tk()
    root.title("utility classes for Tk")
    root.configure(bg=THEME["colors"]["slate"][100])

    page = tk.Frame(root)
    apply(page, "bg-slate-100 p-6")
    page.pack(fill="both", expand=True)

    card = tk.Frame(page)
    apply(card, "bg-white p-6 border border-slate-200 rounded-lg")
    card.pack(fill="x")

    heading = tk.Label(card, text="Monthly report", anchor="w")
    apply(heading, CARD_BG + " fg-slate-900 text-xl font-bold pb-1")
    heading.pack(fill="x")

    body = tk.Label(
        card,
        text="Every widget on this card is styled by a class string. "
             "Nothing here sets bg, fg, font or padding by hand.",
        anchor="w", justify="left", wraplength=380,
    )
    apply(body, CARD_BG + " fg-slate-500 text-sm pb-4")
    body.pack(fill="x")

    divider = tk.Frame(card)
    apply(divider, "bg-slate-200 h-px")
    divider.pack(fill="x", pady=(0, 16))

    row = tk.Frame(card)
    apply(row, CARD_BG)
    row.pack(fill="x")

    primary = ttk.Button(row, text="Save changes")
    apply(primary, "bg-blue-600 fg-white text-sm font-bold px-4 py-2 "
                   "hover-bg-blue-700 disabled-bg-slate-300 disabled-fg-slate-500")
    primary.pack(side="left")

    secondary = ttk.Button(row, text="Cancel")
    apply(secondary, "bg-white fg-slate-700 text-sm font-bold px-4 py-2 "
                     "border border-slate-300 hover-bg-slate-50")
    secondary.pack(side="left", padx=(8, 0))

    root.update_idletasks()
    # the window is as tall as the sections need, so no section is cut off
    root.geometry("%dx%d" % (DEMO_WIDTH, max(DEMO_HEIGHT, root.winfo_reqheight())))
    root.update_idletasks()
    return root, {"page": page, "card": card, "heading": heading, "body": body,
                  "divider": divider, "row": row,
                  "primary": primary, "secondary": secondary}


if __name__ == "__main__":
    demo().mainloop()
