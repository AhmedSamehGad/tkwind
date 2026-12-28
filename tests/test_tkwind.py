"""Tests for tkwind. They open a real Tk window, so they need a display.

    python -m unittest discover -s tests -v

On a headless machine run them under a virtual display:

    xvfb-run -a python -m unittest discover -s tests -v
"""

import ast
import contextlib
import inspect
import io
import shutil
import os
import re
import sys
import tempfile
import time
import unittest
import warnings
import weakref

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import tkinter as tk  # noqa: E402
from tkinter import ttk  # noqa: E402

import tkwind as uc  # noqa: E402


def setUpModule():
    global ROOT
    try:
        ROOT = tk.Tk()
    except tk.TclError as error:  # no display: nothing here can run
        raise unittest.SkipTest(f"no display for Tk: {error}")
    ROOT.geometry("600x400+0+0")


def tearDownModule():
    try:
        ROOT.destroy()
    except tk.TclError:
        pass


# The real settling time, so a test that sets it to nothing can put it back
OPENING_DELAY = uc.OPENING_DELAY_MS


def fresh(bg="bg-slate-100", size=(400, 200)):
    """A styled page frame to hang widgets on, emptied between tests."""
    for child in ROOT.winfo_children():
        child.destroy()
    page = tk.Frame(ROOT, width=size[0], height=size[1])
    page.pack_propagate(False)
    uc.apply(page, bg)
    page.pack()
    ROOT.update()
    return page


class ParseTests(unittest.TestCase):
    """The class-string side, which rounding must not disturb."""

    def test_rounded_scale(self):
        self.assertEqual(uc.parse("rounded")["rounded"], 4)
        self.assertEqual(uc.parse("rounded-sm")["rounded"], 2)
        self.assertEqual(uc.parse("rounded-md")["rounded"], 6)
        self.assertEqual(uc.parse("rounded-lg")["rounded"], 8)
        self.assertEqual(uc.parse("rounded-xl")["rounded"], 12)
        self.assertEqual(uc.parse("rounded-2xl")["rounded"], 16)
        self.assertEqual(uc.parse("rounded-3xl")["rounded"], 24)
        self.assertEqual(uc.parse("rounded-full")["rounded"], 9999)

    def test_rounded_arbitrary(self):
        self.assertEqual(uc.parse("rounded-[10]")["rounded"], 10)

    def test_unknown_rounded_is_rejected(self):
        with self.assertRaises(uc.UnknownUtility):
            uc.parse("rounded-9xl")

    def test_rounded_combines_with_fill_and_border(self):
        style = uc.parse("bg-white rounded-xl border border-slate-200 p-6")
        self.assertEqual(style["bg"], "#ffffff")
        self.assertEqual(style["rounded"], 12)
        self.assertEqual(style["border_width"], 1)
        self.assertEqual(style["border_color"], "#e2e8f0")
        self.assertEqual(style["padx"], 24)
        self.assertEqual(style["pady"], 24)

    def test_breakpoints_still_resolve(self):
        style = uc.parse("text-sm md:text-xl lg:bg-slate-800")
        self.assertEqual(style["font_size"], 14)
        self.assertEqual(uc._resolve(style, 767)["font_size"], 14)
        self.assertEqual(uc._resolve(style, 768)["font_size"], 20)
        self.assertEqual(uc._resolve(style, 1100)["bg"], "#1e293b")

    def test_rounded_under_a_breakpoint(self):
        style = uc.parse("rounded-none lg:rounded-3xl")
        self.assertEqual(uc._resolve(style, 900)["rounded"], 0)
        self.assertEqual(uc._resolve(style, 1100)["rounded"], 24)


class CornerMaskTests(unittest.TestCase):
    """What apply() actually puts on screen."""

    def setUp(self):
        self.page = fresh()

    def card(self, classes, width=200, height=120):
        frame = tk.Frame(self.page, width=width, height=height)
        frame.pack_propagate(False)
        uc.apply(frame, classes)
        frame.pack(padx=20, pady=20)
        ROOT.update()
        return frame

    def test_four_masks_for_a_rounded_widget(self):
        frame = self.card("bg-white rounded-xl")
        state = frame._uc_round
        self.assertEqual(sorted(state["corners"]), ["ne", "nw", "se", "sw"])
        for canvas in state["corners"].values():
            self.assertTrue(canvas.winfo_exists())

    def test_masks_sit_on_the_widget_corners(self):
        frame = self.card("bg-white rounded-xl p-6")
        ROOT.update()
        corners = frame._uc_round["corners"]
        self.assertEqual((corners["nw"].winfo_x(), corners["nw"].winfo_y()), (0, 0))
        self.assertEqual((corners["ne"].winfo_x(), corners["ne"].winfo_y()), (188, 0))
        self.assertEqual((corners["sw"].winfo_x(), corners["sw"].winfo_y()), (0, 108))
        self.assertEqual((corners["se"].winfo_x(), corners["se"].winfo_y()), (188, 108))
        for canvas in corners.values():
            self.assertEqual((canvas.winfo_width(), canvas.winfo_height()), (12, 12))

    def test_no_masks_without_a_radius(self):
        frame = self.card("bg-white border border-slate-200")
        self.assertIsNone(getattr(frame, "_uc_round", None))

    def test_masks_are_removed_when_the_radius_goes(self):
        frame = self.card("bg-white rounded-lg")
        masks = list(frame._uc_round["corners"].values())
        uc.apply(frame, "")
        self.assertIsNone(frame._uc_round)
        for canvas in masks:
            self.assertFalse(canvas.winfo_exists())

    def test_masks_are_removed_with_the_widget(self):
        frame = self.card("bg-white rounded-lg")
        masks = list(frame._uc_round["corners"].values())
        frame.destroy()
        ROOT.update()
        for canvas in masks:
            self.assertFalse(canvas.winfo_exists())

    def test_a_container_keeps_its_masks_under_its_children(self):
        frame = self.card("bg-white rounded-2xl p-4")
        self.assertTrue(frame._uc_round["inside"])
        for canvas in frame._uc_round["corners"].values():
            self.assertIs(canvas.master, frame)

    def test_a_label_keeps_its_masks_above_itself(self):
        label = tk.Label(self.page, text="pill")
        uc.apply(label, "bg-sky-100 fg-sky-700 px-3 py-1 rounded-full")
        label.pack(pady=10)
        ROOT.update()
        self.assertFalse(label._uc_round["inside"])
        for canvas in label._uc_round["corners"].values():
            self.assertIs(canvas.master, self.page)

    def test_radius_is_clamped_to_half_the_widget(self):
        frame = self.card("bg-white rounded-3xl", width=30, height=30)
        self.assertEqual(frame._uc_round["radius"], 15)

    def test_rounded_full_tracks_the_widget_size(self):
        frame = self.card("bg-white rounded-full", width=200, height=200)
        ROOT.update()
        self.assertEqual(frame._uc_round["radius"], 100)
        frame.configure(width=120, height=120)
        ROOT.update()
        uc._refresh_round(frame)          # what the debounced <Configure> calls
        ROOT.update()
        self.assertEqual(frame._uc_round["radius"], 60)
        for canvas in frame._uc_round["corners"].values():
            self.assertEqual(canvas.winfo_width(), 60)

    def test_a_breakpoint_repaints_the_corners_for_a_new_parent_colour(self):
        uc.apply(self.page, "bg-slate-100 lg:bg-slate-900")
        frame = self.card("bg-white rounded-xl")
        self.assertEqual(frame._uc_round["under"], "#f1f5f9")
        ROOT._uc_width = 1100
        uc._refresh(ROOT)                 # what the debounced <Configure> calls
        self.assertEqual(frame._uc_round["under"], "#0f172a")

    def test_a_window_is_not_rounded(self):
        uc.apply(ROOT, "bg-slate-50 rounded-xl")
        self.assertIsNone(getattr(ROOT, "_uc_round", None))
        uc.apply(ROOT, "bg-slate-50")

    def test_transparent_fill_falls_back_to_the_widget_colour(self):
        # bg-transparent paints nothing, so the widget keeps its own background and
        # that is the colour the corner masks have to match.
        frame = self.card("bg-transparent rounded-xl")
        self.assertEqual(frame._uc_round["radius"], 12)
        for canvas in frame._uc_round["corners"].values():
            self.assertEqual(str(canvas.cget("bg")), frame.cget("bg"))


class PlatformColourTests(unittest.TestCase):
    """Tk colour names differ per platform, and Pillow cannot parse them."""

    def setUp(self):
        self.page = fresh()

    def system_colour(self, widget):
        """A colour name this platform's Tk knows. On Windows that is SystemButtonFace."""
        for name in ("SystemButtonFace", "SystemWindow", "gray75"):
            try:
                widget.winfo_rgb(name)
                return name
            except tk.TclError:
                continue
        self.skipTest("Tk knows no colour names on this platform")

    def test_a_colour_name_becomes_rgb(self):
        self.assertRegex(uc._rgb(self.page, self.system_colour(self.page)),
                         r"^#[0-9a-f]{6}$")

    def frame(self, bg=None):
        frame = tk.Frame(self.page, width=180, height=100)
        frame.pack_propagate(False)
        if bg:
            frame.configure(bg=bg)
        uc.apply(frame, "rounded-lg")
        frame.pack(pady=6)
        ROOT.update()
        uc._refresh_round(frame)          # what the debounced <Configure> runs
        ROOT.update()
        return frame

    def test_a_default_background_widget_rounds(self):
        # No bg class: the fill falls back to whatever Tk says the widget's
        # background is, which is a name rather than hex on Windows.
        frame = self.frame()
        self.assertRegex(frame._uc_round["fill"], r"^#[0-9a-f]{6}$")
        self.assertEqual(sorted(frame._uc_round["corners"]), ["ne", "nw", "se", "sw"])

    def test_a_widget_filled_with_a_system_colour_rounds(self):
        frame = self.frame(bg=self.system_colour(self.page))
        self.assertRegex(frame._uc_round["fill"], r"^#[0-9a-f]{6}$")
        for canvas in frame._uc_round["corners"].values():
            self.assertTrue(canvas.winfo_exists())

    def test_the_colour_behind_is_rgb_too(self):
        name = self.system_colour(self.page)
        holder = tk.Frame(self.page)
        holder.configure(bg=name)
        holder.pack(pady=6)
        label = tk.Label(holder, text="on a system colour")
        uc.apply(label, "bg-white rounded-lg")
        label.pack(pady=6)
        ROOT.update()
        self.assertRegex(label._uc_round["under"], r"^#[0-9a-f]{6}$")

    def test_a_border_colour_name_becomes_rgb(self):
        name = self.system_colour(self.page)
        label = tk.Label(self.page, text="bordered")
        uc.apply(label, "bg-white rounded-lg border")
        label.pack(pady=6)
        ROOT.update()
        label._uc_resolved["border_color"] = name
        uc._apply_round(label, label._uc_resolved)
        ROOT.update()
        self.assertRegex(label._uc_round["border"], r"^#[0-9a-f]{6}$")

    def test_masks_settle_on_the_first_real_geometry(self):
        window = tk.Toplevel(ROOT)
        window.geometry("320x220+0+0")
        page = tk.Frame(window)
        uc.apply(page, "bg-slate-100")
        page.pack(fill="both", expand=True)
        card = tk.Frame(page, width=200, height=120)
        card.pack_propagate(False)
        uc.apply(card, "bg-white rounded-xl")     # styled before it has a width
        card.pack(padx=10, pady=10)
        window.update()                            # first real geometry
        uc._refresh_round(card)                    # what the debounced <Configure> runs
        window.update()
        state = card._uc_round
        radius = state["radius"]
        self.assertEqual(radius, 12)
        for canvas in state["corners"].values():
            self.assertEqual((canvas.winfo_width(), canvas.winfo_height()),
                             (radius, radius))
        ne = state["corners"]["ne"]
        # A container's masks are its own children, so this is card-relative
        self.assertEqual(ne.winfo_x(), card.winfo_width() - radius)
        window.destroy()


class RoundBorderTests(unittest.TestCase):
    """One border, drawn by tkwind: native frames off, arcs and straight runs on."""

    def setUp(self):
        self.page = fresh()

    def label(self, classes="bg-white fg-slate-900 rounded-xl border border-slate-300"):
        widget = tk.Label(self.page, text="bordered")
        uc.apply(widget, classes)
        widget.pack(pady=6)
        ROOT.update()
        return widget

    def test_a_tk_widget_draws_no_native_frame(self):
        label = self.label()
        self.assertEqual(int(label.cget("bd")), 0)
        self.assertEqual(str(label.cget("relief")), "flat")
        self.assertEqual(int(label.cget("highlightthickness")), 0)

    def test_a_ttk_widget_draws_no_native_frame(self):
        button = ttk.Button(self.page, text="bordered")
        uc.apply(button, "bg-white fg-slate-700 rounded-xl border border-slate-300")
        button.pack(pady=6)
        ROOT.update()
        style = ttk.Style(button)
        name = button.cget("style")
        self.assertEqual(int(style.lookup(name, "borderwidth") or 0), 0)
        self.assertEqual(str(style.lookup(name, "relief")), "flat")

    def test_a_widget_without_rounded_keeps_its_own_border(self):
        label = self.label("bg-white fg-slate-900 border border-slate-300")
        self.assertNotEqual(int(label.cget("highlightthickness")), 0)

    def test_the_straight_runs_are_drawn_between_the_arcs(self):
        label = self.label()
        state = label._uc_round
        radius = state["radius"]
        mapped = {name: canvas for name, canvas in state["edges"].items()
                  if canvas.winfo_ismapped()}
        self.assertEqual(sorted(mapped), ["bottom", "left", "right", "top"])
        for canvas in mapped.values():
            self.assertEqual(str(canvas.cget("bg")), "#cbd5e1")     # slate-300
        # A label's masks live in its parent, so positions are relative to that
        origin_x, origin_y = label.winfo_x(), label.winfo_y()
        top = mapped["top"]
        self.assertEqual((top.winfo_x() - origin_x, top.winfo_y() - origin_y),
                         (radius, 0))
        self.assertEqual(top.winfo_width(), label.winfo_width() - 2 * radius)
        self.assertEqual(top.winfo_height(), 1)
        left = mapped["left"]
        self.assertEqual((left.winfo_x() - origin_x, left.winfo_y() - origin_y),
                         (0, radius))
        self.assertEqual(left.winfo_height(), label.winfo_height() - 2 * radius)

    def test_no_runs_without_a_border(self):
        label = self.label("bg-white rounded-xl")
        self.assertFalse(any(canvas.winfo_ismapped()
                             for canvas in label._uc_round["edges"].values()))

    def test_the_runs_go_when_the_border_goes(self):
        label = self.label()
        self.assertTrue(label._uc_round["edges"]["top"].winfo_ismapped())
        uc.apply(label, "")
        uc.apply(label, "bg-white rounded-xl")
        ROOT.update()
        self.assertFalse(label._uc_round["edges"]["top"].winfo_ismapped())


@unittest.skipIf(uc._Image is None, "Pillow is not installed")
class CornerImageTests(unittest.TestCase):
    """The mask itself: shape, colours, and the two painters."""

    def test_corner_pixels(self):
        image = uc._corner_image(16, 0, "#ffffff", "#f1f5f9", "#ffffff", "nw")
        self.assertEqual(image.size, (16, 16))
        # Outside the arc is the colour behind the widget, inside it is the fill
        self.assertEqual(image.getpixel((0, 0)), (241, 245, 249))
        self.assertEqual(image.getpixel((15, 15)), (255, 255, 255))

    def test_each_corner_is_mirrored(self):
        args = (16, 0, "#ffffff", "#f1f5f9", "#ffffff")
        spots = {"nw": (0, 0), "ne": (15, 0), "sw": (0, 15), "se": (15, 15)}
        for corner, spot in spots.items():
            image = uc._corner_image(*args, corner)
            self.assertEqual(image.getpixel(spot), (241, 245, 249), corner)
            self.assertEqual(image.getpixel((15 - spot[0], 15 - spot[1])),
                             (255, 255, 255), corner)

    def test_border_ring_is_in_the_border_colour(self):
        image = uc._corner_image(16, 2, "#ffffff", "#f1f5f9", "#2563eb", "nw")
        # The ring runs along the arc, so it crosses the diagonal a few pixels in
        diagonal = [image.getpixel((x, x)) for x in range(16)]
        blue = [p for p in diagonal if p[2] > 200 and p[0] < 120]
        self.assertTrue(blue, f"no border pixels on the diagonal: {diagonal}")
        # ... and the outside of the corner is the colour behind the widget
        self.assertEqual(image.getpixel((0, 0)), (241, 245, 249))
        self.assertEqual(image.getpixel((15, 15)), (255, 255, 255))

    def test_edges_are_antialiased(self):
        image = uc._corner_image(24, 0, "#ffffff", "#000000", "#ffffff", "nw")
        along = [image.getpixel((x, 0)) for x in range(24)]
        between = [p for p in along if p not in ((255, 255, 255), (0, 0, 0))]
        self.assertTrue(between, "no blended pixels along the arc")

    def test_canvas_fallback_draws_items(self):
        page = fresh()
        frame = tk.Frame(page, width=160, height=100)
        frame.pack_propagate(False)
        uc.apply(frame, "bg-white rounded-xl border border-slate-300")
        frame.pack()
        ROOT.update()
        previous = uc.ROUND_BACKEND
        uc.ROUND_BACKEND = "canvas"
        try:
            uc._apply_round(frame, frame._uc_resolved)
            for canvas in frame._uc_round["corners"].values():
                # The corner is the outside-the-arc polygon plus the border ring
                kinds = {canvas.type(item) for item in canvas.find_all()}
                self.assertEqual(kinds, {"polygon"})
                self.assertEqual(len(canvas.find_all()), 2)
        finally:
            uc.ROUND_BACKEND = previous
            uc._apply_round(frame, frame._uc_resolved)
        if previous == "image":
            for canvas in frame._uc_round["corners"].values():
                kinds = {canvas.type(item) for item in canvas.find_all()}
                self.assertEqual(kinds, {"image"})

    def test_backend_is_reported(self):
        self.assertIn(uc.rounded_backend(),
                      ("image", "canvas", "canvas-no-imagetk"))


class RoundPaddingTests(unittest.TestCase):
    """A rounded text widget gets the radius as padding, so the cut misses the text."""

    def setUp(self):
        self.page = fresh()

    def tearDown(self):
        uc.ROUND_PADDING = True

    def label(self, text="Tight", classes="bg-white fg-slate-900 rounded-xl"):
        widget = tk.Label(self.page, text=text)
        uc.apply(widget, classes)
        widget.pack(pady=6)
        ROOT.update()
        return widget

    def pad(self, widget):
        return uc._pixels(widget, "padx"), uc._pixels(widget, "pady")

    def ttk_pad(self, widget):
        """The padding a ttk widget got through its style, in pixels."""
        raw = widget.tk.call("ttk::style", "lookup", widget.cget("style"), "-padding")
        parts = [int(number) for number in re.findall(r"\d+", str(raw))] or [0]
        return parts[0], parts[-1]

    def assert_text_clears_the_masks(self, widget):
        """A mask is an opaque square of side r, so the text has to stay out of it."""
        radius = widget._uc_round["radius"]
        padx, pady = self.pad(widget)
        self.assertTrue(padx >= radius or pady >= radius,
                        f"text at ({padx}, {pady}) meets a {radius}px mask")

    def test_a_label_gets_the_radius_as_padding(self):
        label = self.label(classes="bg-white fg-slate-900 rounded-xl")
        self.assertEqual(self.pad(label), (12, 12))
        self.assertEqual(label._uc_round["radius"], 12)

    def test_a_classic_button_gets_the_radius_as_padding(self):
        button = tk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white rounded-lg")
        button.pack(pady=6)
        ROOT.update()
        self.assertEqual(self.pad(button), (8, 8))

    def test_a_ttk_button_gets_the_radius_through_its_style(self):
        button = ttk.Button(self.page, text="Save")
        uc.apply(button, "bg-emerald-600 fg-white rounded-xl")
        button.pack(pady=6)
        ROOT.update()
        self.assertEqual(self.ttk_pad(button), (12, 12))

    def test_generous_padding_is_left_alone(self):
        label = self.label(classes="bg-white rounded-lg px-6 py-6")
        self.assertEqual(self.pad(label), (24, 24))

    def test_padding_is_only_ever_raised(self):
        label = self.label(classes="bg-white rounded-3xl")
        self.assertEqual(self.pad(label), (24, 24))
        uc.apply(label, "bg-white rounded-3xl p-2")
        ROOT.update()
        self.assertEqual(self.pad(label), (24, 24))

    def test_the_switch_keeps_your_own_padding(self):
        uc.ROUND_PADDING = False
        label = self.label(classes="bg-white rounded-xl")
        self.assertEqual(self.pad(label), (1, 1))
        uc.ROUND_PADDING = True
        uc.apply(label, "bg-white rounded-xl")
        ROOT.update()
        self.assertEqual(self.pad(label), (12, 12))

    def test_removing_the_radius_puts_the_padding_back(self):
        label = self.label(classes="bg-white rounded-xl")
        self.assertEqual(self.pad(label), (12, 12))
        uc.apply(label, "")
        ROOT.update()
        self.assertEqual(self.pad(label), (1, 1))
        self.assertIsNone(getattr(label, "_uc_round", None))

    def test_a_container_keeps_its_own_padding(self):
        frame = tk.Frame(self.page, width=160, height=100)
        frame.pack_propagate(False)
        uc.apply(frame, "bg-white rounded-3xl p-2")
        frame.pack(pady=6)
        ROOT.update()
        self.assertEqual(self.pad(frame), (8, 8))

    def test_a_label_without_a_radius_is_untouched(self):
        label = self.label(classes="bg-white fg-slate-900 p-1")
        self.assertEqual(self.pad(label), (4, 4))

    def test_the_text_clears_the_masks(self):
        for classes in ("bg-white rounded-xl", "bg-white rounded-3xl",
                        "bg-white rounded-full", "bg-white rounded-sm"):
            label = self.label(classes="bg-white fg-slate-900 " + classes)
            self.assert_text_clears_the_masks(label)
            label.destroy()

    def test_a_pill_keeps_its_height_and_widens_instead(self):
        label = self.label(classes="bg-sky-100 fg-sky-700 text-xs px-3 py-1 rounded-full")
        radius = label._uc_round["radius"]
        padx, pady = self.pad(label)
        self.assertEqual(pady, 4)                 # the vertical padding is yours
        self.assertGreaterEqual(padx, radius)     # the ends are cleared sideways
        self.assert_text_clears_the_masks(label)

    def test_a_tiny_widget_with_rounded_full_clamps_the_radius(self):
        label = tk.Label(self.page, text="8")
        uc.apply(label, "bg-slate-900 fg-white rounded-full")
        label.pack(pady=6)
        ROOT.update()
        radius = label._uc_round["radius"]
        self.assertLessEqual(radius, min(label.winfo_width(), label.winfo_height()) // 2)
        self.assert_text_clears_the_masks(label)

    def test_rounded_full_follows_the_widget_when_it_grows(self):
        box = tk.Frame(self.page, width=80, height=60)
        box.pack_propagate(False)
        uc.apply(box, "bg-slate-200")
        box.pack(pady=6)
        label = tk.Label(box, text="8")
        uc.apply(label, "bg-white rounded-full")
        label.pack(fill="both", expand=True)
        ROOT.update()
        small = label._uc_round["radius"], self.pad(label)[0]
        box.configure(width=240, height=120)
        ROOT.update()
        uc._refresh_round(label)          # what the debounced <Configure> calls
        ROOT.update()
        large = label._uc_round["radius"], self.pad(label)[0]
        self.assertGreater(large[0], small[0])
        self.assertGreaterEqual(large[1], large[0])
        self.assert_text_clears_the_masks(label)


class MissingImageTkTests(unittest.TestCase):
    """Pillow without ImageTk has to say so, once, and keep working."""

    def setUp(self):
        self.page = fresh()

    def test_it_warns_once_and_names_the_cause(self):
        previous, warned = uc.ROUND_BACKEND, uc._IMAGETK_WARNED
        uc.ROUND_BACKEND, uc._IMAGETK_WARNED = "canvas-no-imagetk", False
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                first = tk.Frame(self.page, width=120, height=60)
                first.pack_propagate(False)
                uc.apply(first, "bg-white rounded-lg")
                first.pack()
                second = tk.Frame(self.page, width=120, height=60)
                second.pack_propagate(False)
                uc.apply(second, "bg-white rounded-lg")
                second.pack()
                ROOT.update()
            self.assertEqual(len(caught), 1, [str(w.message) for w in caught])
            message = str(caught[0].message)
            self.assertIn("ImageTk", message)
            self.assertIn("python3-pil.imagetk", message)
            # ... and the corners are still drawn, with Canvas items
            for canvas in first._uc_round["corners"].values():
                kinds = {canvas.type(item) for item in canvas.find_all()}
                self.assertIn("polygon", kinds)
        finally:
            uc.ROUND_BACKEND, uc._IMAGETK_WARNED = previous, warned

    def test_the_backend_name_tells_the_two_apart(self):
        previous = uc.ROUND_BACKEND
        try:
            uc.ROUND_BACKEND = "canvas-no-imagetk"
            self.assertEqual(uc.rounded_backend(), "canvas-no-imagetk")
            uc.ROUND_BACKEND = "canvas"
            self.assertEqual(uc.rounded_backend(), "canvas")
        finally:
            uc.ROUND_BACKEND = previous


class InteractionTests(unittest.TestCase):
    """Hover repaints the corners, and the widget underneath still works."""

    def setUp(self):
        self.page = fresh()

    def test_hover_changes_the_mask_colour(self):
        button = tk.Button(self.page, text="Press")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2 rounded-lg hover-bg-blue-700")
        button.pack(pady=10)
        ROOT.update()
        corner = button._uc_round["corners"]["nw"]
        self.assertEqual(str(corner.cget("bg")), "#2563eb")
        enter, leave = button._uc_hover
        enter()
        self.assertEqual(str(corner.cget("bg")), "#1d4ed8")
        leave()
        self.assertEqual(str(corner.cget("bg")), "#2563eb")

    def test_hover_survives_the_pointer_being_inside(self):
        label = tk.Label(self.page, text="pill")
        uc.apply(label, "bg-white px-3 py-1 rounded-full hover-bg-slate-100")
        label.pack(pady=10)
        ROOT.update()
        calls = []
        label._uc_hover = (lambda: calls.append("in"), lambda: calls.append("out"))
        # Moving onto a corner mask sends the widget a Leave with the pointer still
        # inside it; that must not undo the hover.
        inside = uc._pointer_inside
        uc._pointer_inside = lambda _widget: True
        try:
            uc._hover_leave(label)
        finally:
            uc._pointer_inside = inside
        self.assertEqual(calls, [])
        uc._pointer_inside = lambda _widget: False
        try:
            uc._hover_leave(label)
        finally:
            uc._pointer_inside = inside
        self.assertEqual(calls, ["out"])

    def test_click_on_a_mask_reaches_the_widget(self):
        pressed = []
        button = tk.Button(self.page, text="Press")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2 rounded-lg")
        button.bind("<Button-1>", lambda _event: pressed.append(1))
        button.pack(pady=10)
        ROOT.update()
        corner = button._uc_round["corners"]["nw"]
        corner.event_generate("<Button-1>", x=1, y=1)
        ROOT.update()
        self.assertEqual(pressed, [1])


class MarginParseTests(unittest.TestCase):
    """m-*, space-* and the axis split of gap-* in a class string."""

    def test_margin_on_all_four_sides(self):
        style = uc.parse("m-4")
        for key in ("mt", "mr", "mb", "ml"):
            self.assertEqual(style[key], 16)

    def test_margin_sides_override_one_at_a_time(self):
        style = uc.parse("m-4 mt-1 ml-0")
        self.assertEqual(style["mt"], 4)
        self.assertEqual(style["ml"], 0)
        self.assertEqual(style["mr"], 16)
        self.assertEqual(style["mb"], 16)

    def test_margin_axes(self):
        style = uc.parse("mx-2 my-6")
        self.assertEqual((style["ml"], style["mr"]), (8, 8))
        self.assertEqual((style["mt"], style["mb"]), (24, 24))

    def test_auto_margins(self):
        style = uc.parse("mx-auto")
        self.assertEqual((style["ml"], style["mr"]), ("auto", "auto"))
        self.assertNotIn("mt", style)

    def test_arbitrary_margin(self):
        style = uc.parse("m-[13] mt-[1.5rem]")
        self.assertEqual(style["mr"], 13)
        self.assertEqual(style["mt"], 24)

    def test_margin_is_not_padding(self):
        style = uc.parse("p-4 m-2")
        self.assertEqual((style["padx"], style["pady"]), (16, 16))
        self.assertEqual(style["mt"], 8)

    def test_space_and_gap_axes(self):
        self.assertEqual(uc.parse("space-x-4")["space_x"], 16)
        self.assertEqual(uc.parse("space-y-1.5")["space_y"], 6)
        self.assertEqual(uc.parse("gap-x-2")["gap_x"], 8)
        self.assertEqual(uc.parse("gap-y-3")["gap_y"], 12)
        self.assertEqual(uc.parse("gap-4")["gap"], 16)

    def test_a_negative_margin_is_rejected(self):
        # Tk refuses a negative pad, so the class is refused rather than half applied
        with self.assertRaises(uc.UnknownUtility):
            uc.parse("-mt-2")

    def test_a_step_off_the_scale_is_rejected(self):
        with self.assertRaises(uc.UnknownUtility):
            uc.parse("m-13")


class MarginTests(unittest.TestCase):
    """m-* and the auto margins, as the geometry manager receives them."""

    def setUp(self):
        self.page = fresh()

    def pads(self, widget):
        info = widget.pack_info() if widget.winfo_manager() == "pack" else widget.grid_info()
        return (uc._pad_pair(info["padx"]), uc._pad_pair(info["pady"]))

    def test_a_margin_on_pack(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "m-4")
        label.pack()
        ROOT.update()
        self.assertEqual(self.pads(label), ((16, 16), (16, 16)))

    def test_each_side_lands_on_its_own_edge(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "mt-2 mb-4 ml-1 mr-3")
        label.pack()
        ROOT.update()
        self.assertEqual(self.pads(label), ((4, 12), (8, 16)))

    def test_a_margin_on_grid(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "m-3")
        label.grid(row=0, column=0)
        ROOT.update()
        self.assertEqual(self.pads(label), ((12, 12), (12, 12)))
        self.assertEqual((label.winfo_x(), label.winfo_y()), (12, 12))

    def test_your_own_padding_is_kept_and_the_margin_adds_to_it(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "mx-2")
        label.pack(padx=10)
        ROOT.update()
        self.assertEqual(self.pads(label)[0], (18, 18))

    def test_a_margin_reaches_a_widget_packed_before_it_was_styled(self):
        label = tk.Label(self.page, text="hi")
        label.pack()
        ROOT.update()
        uc.apply(label, "m-2")
        ROOT.update()
        self.assertEqual(self.pads(label), ((8, 8), (8, 8)))

    def test_a_breakpoint_can_turn_a_margin_on_and_off(self):
        label = tk.Label(self.page, text="hi")
        ROOT._uc_width = 800
        uc.apply(label, "md:m-4")
        label.pack()
        ROOT.update()
        self.assertEqual(self.pads(label)[0], (16, 16))
        ROOT._uc_width = 700
        uc._refresh(ROOT)
        ROOT.update()
        self.assertEqual(self.pads(label)[0], (0, 0))

    def test_an_auto_margin_centres_without_padding(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "mx-auto")
        label.pack()
        ROOT.update()
        self.assertEqual(self.pads(label)[0], (0, 0))
        self.assertEqual(label.pack_info()["anchor"], "n")

    def test_an_auto_margin_in_a_grid_only_means_no_padding(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "my-auto")
        label.grid(row=0, column=0)
        ROOT.update()
        self.assertEqual(self.pads(label)[1], (0, 0))
        self.assertEqual(label.grid_info()["sticky"], "")


class SiblingSpacingTests(unittest.TestCase):
    """space-* and gap-* between children, inside a flex container and outside."""

    def setUp(self):
        self.page = fresh()

    def side(self, widget, which):
        info = widget.pack_info()
        return uc._pad_pair(info[which])

    def test_space_x_between_children_in_a_row(self):
        row = tk.Frame(self.page)
        uc.apply(row, "space-x-2")
        row.pack()
        children = []
        for name in ("one", "two", "three"):
            child = tk.Label(row, text=name)
            child.pack(side="left")
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "padx") for c in children],
                         [(0, 0), (8, 0), (8, 0)])

    def test_space_y_between_stacked_children(self):
        column = tk.Frame(self.page)
        uc.apply(column, "space-y-2")
        column.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(column, text=name)
            child.pack()
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "pady") for c in children],
                         [(0, 0), (8, 0)])

    def test_space_reaches_children_added_after_the_class(self):
        row = tk.Frame(self.page)
        uc.apply(row, "space-x-4")
        row.pack()
        ROOT.update()
        late = tk.Label(row, text="late")
        late.pack(side="left")
        first = tk.Label(row, text="first")
        first.pack(side="left")
        ROOT.update()
        ROOT.update_idletasks()
        self.assertEqual(self.side(late, "padx"), (0, 0))
        self.assertEqual(self.side(first, "padx"), (16, 0))

    def test_gap_spaces_a_plain_stack(self):
        column = tk.Frame(self.page)
        uc.apply(column, "gap-2")
        column.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(column, text=name)
            uc.apply(child, "bg-white")
            child.pack()
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "pady") for c in children],
                         [(0, 0), (8, 0)])

    def test_gap_spaces_a_plain_row(self):
        row = tk.Frame(self.page)
        uc.apply(row, "gap-3")
        row.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(row, text=name)
            uc.apply(child, "bg-white")
            child.pack(side="left")
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "padx") for c in children],
                         [(0, 0), (12, 0)])

    def test_gap_x_does_nothing_in_a_stack(self):
        column = tk.Frame(self.page)
        uc.apply(column, "gap-x-4")
        column.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(column, text=name)
            uc.apply(child, "bg-white")
            child.pack()
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "padx") for c in children], [(0, 0), (0, 0)])

    def test_gap_lands_between_grid_rows_and_columns(self):
        grid = tk.Frame(self.page)
        grid.pack()
        cells = {}
        for row in range(2):
            for column in range(2):
                cell = tk.Label(grid, text="cell")
                uc.apply(cell, "bg-white")
                cell.grid(row=row, column=column)
                cells[(row, column)] = cell
        uc.apply(grid, "gap-3")
        ROOT.update()
        def pads(cell):
            info = cell.grid_info()
            return (uc._pad_pair(info["padx"]), uc._pad_pair(info["pady"]))
        self.assertEqual(pads(cells[(0, 0)]), ((0, 0), (0, 0)))
        self.assertEqual(pads(cells[(0, 1)]), ((12, 0), (0, 0)))
        self.assertEqual(pads(cells[(1, 0)]), ((0, 0), (12, 0)))
        self.assertEqual(pads(cells[(1, 1)]), ((12, 0), (12, 0)))

    def test_taking_the_gap_away_takes_the_padding_away(self):
        column = tk.Frame(self.page)
        uc.apply(column, "gap-2")
        column.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(column, text=name)
            uc.apply(child, "bg-white")
            child.pack()
            children.append(child)
        ROOT.update()
        self.assertEqual(self.side(children[1], "pady"), (8, 0))
        uc.apply(column, "")
        ROOT.update()
        self.assertEqual(self.side(children[1], "pady"), (0, 0))

    def test_a_margin_and_a_gap_add_up(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row gap-2")
        row.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(row, text=name)
            uc.apply(child, "m-1")
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "padx") for c in children],
                         [(4, 4), (12, 4)])

    def test_gap_x_in_a_flex_row(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row gap-x-3")
        row.pack()
        children = []
        for name in ("one", "two", "three"):
            child = tk.Label(row, text=name)
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "padx") for c in children],
                         [(0, 0), (12, 0), (12, 0)])

    def test_space_adds_to_a_flex_gap(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row gap-2 space-x-2")
        row.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(row, text=name)
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        self.assertEqual([self.side(c, "padx") for c in children],
                         [(0, 0), (16, 0)])

    def test_a_breakpoint_can_change_the_gap(self):
        row = tk.Frame(self.page)
        ROOT._uc_width = 800
        uc.apply(row, "flex flex-row gap-2 md:gap-4")
        row.pack()
        children = []
        for name in ("one", "two"):
            child = tk.Label(row, text=name)
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        self.assertEqual(self.side(children[1], "padx"), (16, 0))
        ROOT._uc_width = 700
        uc._refresh(ROOT)
        ROOT.update()
        self.assertEqual(self.side(children[1], "padx"), (8, 0))

    def test_a_wrapped_row_keeps_child_margins(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-wrap gap-2 w-full bg-white")
        row.pack(fill="x")
        children = []
        for name in ("one", "two", "three"):
            child = tk.Label(row, text=name)
            uc.apply(child, "m-1 px-2")
            children.append(child)
        ROOT.update()
        uc._wrap_layout(row, row._tkwind_flex, 400)
        ROOT.update()
        self.assertEqual([child.winfo_x() for child in children][0], 4)
        for first, second in zip(children, children[1:]):
            self.assertEqual(second.winfo_x() - first.winfo_x(),
                             first.winfo_reqwidth() + 16)


class SecondRootTests(unittest.TestCase):
    """A font belongs to one interpreter, and a second window must get its own."""

    def test_underline_survives_a_second_root(self):
        from tkinter import font as tkfont
        first = tk.Tk()
        label = tk.Label(first, text="hi")
        uc.apply(label, "bg-white underline text-sm")
        first.update()
        self.assertEqual(
            tkfont.Font(root=first, font=label.cget("font")).actual("underline"), 1)
        first.destroy()

        second = tk.Tk()
        try:
            other = tk.Label(second, text="hi")
            uc.apply(other, "bg-white underline text-sm")
            second.update()
            font = tkfont.Font(root=second, font=other.cget("font"))
            self.assertEqual(font.actual("underline"), 1)
            self.assertEqual(font.actual("size"), 10)
        finally:
            second.destroy()


class StateBreakpointTests(unittest.TestCase):
    """A state class inside a breakpoint is a state, not a plain class."""

    def setUp(self):
        self.page = fresh()

    def test_a_hover_inside_a_breakpoint_is_a_hover(self):
        style = uc.parse("bg-white md:hover-bg-blue-700")
        resolved = uc._resolve(style, 800)
        self.assertEqual(resolved["bg"], "#ffffff")
        self.assertEqual(resolved["states"]["hover"]["bg"], "#1d4ed8")
        self.assertNotIn("states", uc._resolve(style, 700))

    def test_a_state_inside_a_breakpoint_adds_to_the_one_outside(self):
        style = uc.parse("hover-bg-slate-100 md:hover-bg-blue-700")
        self.assertEqual(uc._resolve(style, 800)["states"]["hover"]["bg"], "#1d4ed8")
        self.assertEqual(uc._resolve(style, 700)["states"]["hover"]["bg"], "#f1f5f9")

    def test_a_disabled_inside_a_breakpoint_stays_disabled(self):
        style = uc.parse("md:disabled-bg-slate-300")
        self.assertEqual(uc._resolve(style, 800)["states"]["disabled"]["bg"], "#cbd5e1")
        self.assertNotIn("bg", uc._resolve(style, 800))

    def test_a_widget_keeps_its_background_at_the_breakpoint(self):
        label = tk.Label(self.page, text="hi")
        ROOT._uc_width = 800
        uc.apply(label, "bg-white md:hover-bg-blue-700")
        label.pack()
        ROOT.update()
        self.assertEqual(label.cget("bg"), "#ffffff")
        self.assertIsNotNone(getattr(label, "_uc_hover", None))


class FlexBreakpointTests(unittest.TestCase):
    """A flex class that stops applying has to stop laying the children out."""

    def setUp(self):
        self.page = fresh()

    def test_md_flex_gives_the_children_back_when_the_window_narrows(self):
        row = tk.Frame(self.page)
        ROOT._uc_width = 800
        uc.apply(row, "md:flex md:flex-row")
        row.pack(fill="x")
        children = []
        for name in range(2):
            child = tk.Label(row, text=str(name))
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        self.assertGreater(children[1].winfo_x(), children[0].winfo_x())
        ROOT._uc_width = 700
        uc._refresh(ROOT)
        ROOT.update()
        self.assertIsNone(getattr(row, "_tkwind_flex", None))
        self.assertGreater(children[1].winfo_y(), children[0].winfo_y())

    def test_a_wrapped_row_gives_the_children_back(self):
        row = tk.Frame(self.page)
        ROOT._uc_width = 800
        uc.apply(row, "md:flex md:flex-wrap w-full")
        row.pack(fill="x")
        children = []
        for name in range(3):
            child = tk.Label(row, text=str(name))
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        ROOT._uc_width = 700
        uc._refresh(ROOT)
        ROOT.update()
        self.assertIsNone(getattr(row, "_tkwind_flex", None))
        for child in children:
            self.assertEqual(child.winfo_manager(), "pack")


class FlexOrderTests(unittest.TestCase):
    """order-* has to hold however the children arrived."""

    def setUp(self):
        self.page = fresh()

    def test_order_last_survives_a_sibling_added_afterwards(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row")
        row.pack(fill="x")
        first = tk.Label(row, text="1")
        uc.apply(first, "order-last bg-white")
        second = tk.Label(row, text="2")
        uc.apply(second, "bg-white")
        ROOT.update()
        self.assertGreater(first.winfo_x(), second.winfo_x())

    def test_order_first_survives_a_sibling_added_afterwards(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row")
        row.pack(fill="x")
        first = tk.Label(row, text="1")
        uc.apply(first, "bg-white")
        second = tk.Label(row, text="2")
        uc.apply(second, "order-first bg-white")
        ROOT.update()
        self.assertLess(second.winfo_x(), first.winfo_x())


class FlexDestroyTests(unittest.TestCase):
    """What a row looks like after one of its children goes away."""

    def setUp(self):
        self.page = fresh()

    def row(self, classes, count=3):
        row = tk.Frame(self.page)
        uc.apply(row, classes)
        row.pack(fill="x")
        children = []
        for name in range(count):
            child = tk.Label(row, text=str(name))
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        return row, children

    def settle(self):
        ROOT.update()
        ROOT.update()

    def test_the_gap_moves_off_the_child_that_is_now_first(self):
        row, children = self.row("flex flex-row gap-2")
        self.assertEqual(uc._pad_pair(children[1].pack_info()["padx"]), (8, 0))
        children[0].destroy()
        self.settle()
        self.assertEqual(uc._pad_pair(children[1].pack_info()["padx"]), (0, 0))
        self.assertEqual(uc._pad_pair(children[2].pack_info()["padx"]), (8, 0))

    def test_a_centred_row_stays_centred(self):
        row, children = self.row("flex flex-row justify-center w-full", count=3)
        children[-1].destroy()
        self.settle()
        left = children[0].winfo_x()
        right = row.winfo_width() - (children[1].winfo_x() + children[1].winfo_width())
        self.assertLessEqual(abs(left - right), 2)

    def test_destroying_the_container_does_not_raise(self):
        row, children = self.row("flex flex-row gap-2")
        row.destroy()
        self.settle()


class FlexJustifyTests(unittest.TestCase):
    """Where justify-* puts the children of a row."""

    def setUp(self):
        self.page = fresh()

    def row(self, classes, count=2):
        row = tk.Frame(self.page)
        uc.apply(row, classes)
        row.pack(fill="x")
        children = []
        for name in range(count):
            child = tk.Label(row, text=str(name))
            uc.apply(child, "bg-white")
            children.append(child)
        ROOT.update()
        return row, children

    def test_justify_center_keeps_the_children_together(self):
        row, children = self.row("flex flex-row justify-center w-full")
        self.assertEqual(children[1].winfo_x(),
                         children[0].winfo_x() + children[0].winfo_width())
        left = children[0].winfo_x()
        right = row.winfo_width() - (children[-1].winfo_x() + children[-1].winfo_width())
        self.assertLessEqual(abs(left - right), 2)

    def test_justify_end_pushes_them_to_the_far_edge(self):
        row, children = self.row("flex flex-row justify-end w-full")
        right = row.winfo_width() - (children[-1].winfo_x() + children[-1].winfo_width())
        self.assertLessEqual(right, 2)

    def test_justify_between_spreads_the_children(self):
        row, children = self.row("flex flex-row justify-between w-full", count=3)
        self.assertLessEqual(children[0].winfo_x(), 2)
        right = row.winfo_width() - (children[-1].winfo_x() + children[-1].winfo_width())
        self.assertLessEqual(right, 2)
        self.assertGreater(children[1].winfo_x(), children[0].winfo_width() + 10)


class RestyleTests(unittest.TestCase):
    """A second class string adds to the first, it does not replace it."""

    def setUp(self):
        self.page = fresh()

    def test_a_class_written_again_takes_the_later_value(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-slate-500")
        ROOT.update()
        self.assertEqual(label.cget("bg"), "#64748b")
        uc.apply(label, "bg-slate-300")
        ROOT.update()
        self.assertEqual(label.cget("bg"), "#cbd5e1")

    def test_a_class_the_second_string_does_not_mention_stays(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-slate-500 p-4")
        ROOT.update()
        uc.apply(label, "px-[100]")
        ROOT.update()
        self.assertEqual(label.cget("bg"), "#64748b")
        self.assertEqual(uc._pixels(label, "padx"), 100)
        self.assertEqual(uc._pixels(label, "pady"), 16)

    def test_one_side_of_a_family_leaves_the_other_side_alone(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "p-4")
        ROOT.update()
        uc.apply(label, "px-2")
        ROOT.update()
        self.assertEqual(uc._pixels(label, "padx"), 8)
        self.assertEqual(uc._pixels(label, "pady"), 16)

    def test_a_hover_survives_a_later_apply(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white hover-bg-slate-100")
        label.pack()
        ROOT.update()
        uc.apply(label, "fg-slate-900")
        ROOT.update()
        self.assertIsNotNone(getattr(label, "_uc_hover", None))
        enter, leave = label._uc_hover
        enter()
        self.assertEqual(label.cget("bg"), "#f1f5f9")
        leave()
        self.assertEqual(label.cget("bg"), "#ffffff")
        self.assertEqual(label.cget("fg"), "#0f172a")

    def test_a_breakpoint_turns_off_a_class_from_an_earlier_apply(self):
        label = tk.Label(self.page, text="hi")
        default_bg = str(label.cget("bg"))
        ROOT._uc_width = 800
        uc.apply(label, "md:bg-slate-900")
        ROOT.update()
        self.assertEqual(label.cget("bg"), "#0f172a")
        uc.apply(label, "fg-red-500")
        ROOT.update()
        self.assertEqual(label.cget("bg"), "#0f172a")
        ROOT._uc_width = 700
        uc._refresh(ROOT)
        ROOT.update()
        self.assertEqual(str(label.cget("bg")), default_bg)
        self.assertEqual(label.cget("fg"), "#ef4444")

    def test_an_empty_class_string_puts_the_widget_back(self):
        label = tk.Label(self.page, text="hi")
        before = (str(label.cget("bg")), str(label.cget("font")))
        uc.apply(label, "bg-white text-xl")
        ROOT.update()
        uc.apply(label, "")
        ROOT.update()
        self.assertEqual((str(label.cget("bg")), str(label.cget("font"))), before)


class TtkWidgetTests(unittest.TestCase):
    """ttk widgets whose layout lives under an oriented style name."""

    def setUp(self):
        self.page = fresh()

    def test_a_progressbar_can_be_styled(self):
        bar = ttk.Progressbar(self.page)
        uc.apply(bar, "bg-blue-600 px-2 py-1")
        bar.pack()
        ROOT.update()
        self.assertTrue(bar.cget("style").endswith("TProgressbar"))

    def test_a_horizontal_and_a_vertical_scale_can_be_styled(self):
        for orient in ("horizontal", "vertical"):
            scale = ttk.Scale(self.page, orient=orient)
            uc.apply(scale, "bg-slate-300")
            scale.pack()
            ROOT.update()
            self.assertIn(orient.capitalize() + ".", scale.cget("style"))

    def test_a_scale_can_be_styled_twice(self):
        scale = ttk.Scale(self.page)
        uc.apply(scale, "bg-slate-300")
        ROOT.update()
        uc.apply(scale, "bg-slate-500")
        ROOT.update()
        self.assertEqual(scale.cget("style").count("UC"), 1)

    def test_a_dropped_cursor_class_is_cleared(self):
        button = ttk.Button(self.page, text="go")
        uc.apply(button, "bg-blue-600 cursor-pointer")
        ROOT.update()
        self.assertEqual(str(button.cget("cursor")), "hand2")
        uc.apply(button, "")
        ROOT.update()
        self.assertEqual(str(button.cget("cursor")), "")

    def test_a_widget_keeps_its_own_style_in_front(self):
        button = ttk.Button(self.page, text="go")
        ttk.Style(button).configure("Custom.TButton", background="#123456")
        button.configure(style="Custom.TButton")
        uc.apply(button, "bg-blue-600 fg-white")
        ROOT.update()
        self.assertTrue(button.cget("style").endswith("Custom.TButton"))


class TruncateTests(unittest.TestCase):
    """truncate only applies to a widget that has text of its own."""

    def setUp(self):
        self.page = fresh()

    def test_a_widget_without_text_is_left_alone(self):
        for widget in (tk.Frame(self.page), tk.Canvas(self.page),
                       tk.Text(self.page, height=1), ttk.Treeview(self.page)):
            uc.apply(widget, "truncate")          # must not raise
            self.assertFalse(getattr(widget, "_uc_truncate_bound", False),
                             widget.winfo_class())

    def test_a_label_is_shortened_to_fit(self):
        label = tk.Label(self.page, text="a very long label that will not fit here",
                         width=10)
        uc.apply(label, "truncate bg-white")
        label.pack()
        ROOT.update()
        ROOT.update()
        self.assertTrue(label.cget("text").endswith("..."))
        self.assertLess(len(label.cget("text")), 28)

    def test_a_destroyed_label_does_not_raise_in_the_queued_callback(self):
        label = tk.Label(self.page, text="x" * 60, width=6)
        uc.apply(label, "truncate")
        label.destroy()
        ROOT.update()


class FocusStateTests(unittest.TestCase):
    """focus-* is a state like hover: the widget changes while it holds the keyboard."""

    def setUp(self):
        self.page = fresh()

    def test_focus_changes_the_background_and_gives_it_back(self):
        button = tk.Button(self.page, text="Press")
        uc.apply(button, "bg-blue-600 fg-white focus-bg-blue-800")
        button.pack(pady=10)
        ROOT.update()
        self.assertEqual(button.cget("bg"), "#2563eb")
        on, off = button._uc_focus
        on()
        self.assertEqual(button.cget("bg"), "#1e40af")
        off()
        self.assertEqual(button.cget("bg"), "#2563eb")

    def test_focus_and_hover_stack(self):
        button = tk.Button(self.page, text="Press")
        uc.apply(button, "bg-white hover-bg-slate-100 focus-bg-blue-600 focus-fg-white")
        button.pack()
        ROOT.update()
        enter, leave = button._uc_hover
        on, off = button._uc_focus
        on()
        enter()
        # the hover colour sits on top of the focus colour while both are on
        self.assertEqual(button.cget("bg"), "#f1f5f9")
        leave()
        self.assertEqual(button.cget("bg"), "#2563eb")
        off()
        self.assertEqual(button.cget("bg"), "#ffffff")

    def test_a_ttk_button_gets_a_style_of_its_own_for_focus(self):
        button = ttk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white focus-bg-blue-800")
        button.pack()
        ROOT.update()
        base = button.cget("style")
        on, off = button._uc_focus
        on()
        focused = button.cget("style")
        self.assertNotEqual(base, focused)
        self.assertEqual(ttk.Style(button).lookup(focused, "background"), "#1e40af")
        off()
        self.assertEqual(button.cget("style"), base)

    def test_a_parent_does_not_take_focus_from_its_child(self):
        frame = tk.Frame(self.page)
        uc.apply(frame, "bg-white focus-bg-slate-300 p-2")
        frame.pack()
        entry = tk.Entry(frame)
        entry.pack()
        ROOT.update()
        # Tk sends FocusIn to the parents too, so the widget that holds the
        # keyboard is the one to ask, and the frame must stay as it is
        uc._focus_enter(frame)
        self.assertEqual(frame.cget("bg"), "#ffffff")
        uc._set_state(frame, "focus", True)
        self.assertEqual(frame.cget("bg"), "#cbd5e1")

    def test_focus_arrives_from_the_keyboard_itself(self):
        button = tk.Button(self.page, text="Press")
        uc.apply(button, "bg-white focus-bg-slate-900")
        button.pack()
        ROOT.update()
        ROOT.focus_force()
        ROOT.update()
        button.focus_set()
        ROOT.update()
        if button.focus_get() is not button:  # a window manager that gives no focus
            self.skipTest("no keyboard focus to give in this environment")
        self.assertEqual(button.cget("bg"), "#0f172a")

    def test_dropping_the_class_drops_the_binding(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white focus-bg-slate-200")
        self.assertIsNotNone(label._uc_focus)
        uc.apply(label, "")
        self.assertIsNone(label._uc_focus)


class DescribeTests(unittest.TestCase):
    """describe() says what a widget looks like in words a person can listen to."""

    def setUp(self):
        self.page = fresh()

    def tearDown(self):
        ROOT._uc_width = None

    def test_a_colour_is_named_and_then_described(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-slate-500 fg-white")
        ROOT.update()
        text = uc.describe(label)
        self.assertIn("Background slate-500, a mid grey-blue.", text)
        self.assertIn("Text white.", text)

    def test_padding_says_which_sides(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "p-4")
        ROOT.update()
        self.assertIn("16 pixels of padding on all sides.", uc.describe(label))
        uc.apply(label, "px-2")
        ROOT.update()
        self.assertIn("Padding of 8 pixels on the left and right and 16 pixels above "
                      "and below.", uc.describe(label))

    def test_size_and_weight_and_corners(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "text-xl font-bold rounded-lg")
        ROOT.update()
        text = uc.describe(label)
        self.assertIn("Text at 20 pixels, bold.", text)
        self.assertIn("Rounded corners, 8 pixel radius.", text)

    def test_a_border_names_its_colour(self):
        frame = tk.Frame(self.page)
        uc.apply(frame, "bg-white border border-slate-200")
        frame.pack()
        ROOT.update()
        self.assertIn("A 1 pixel border in slate-200, a light grey-blue.",
                      uc.describe(frame))

    def test_a_colour_outside_the_theme_is_described_in_words(self):
        text = uc.describe_classes("bg-[#1da1f2]")
        self.assertIn("#1da1f2", text)
        self.assertIn("blue", text)

    def test_every_state_says_what_changes(self):
        button = tk.Button(self.page, text="Press")
        uc.apply(button, "bg-white hover-bg-slate-100 focus-bg-blue-600 focus-fg-white")
        button.pack()
        ROOT.update()
        text = uc.describe(button)
        self.assertIn("When the pointer is over it, the background becomes slate-100, "
                      "a very light grey-blue.", text)
        self.assertIn("When it has keyboard focus, the background becomes blue-600, "
                      "a deep blue and the text colour becomes white.", text)

    def test_a_state_only_ttk_can_show_says_so(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white disabled-bg-slate-300")
        ROOT.update()
        self.assertIn("Only ttk widgets show that one.", uc.describe(label))

    def test_the_widget_says_what_it_is_and_what_it_reads(self):
        button = ttk.Button(self.page, text="Save changes")
        uc.apply(button, "bg-blue-600 fg-white")
        button.pack()
        ROOT.update()
        self.assertTrue(uc.describe(button).startswith(
            'A ttk button reading "Save changes".'))

    def test_a_container_says_how_its_children_sit(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row justify-center gap-2 bg-white")
        row.pack()
        ROOT.update()
        self.assertIn("Its children sit in a row, centred, with 8 pixels between them.",
                      uc.describe(row))

    def test_lines_gives_one_sentence_per_line(self):
        lines = uc.describe_classes("bg-slate-900 fg-white p-2", lines=True)
        self.assertIsInstance(lines, list)
        self.assertEqual(lines[0], "Background slate-900, a very dark grey-blue.")
        self.assertIn("Text white.", lines)

    def test_margins_say_which_sides(self):
        self.assertEqual(uc.describe_classes("m-4"),
                         "A margin of 16 pixels on all sides.")
        self.assertIn("An automatic margin on the left and right centres it",
                      uc.describe_classes("mx-auto"))

    def test_a_transparent_background_says_what_that_means(self):
        self.assertIn("whatever is behind it shows through",
                      uc.describe_classes("bg-transparent"))

    def test_a_widget_with_no_classes_says_so(self):
        label = tk.Label(self.page, text="hi")
        self.assertIn("It has no tkwind classes on it.", uc.describe(label))

    def test_a_theme_colour_is_never_read_out_as_a_hex_code(self):
        self.assertNotIn("#", uc.describe_classes("bg-blue-600 fg-white"))

    def test_the_description_follows_the_window_width(self):
        label = tk.Label(self.page, text="hi")
        ROOT._uc_width = 800
        uc.apply(label, "bg-white md:bg-slate-900")
        ROOT.update()
        self.assertIn("Background slate-900", uc.describe(label))
        ROOT._uc_width = 700
        uc._refresh(ROOT)
        ROOT.update()
        self.assertIn("Background white", uc.describe(label))


class DescribeMarkerTests(unittest.TestCase):
    """The word describe in a class string: the widget prints itself on open."""

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        # the window is given real time to settle in the running application;
        # here the wait is taken out so one update() is enough
        uc.OPENING_DELAY_MS = 0
        self.page = fresh()

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._DESCRIBE_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}

    def printed(self):
        """Whatever the library wrote to stdout while the window settled."""
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            ROOT.update()
        return buffer.getvalue()

    def test_the_word_is_a_marker_and_not_a_utility(self):
        self.assertEqual(uc.parse("describe"), {"describe": True})
        label = tk.Label(self.page, text="hi")
        style = uc.apply(label, "bg-white describe")
        self.assertTrue(style["describe"])
        self.assertEqual(label.cget("bg"), "#ffffff")

    def test_a_marked_widget_prints_when_the_window_opens(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-slate-900 fg-white describe")
        label.pack()
        text = self.printed()
        self.assertTrue(text.startswith("The window"), text)
        self.assertIn('A label reading "Monthly report".', text)
        self.assertIn("Background slate-900, a very dark grey-blue.", text)

    def test_nothing_prints_without_the_marker(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white fg-slate-900")
        label.pack()
        self.assertEqual(self.printed(), "")

    def test_every_marked_widget_prints_in_screen_order(self):
        card = tk.Frame(self.page)
        uc.apply(card, "bg-white p-2")
        card.pack()
        label = tk.Label(card, text="Inside the card")
        uc.apply(label, "bg-white describe")
        label.pack()
        button = ttk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white describe")
        button.pack()
        text = self.printed()
        self.assertIn('A label reading "Inside the card".', text)
        self.assertIn('A ttk button reading "Save".', text)
        self.assertLess(text.index("Inside the card"), text.index("Save"))

    def test_a_marked_widget_keeps_its_look(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-blue-600 fg-white p-4 describe")
        label.pack()
        self.printed()
        self.assertEqual(label.cget("bg"), "#2563eb")
        self.assertEqual(label.cget("fg"), "#ffffff")
        self.assertEqual(uc._pixels(label, "padx"), 16)

    def test_the_marker_survives_a_second_apply(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white describe")
        uc.apply(label, "fg-slate-900")
        self.assertIn("describe", label._uc_record["classes"])
        self.assertIn('A label reading "hi".', self.printed())

    def test_stop_describe_takes_the_marker_off(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white describe")
        uc.stop_describe()
        self.assertNotIn("describe", label._uc_record["classes"])
        self.assertNotIn("describe", label._uc_record["style"])
        self.assertEqual(self.printed(), "")

    def test_stop_describe_before_the_window_opens_prints_nothing(self):
        label = tk.Label(self.page, text="hi")
        uc.apply(label, "bg-white describe")
        label.pack()
        uc.stop_describe()
        self.assertEqual(self.printed(), "")

    def test_undescribe_is_the_same_switch(self):
        self.assertIs(uc.undescribe, uc.stop_describe)

    def test_a_marked_ttk_widget_prints(self):
        button = ttk.Button(self.page, text="Save changes")
        uc.apply(button, "bg-blue-600 fg-white describe")
        button.pack()
        text = self.printed()
        self.assertIn('A ttk button reading "Save changes".', text)


class FakeVoice:
    """Stands in for NVDA's controller client: it records what it was told to say."""

    def __init__(self, running=True):
        self.said = []
        self.cancels = 0
        self.is_running = running

    def running(self):
        return self.is_running

    def speak(self, text):
        self.said.append(text)

    def cancel(self):
        self.cancels += 1


class DescribeSpeechTests(unittest.TestCase):
    """Speech: a description is spoken when there is a voice, printed when not."""

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = 0
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh()

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()

    def printed(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            ROOT.update()
        return buffer.getvalue()

    def focus(self, widget):
        """Pretend the keyboard has arrived on a widget."""
        previous = uc._has_focus
        uc._has_focus = lambda candidate: candidate is widget
        try:
            uc._speak_on_focus(widget)
        finally:
            uc._has_focus = previous

    def phases(self):
        """The lines said, split at the bridge: the shape of the window, then detail."""
        said = self.voice.said
        if uc.DETAIL_BRIDGE not in said:
            return said, []
        at = said.index(uc.DETAIL_BRIDGE)
        return said[:at], said[at + 1:]

    def widgets(self):
        return len(list(uc._widgets_in(ROOT)))

    def test_a_voice_speaks_instead_of_printing(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-slate-900 fg-white describe")
        label.pack()
        self.assertEqual(self.printed(), "")
        self.assertTrue(self.voice.said[0].startswith("The window"))
        self.assertTrue(any('A label reading "Monthly report".' in line
                            for line in self.voice.said))

    def test_phase_one_is_the_shape_of_the_window(self):
        for name in ("One", "Two"):
            label = tk.Label(self.page, text=name)
            uc.apply(label, "bg-white describe")
            label.pack()
        self.printed()
        shape, detail = self.phases()
        self.assertTrue(shape[0].startswith("The window"))
        self.assertEqual(len(shape), 1 + self.widgets())   # the window and one line each
        self.assertEqual(sum('reading "One"' in line for line in shape), 1)
        self.assertEqual(sum('reading "Two"' in line for line in shape), 1)
        # the shape is short: one line, no colours, no sizes, just what and where
        for line in shape[1:]:
            self.assertNotIn("Background", line)
            self.assertNotIn("pixels", line)
            self.assertTrue(line.endswith("."), line)

    def test_phase_two_gives_every_widget_in_full(self):
        for name in ("One", "Two"):
            label = tk.Label(self.page, text=name)
            uc.apply(label, "bg-white describe")
            label.pack()
        self.printed()
        shape, detail = self.phases()
        self.assertEqual(len(detail), self.widgets())
        for line in detail:
            self.assertIn("percent of the window's width", line)

    def test_the_detail_is_the_same_text_the_walk_gives(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        shape, detail = self.phases()
        from_phase_two = [line for line in detail if 'reading "Monthly report"' in line][0]
        # walk to that widget and compare the words
        state = uc._WALK[ROOT]
        index = state["widgets"].index(label)
        uc._walk(ROOT, 1)
        for _ in range(index):
            uc._walk(ROOT, 1)
        self.assertEqual(self.voice.said[-1], from_phase_two)

    def test_the_opening_happens_once_per_window(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        said = list(self.voice.said)
        self.printed()
        self.assertEqual(self.voice.said, said)

    def test_focus_speaks_a_marked_widget_again(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        said = len(self.voice.said)
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()   # as if time had passed
        self.focus(label)
        self.assertEqual(len(self.voice.said), said + 1)
        self.assertEqual(self.voice.cancels, 2)       # the opening run, then the old line

    def test_focus_does_not_repeat_what_was_just_read(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        said = len(self.voice.said)
        self.focus(label)
        self.assertEqual(len(self.voice.said), said)

    def test_focus_says_nothing_for_a_widget_without_the_marker(self):
        label = tk.Label(self.page, text="Not marked")
        uc.apply(label, "bg-white")
        label.pack()
        self.printed()
        self.focus(label)
        # with nothing marked there is no opening run at all, and no focus speech
        self.assertEqual(self.voice.said, [])

    def test_speech_off_prints_instead(self):
        self.assertFalse(uc.describe_speech(False))
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        text = self.printed()
        self.assertEqual(self.voice.said, [])
        self.assertIn('A label reading "Monthly report".', text)

    def test_speech_can_be_turned_back_on(self):
        uc.describe_speech(False)
        self.assertTrue(uc.describe_speech(True))
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        self.assertTrue(self.voice.said)
        self.assertTrue(self.voice.said[0].startswith("The window"))

    def test_the_switch_reports_whether_there_is_a_voice(self):
        self.assertTrue(uc.describe_speech())
        uc.describe_speech(False)
        self.assertFalse(uc.describe_speech())

    def test_stop_describe_stops_the_focus_speech(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        uc.stop_describe()
        self.voice.said = []
        self.assertIsNone(getattr(label, "_uc_describe_focus_id", None))
        self.focus(label)
        self.assertEqual(self.voice.said, [])

    def test_stop_describe_cuts_a_run_that_is_still_being_spoken(self):
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        self.printed()
        self.assertEqual(self.voice.cancels, 1)
        uc.stop_describe()
        self.assertEqual(self.voice.cancels, 2)

    def test_only_marked_widgets_get_a_focus_binding(self):
        marked = tk.Label(self.page, text="marked")
        uc.apply(marked, "bg-white describe")
        plain = tk.Label(self.page, text="plain")
        uc.apply(plain, "bg-white")
        self.assertIsNotNone(getattr(marked, "_uc_describe_focus_id", None))
        self.assertIsNone(getattr(plain, "_uc_describe_focus_id", None))

    def test_a_client_with_nvda_closed_prints_instead(self):
        uc._SPEECH = FakeVoice(running=False)
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        text = self.printed()
        self.assertEqual(uc._SPEECH.said, [])
        self.assertIn('A label reading "Monthly report".', text)
        self.assertFalse(uc.describe_speech())

    def test_a_machine_without_nvda_has_no_voice(self):
        uc._SPEECH = uc._SPEECH_UNTRIED
        if os.name == "nt":
            self.skipTest("a Windows machine may well have NVDA installed")
        self.assertIsNone(uc._nvda_client())
        self.assertFalse(uc.describe_speech())


class DescribeWindowTests(unittest.TestCase):
    """describe_window: the window's own picture, then everything inside it."""

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc.OPENING_DELAY_MS = 0
        self.page = fresh()

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._DESCRIBE_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        ROOT.title("")

    def build(self):
        """A card holding a label, and a button under it."""
        card = tk.Frame(self.page)
        uc.apply(card, "bg-white p-2")
        card.pack(fill="x")
        label = tk.Label(card, text="Monthly report", anchor="w")
        uc.apply(label, "bg-white fg-slate-900")
        label.pack(fill="x")
        button = ttk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white")
        button.pack(anchor="w")
        ROOT.update()
        return card, label, button

    def test_the_window_comes_first_with_its_title_and_size(self):
        ROOT.title("Monthly report")
        self.build()
        lines = uc.describe_window(ROOT, lines=True)
        self.assertTrue(lines[0].startswith('The window "Monthly report"'), lines[0])
        self.assertIn("%d by %d pixels" % (ROOT.winfo_width(), ROOT.winfo_height()),
                      lines[0])
        self.assertRegex(lines[0], r"holding \d+ widgets?\.$")

    def test_a_window_without_a_title_leaves_the_title_out(self):
        ROOT.title("")
        self.build()
        self.assertTrue(uc.describe_window(ROOT).startswith("The window,"))

    def test_every_widget_is_there_in_layout_order(self):
        self.build()
        lines = uc.describe_window(ROOT, lines=True)
        self.assertEqual(len(lines), 1 + len(list(uc._widgets_in(ROOT))))
        text = " ".join(lines)
        self.assertLess(text.index("A frame"), text.index('A label reading "Monthly report"'))
        self.assertLess(text.index('A label reading "Monthly report"'),
                        text.index('A ttk button reading "Save"'))

    def test_each_widget_says_its_own_size_and_its_share_of_the_window(self):
        card, label, button = self.build()
        text = uc.describe_window(ROOT)
        self.assertIn("%d by %d pixels" % (label.winfo_width(), label.winfo_height()), text)
        share = int(round(label.winfo_width() * 100.0 / ROOT.winfo_width()))
        self.assertIn("%d percent of the window's width" % share, text)

    def test_a_widget_too_small_to_round_up_takes_less_than_one_percent(self):
        divider = tk.Frame(self.page)
        uc.apply(divider, "bg-slate-200 h-px")
        divider.pack(fill="x")
        ROOT.update()
        self.assertIn("less than 1 percent of its height", uc.describe_window(ROOT))
        self.assertIn("400 by 1 pixel,", uc.describe_window(ROOT))

    def test_a_widget_across_the_top_says_so(self):
        self.build()
        lines = uc.describe_window(ROOT, lines=True)
        page_line = [line for line in lines if line.startswith("A frame")][0]
        self.assertIn("across the top", page_line)

    def test_the_whole_picture_is_one_paragraph_unless_lines_are_asked_for(self):
        self.build()
        text = uc.describe_window(ROOT)
        self.assertIsInstance(text, str)
        self.assertNotIn("\n", text)
        self.assertIsInstance(uc.describe_window(ROOT, lines=True), list)

    def test_another_toplevel_can_be_described(self):
        window = tk.Toplevel(ROOT)
        try:
            window.title("Settings")
            window.geometry("300x200+0+0")
            label = tk.Label(window, text="Sound")
            uc.apply(label, "bg-white")
            label.pack()
            window.update()
            text = uc.describe_window(window)
            self.assertTrue(text.startswith('The window "Settings"'))
            self.assertIn('A label reading "Sound"', text)
        finally:
            window.destroy()

    def test_no_window_gives_an_empty_picture(self):
        original = uc._focus_window
        uc._focus_window = lambda: None
        try:
            self.assertEqual(uc.describe_window(), "")
            self.assertEqual(uc.describe_window(lines=True), [])
        finally:
            uc._focus_window = original


class DescribeKeysTests(unittest.TestCase):
    """The keys, and the walk they drive through a window."""

    # the sequences a real keypress produces, which Tk matches to the bindings
    NEXT_KEY = "<Control-Shift-KeyPress-j>"
    PREV_KEY = "<Control-Shift-KeyPress-k>"
    WHOLE_WINDOW_KEY = "<Control-Shift-KeyPress-d>"
    NEXT_KEY_ALSO = "<KeyPress-F8>"
    PREV_KEY_ALSO = "<Shift-KeyPress-F8>"

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = 0
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh()
        self.card = tk.Frame(self.page)
        uc.apply(self.card, "bg-white p-2")
        self.card.pack(fill="x")
        self.label = tk.Label(self.card, text="Monthly report", anchor="w")
        uc.apply(self.label, "bg-white describe")
        self.label.pack(fill="x")
        self.entry = tk.Entry(self.page)
        uc.apply(self.entry, "bg-white")
        self.entry.pack(fill="x")
        self.button = ttk.Button(self.page, text="Save")
        uc.apply(self.button, "bg-blue-600 fg-white")
        self.button.pack(anchor="w")
        ROOT.update()
        self.window_line = self.voice.said[0]
        self.voice.said = []

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._unbind_describe_keys(ROOT)
        uc._WALK.pop(ROOT, None)
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()

    def press(self, sequence, on=None):
        """Press a key, as the user would: on the widget holding the keyboard."""
        if on is None:
            ROOT.focus_force()
            ROOT.update()
            on = ROOT
        on.event_generate(sequence)
        ROOT.update()

    def walk(self, times):
        for _ in range(times):
            self.press(self.NEXT_KEY)
        return self.voice.said[-1] if self.voice.said else ""

    def describe_one(self, widget):
        """The first words of a widget's full description, as the walk gives it."""
        return uc.describe(widget).split(".")[0]

    def test_one_handler_reads_the_keys_on_the_window(self):
        self.assertTrue(ROOT.bind("<KeyPress>"))
        # nothing is left to Tk's pattern matching, which is what Caps Lock broke
        for pattern in ("<Control-Shift-D>", "<Control-Shift-J>", "<Control-Shift-K>"):
            self.assertEqual(ROOT.bind(pattern), "", pattern)

    def test_no_marker_means_no_keys(self):
        plain = tk.Label(self.page, text="plain")
        uc.apply(plain, "bg-white")
        plain.pack()
        ROOT.update()
        uc._unbind_describe_keys(ROOT)
        ROOT.update()
        self.assertEqual(ROOT.bind(uc.WALK_FORWARD_KEY), "")

    def test_f8_reads_the_next_widget_in_layout_order(self):
        first = list(uc._widgets_in(ROOT))[0]
        self.assertIn(uc.describe(first).split(".")[0], self.walk(1))
        second = list(uc._widgets_in(ROOT))[1]
        self.assertIn(uc.describe(second).split(".")[0], self.walk(1))

    def test_the_walk_reaches_a_label_that_cannot_take_focus(self):
        said = []
        for _ in range(len(list(uc._widgets_in(ROOT)))):
            said.append(self.walk(1))
        self.assertTrue(any('A label reading "Monthly report"' in line for line in said),
                        said)

    def test_the_walk_says_the_widget_and_its_share_of_the_window(self):
        line = self.walk(1)
        self.assertIn("percent of the window's width", line)
        self.assertIn("percent of its height", line)

    def test_ctrl_shift_k_steps_back(self):
        self.walk(2)
        forward_two = self.voice.said[-1]
        self.press(self.NEXT_KEY)
        self.press(self.PREV_KEY)
        self.assertEqual(self.voice.said[-1], forward_two)

    def test_the_walk_wraps_round_to_the_first_widget(self):
        count = len(list(uc._widgets_in(ROOT)))
        first = self.walk(1)
        self.walk(count)
        self.assertEqual(self.voice.said[-1], first)

    def test_the_walk_backwards_from_the_top_lands_on_the_last_widget(self):
        last = uc.describe(list(uc._widgets_in(ROOT))[-1]).split(".")[0]
        self.press(self.PREV_KEY)
        self.assertIn(last, self.voice.said[-1])

    def test_the_walk_leaves_the_real_focus_alone(self):
        self.entry.focus_force()
        ROOT.update()
        for _ in range(3):
            self.press(self.NEXT_KEY, on=self.entry)
        self.assertIs(ROOT.focus_get(), self.entry)
        self.assertEqual(len(self.voice.said), 3)

    def test_the_order_is_fixed_when_the_walk_starts(self):
        self.walk(2)
        late = tk.Label(self.page, text="late arrival")
        uc.apply(late, "bg-white")
        late.pack()
        ROOT.update()
        line = self.walk(1)
        self.assertNotIn("late arrival", line)

    def test_describing_the_window_starts_the_walk_again(self):
        self.walk(3)
        mark = len(self.voice.said)
        self.press(self.WHOLE_WINDOW_KEY)
        self.assertTrue(self.voice.said[mark].startswith("The window"))
        first = self.describe_one(list(uc._widgets_in(ROOT))[0])
        self.assertIn(first, self.walk(1))

    def test_the_opening_run_leaves_the_walk_at_the_top(self):
        first = uc.describe(list(uc._widgets_in(ROOT))[0]).split(".")[0]
        self.assertIn(first, self.walk(1))

    def test_a_destroyed_widget_is_skipped(self):
        self.walk(1)                                  # the page
        self.card.destroy()
        ROOT.update()
        # the card is gone, so the walk carries on with the text field under it
        self.assertIn("A text field", self.walk(1))

    def test_stop_describe_lets_the_keys_go(self):
        uc.stop_describe()
        self.assertEqual(ROOT.bind(uc.WALK_FORWARD_KEY), "")
        self.assertNotIn(ROOT, uc._WALK)
        self.press(self.NEXT_KEY)
        self.assertEqual(self.voice.said, [])

    # state 5 is Control and Shift together; state 7 adds Caps Lock, which is what
    # arrives when Caps Lock is on and a letter is pressed with Shift held
    CAPS_OFF, CAPS_ON = 5, 7

    def press_with(self, keysym, state):
        """Press a letter, with Caps Lock off or on, in either case."""
        ROOT.focus_force()
        ROOT.update()
        ROOT.event_generate("<KeyPress>", keysym=keysym, state=state)
        ROOT.update()

    def test_the_window_key_fires_with_caps_lock_off_and_on(self):
        widgets = len(list(uc._widgets_in(ROOT)))
        for keysym in ("d", "D"):
            for state in (self.CAPS_OFF, self.CAPS_ON):
                mark = len(self.voice.said)
                self.press_with(keysym, state)
                new = self.voice.said[mark:]
                # one whole run of the window: the shape, the bridge, then each in full
                self.assertEqual(len(new), 2 + 2 * widgets, (keysym, state, new))
                self.assertTrue(new[0].startswith("The window"), (keysym, state, new))
                self.assertIn(uc.DETAIL_BRIDGE, new, (keysym, state))

    def test_the_walk_key_fires_with_caps_lock_off_and_on(self):
        widgets = list(uc._widgets_in(ROOT))
        presses = [("j", self.CAPS_OFF), ("j", self.CAPS_ON),
                   ("J", self.CAPS_OFF), ("J", self.CAPS_ON)]
        for index, (keysym, state) in enumerate(presses):
            mark = len(self.voice.said)
            self.press_with(keysym, state)
            new = self.voice.said[mark:]
            self.assertEqual(len(new), 1, (keysym, state, new))
            self.assertTrue(new[0].startswith(self.describe_one(widgets[index])),
                            (keysym, state, new))

    def test_the_back_key_fires_with_caps_lock_on(self):
        self.press_with("k", self.CAPS_ON)
        self.assertEqual(len(self.voice.said), 1)
        last = list(uc._widgets_in(ROOT))[-1]
        self.assertTrue(self.voice.said[0].startswith(self.describe_one(last)))

    def test_a_plain_letter_still_types_and_does_not_walk(self):
        self.entry.focus_force()
        ROOT.update()
        mark = len(self.voice.said)
        self.entry.event_generate("<KeyPress>", keysym="d", state=0)
        ROOT.update()
        self.assertEqual(self.entry.get(), "d")
        self.assertEqual(len(self.voice.said), mark)

    def test_the_walk_key_fires_while_the_keyboard_is_in_a_field(self):
        self.entry.focus_force()
        ROOT.update()
        mark = len(self.voice.said)
        self.entry.event_generate("<KeyPress>", keysym="j", state=self.CAPS_ON)
        ROOT.update()
        self.assertEqual(len(self.voice.said), mark + 1)
        self.assertEqual(self.entry.get(), "")

    def test_a_letter_with_control_and_shift_is_read_in_code(self):
        # the keysym arrives in whichever case, and with whatever other bits are set
        self.press_with("d", self.CAPS_ON)
        self.assertTrue(self.voice.said[0].startswith("The window"))
        self.assertEqual(uc.DESCRIBE_LETTERS,
                         {"d": "window", "a": "audit", "f": "fix",
                          "j": "forward", "k": "back"})

    def test_the_walk_is_on_the_home_row_letters(self):
        self.assertEqual(uc.WALK_FORWARD_KEY, "Ctrl+Shift+J")
        self.assertEqual(uc.WALK_BACK_KEY, "Ctrl+Shift+K")
        self.assertEqual(uc.DESCRIBE_WINDOW_KEY, "Ctrl+Shift+D")

    def test_f8_still_walks_as_a_second_way(self):
        first = uc.describe(list(uc._widgets_in(ROOT))[0]).split(".")[0]
        self.press(self.NEXT_KEY_ALSO)
        self.assertIn(first, self.voice.said[-1])
        self.press(self.NEXT_KEY_ALSO)
        self.press(self.PREV_KEY_ALSO)
        self.assertIn(first, self.voice.said[-1])

    def test_a_bare_letter_is_not_bound_and_still_types(self):
        self.assertEqual(ROOT.bind("<KeyPress-j>"), "")
        self.assertEqual(ROOT.bind("<KeyPress-k>"), "")
        self.entry.focus_force()
        ROOT.update()
        self.entry.event_generate("<KeyPress-j>")
        ROOT.update()
        self.assertEqual(self.entry.get(), "j")

    def test_a_walk_key_stops_the_opening_run_and_does_its_job(self):
        # the opening run queued the whole window; the key cuts what is left of it
        self.assertEqual(self.voice.cancels, 1)
        self.press(self.NEXT_KEY)
        self.assertEqual(self.voice.cancels, 2)
        self.assertEqual(len(self.voice.said), 1)
        first = list(uc._widgets_in(ROOT))[0]
        self.assertTrue(self.voice.said[0].startswith(self.describe_one(first)))

    def test_after_an_interruption_the_walk_carries_on_from_the_first_widget(self):
        self.press(self.NEXT_KEY)
        self.press(self.NEXT_KEY)
        widgets = list(uc._widgets_in(ROOT))
        self.assertTrue(self.voice.said[-1].startswith(self.describe_one(widgets[1])))

    def test_the_whole_window_key_stops_the_opening_run_and_starts_it_again(self):
        self.press(self.WHOLE_WINDOW_KEY)
        self.assertEqual(self.voice.cancels, 2)
        self.assertTrue(self.voice.said[0].startswith("The window"))
        self.assertIn(uc.DETAIL_BRIDGE, self.voice.said)
        widgets = len(list(uc._widgets_in(ROOT)))
        self.assertEqual(len(self.voice.said), 2 + 2 * widgets)

    def test_the_walk_key_puts_nothing_into_a_field(self):
        self.entry.focus_force()
        ROOT.update()
        self.press(self.NEXT_KEY, on=self.entry)
        self.assertEqual(self.entry.get(), "")
        self.assertEqual(len(self.voice.said), 1)


class DescribeOpeningTests(unittest.TestCase):
    """The opening run waits for the window to settle, then says it in one go."""

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = OPENING_DELAY
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh()

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._unbind_describe_keys(ROOT)
        uc._WALK.pop(ROOT, None)
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()

    def mark(self, text):
        label = tk.Label(self.page, text=text)
        uc.apply(label, "bg-white describe")
        label.pack()
        return label

    def wait(self):
        """Let the window settle for real, as the application does."""
        deadline = time.monotonic() + (OPENING_DELAY + 4000) / 1000.0
        while time.monotonic() < deadline and not self.voice.said:
            ROOT.update()
            time.sleep(0.02)

    def test_nothing_is_said_before_the_window_has_settled(self):
        self.mark("Monthly report")
        ROOT.update()
        self.assertEqual(self.voice.said, [])
        self.assertIn(ROOT, uc._DESCRIBE_PENDING)

    def test_the_window_is_read_out_once_it_has_settled(self):
        self.mark("Monthly report")
        self.wait()
        self.assertTrue(self.voice.said, "nothing was said at all")
        self.assertTrue(self.voice.said[0].startswith("The window"))
        self.assertIn(uc.DETAIL_BRIDGE, self.voice.said)
        after = self.voice.said[self.voice.said.index(uc.DETAIL_BRIDGE) + 1:]
        self.assertTrue(any('A label reading "Monthly report".' in line for line in after))

    def test_the_voice_is_cut_once_and_the_rest_is_queued(self):
        for name in ("One", "Two", "Three"):
            self.mark(name)
        self.wait()
        widgets = len(list(uc._widgets_in(ROOT)))
        self.assertEqual(self.voice.cancels, 1)
        # the window, a line each for the shape, the bridge, then each one in full
        self.assertEqual(len(self.voice.said), 2 + 2 * widgets)


class DescribeFocusTests(unittest.TestCase):
    """The opening run takes the keyboard, so a script started from a console is heard."""

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = 0
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh()
        self.other = tk.Toplevel(ROOT)
        self.other.geometry("200x100+0+0")
        ROOT.update()

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._unbind_describe_keys(ROOT)
        uc._WALK.pop(ROOT, None)
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        try:
            self.other.destroy()
        except tk.TclError:
            pass

    def keyboard_elsewhere(self):
        """As when the terminal still holds the keyboard while the window opens."""
        self.other.focus_force()
        ROOT.update()
        self.assertIs(ROOT.focus_get(), self.other)

    def test_the_opening_run_takes_the_keyboard(self):
        self.keyboard_elsewhere()
        label = tk.Label(self.page, text="Monthly report")
        uc.apply(label, "bg-white describe")
        label.pack()
        ROOT.update()
        self.assertIs(ROOT.focus_get(), ROOT)

    def test_a_window_without_the_marker_leaves_the_keyboard_alone(self):
        self.keyboard_elsewhere()
        label = tk.Label(self.page, text="plain")
        uc.apply(label, "bg-white")
        label.pack()
        ROOT.update()
        self.assertIs(ROOT.focus_get(), self.other)


class RegressionTests(unittest.TestCase):
    """The parts that were already there and must keep working."""

    def setUp(self):
        self.page = fresh()

    def test_plain_styling_is_unchanged(self):
        label = tk.Label(self.page, text="hi")
        style = uc.apply(label, "bg-white fg-slate-900 text-xl font-bold pb-2")
        self.assertEqual(label.cget("bg"), "#ffffff")
        self.assertEqual(label.cget("fg"), "#0f172a")
        self.assertEqual(style["font_size"], 20)
        self.assertEqual(style["pady"], 8)

    def test_flex_row_still_packs(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row gap-2 bg-white")
        row.pack(fill="x")
        for name in ("one", "two"):
            child = tk.Label(row, text=name)
            uc.apply(child, "bg-white")
        ROOT.update()
        self.assertEqual(len(row.pack_slaves()), 2)

    def test_wrap_ignores_the_corner_masks(self):
        row = tk.Frame(self.page)
        uc.apply(row, "flex flex-row flex-wrap gap-2 bg-white w-full")
        row.pack(fill="x")
        for name in ("one", "two", "three"):
            child = tk.Label(row, text=name)
            uc.apply(child, "bg-white px-2 py-1 rounded-lg")
        ROOT.update()
        placed = [child for child in row.winfo_children()
                  if child.winfo_manager() == "place" and not uc._is_overlay(child)]
        self.assertEqual(len(placed), 3)

    def test_the_bundled_demo_builds(self):
        demo, widgets = uc.build_demo()
        try:
            demo.update()
            self.assertTrue(widgets["card"].winfo_exists())
            self.assertEqual(widgets["card"].winfo_width() > 1, True)
        finally:
            demo.destroy()


class GridLayoutTests(unittest.TestCase):
    """grid, grid-cols-*, col-span-*, row-span-* and gap inside a grid."""

    def setUp(self):
        self.page = fresh()

    def cells(self, box):
        """(row, column, columnspan, rowspan) for each child the library placed."""
        found = []
        for child in box.winfo_children():
            if uc._is_overlay(child) or child.winfo_manager() != "grid":
                continue
            info = child.grid_info()
            found.append((info["row"], info["column"],
                          info["columnspan"], info["rowspan"]))
        return found

    def box(self, classes, count=6):
        frame = tk.Frame(self.page)
        uc.apply(frame, classes)
        frame.pack(fill="both", expand=True)
        children = []
        for index in range(count):
            label = tk.Label(frame, text=str(index))
            uc.apply(label, "bg-white p-1")
            children.append(label)
        ROOT.update()
        return frame, children

    def test_the_classes_parse_to_their_counts(self):
        self.assertEqual(uc.parse("grid"), {"grid": True})
        self.assertEqual(uc.parse("grid-cols-3"), {"grid": True, "grid_cols": 3})
        self.assertEqual(uc.parse("col-span-2"), {"col_span": 2})
        self.assertEqual(uc.parse("row-span-4"), {"row_span": 4})

    def test_the_counts_are_checked(self):
        for classes in ("grid-cols-0", "grid-cols-13", "col-span-0", "col-span-13",
                        "row-span-0", "row-span-13"):
            with self.assertRaises(uc.UnknownUtility):
                uc.parse(classes)

    def test_grid_alone_is_one_column(self):
        frame, _ = self.box("grid", count=3)
        self.assertEqual(self.cells(frame), [(0, 0, 1, 1), (1, 0, 1, 1), (2, 0, 1, 1)])

    def test_grid_cols_fills_a_row_before_the_next(self):
        frame, _ = self.box("grid grid-cols-3", count=4)
        self.assertEqual(self.cells(frame),
                         [(0, 0, 1, 1), (0, 1, 1, 1), (0, 2, 1, 1), (1, 0, 1, 1)])

    def test_a_col_span_takes_two_columns(self):
        frame, children = self.box("grid grid-cols-3", count=3)
        uc.apply(children[1], "col-span-2")
        ROOT.update()
        self.assertEqual(self.cells(frame),
                         [(0, 0, 1, 1), (0, 1, 2, 1), (1, 0, 1, 1)])

    def test_a_row_span_takes_two_rows(self):
        frame, children = self.box("grid grid-cols-2", count=4)
        uc.apply(children[0], "row-span-2")
        ROOT.update()
        self.assertEqual(self.cells(frame),
                         [(0, 0, 1, 2), (0, 1, 1, 1), (1, 1, 1, 1), (2, 0, 1, 1)])

    def test_a_span_is_held_inside_the_column_count(self):
        frame, children = self.box("grid grid-cols-2", count=2)
        uc.apply(children[0], "col-span-5")
        ROOT.update()
        self.assertEqual(self.cells(frame)[0], (0, 0, 2, 1))

    def test_gap_lands_between_cells_and_not_around_the_outside(self):
        frame, children = self.box("grid grid-cols-2 gap-2", count=4)
        first, second, third, fourth = [child.grid_info() for child in children]
        self.assertEqual((first["padx"], first["pady"]), (0, 0))
        self.assertEqual((second["padx"], second["pady"]), ((8, 0), 0))
        self.assertEqual((third["padx"], third["pady"]), (0, (8, 0)))
        self.assertEqual((fourth["padx"], fourth["pady"]), ((8, 0), (8, 0)))

    def test_gap_x_and_gap_y_pick_one_axis(self):
        frame, children = self.box("grid grid-cols-2 gap-x-3 gap-y-1", count=4)
        self.assertEqual(children[1].grid_info()["padx"], (12, 0))
        self.assertEqual(children[1].grid_info()["pady"], 0)
        self.assertEqual(children[2].grid_info()["pady"], (4, 0))

    def test_a_margin_adds_to_the_gap(self):
        frame, children = self.box("grid grid-cols-2 gap-2", count=2)
        uc.apply(children[1], "ml-1")
        ROOT.update()
        self.assertEqual(children[1].grid_info()["padx"], (12, 0))

    def test_dropping_the_class_hands_the_children_back(self):
        frame, children = self.box("grid grid-cols-2", count=2)
        uc.apply(frame, "")
        ROOT.update()
        self.assertEqual([child.winfo_manager() for child in children], ["", ""])
        self.assertEqual(self.cells(frame), [])

    def test_destroying_a_child_fills_its_cell_again(self):
        frame, children = self.box("grid grid-cols-2", count=3)
        children[0].destroy()
        ROOT.update()
        self.assertEqual(self.cells(frame), [(0, 0, 1, 1), (0, 1, 1, 1)])

    def test_a_breakpoint_changes_the_column_count(self):
        frame, _ = self.box("grid grid-cols-1 md:grid-cols-3", count=3)
        self.assertEqual(self.cells(frame), [(0, 0, 1, 1), (1, 0, 1, 1), (2, 0, 1, 1)])
        ROOT._uc_width = 800
        uc._refresh(ROOT)
        ROOT.update()
        self.assertEqual(self.cells(frame), [(0, 0, 1, 1), (0, 1, 1, 1), (0, 2, 1, 1)])
        ROOT._uc_width = 500
        uc._refresh(ROOT)
        ROOT.update()
        self.assertEqual(self.cells(frame), [(0, 0, 1, 1), (1, 0, 1, 1), (2, 0, 1, 1)])

    def test_a_child_the_application_placed_keeps_its_place(self):
        frame = tk.Frame(self.page)
        uc.apply(frame, "grid grid-cols-2")
        frame.pack()
        manual = tk.Label(frame, text="manual")
        manual.grid(row=5, column=1)
        label = tk.Label(frame, text="styled")
        uc.apply(label, "bg-white")
        ROOT.update()
        info = manual.grid_info()
        self.assertEqual((info["row"], info["column"]), (5, 1))

    def test_the_columns_share_the_width(self):
        frame, _ = self.box("grid grid-cols-3", count=3)
        weights = [frame.grid_columnconfigure(index)["weight"] for index in range(4)]
        self.assertEqual(weights, [1, 1, 1, 0])


class DemoWindowTests(unittest.TestCase):
    """The demo window: one command, every family, labelled for a screen reader."""

    def setUp(self):
        self.demo = uc.demo()

    def tearDown(self):
        # a window destroyed with debounced work still waiting leaves timers behind,
        # and a timer whose command has gone prints a Tcl error when it fires
        try:
            for after_id in self.demo.tk.eval("after info").split():
                self.demo.after_cancel(after_id)
        except tk.TclError:
            pass
        try:
            self.demo.destroy()
        except tk.TclError:
            pass

    def texts(self):
        return [str(widget.cget("text")) for widget in uc._widgets_in(self.demo)
                if "text" in widget.keys()]

    def test_every_family_has_its_section(self):
        texts = self.texts()
        for title in ("Colours", "Fonts", "Spacing", "Borders and corners",
                      "Hover and focus", "Breakpoints", "Flex and grid layout",
                      "Describe"):
            self.assertIn(title, texts)

    def test_each_example_shows_the_class_string_that_styled_it(self):
        texts = self.texts()
        for classes in ("bg-slate-900 fg-white", "text-2xl", "p-4", "mx-auto",
                        "rounded-full border border-slate-400", "hover-bg-blue-700",
                        "focus-bg-amber-200", "md:text-xl lg:text-2xl 2xl:text-4xl",
                        "grid grid-cols-3 gap-2", "col-span-2", "describe"):
            self.assertIn(classes, texts)

    def test_the_examples_carry_the_describe_marker(self):
        swatch = [widget for widget in uc._widgets_in(self.demo)
                  if "text" in widget.keys()
                  and str(widget.cget("text")) == "bg-rose-500 fg-white"][0]
        self.assertIn(swatch, uc._MARKED)
        self.assertIn("Styled by bg-rose-500 fg-white", uc.describe(swatch))

    def test_the_window_describes_itself(self):
        text = uc.describe_window(self.demo)
        self.assertIn("Colours", text)
        self.assertIn("bg-slate-900 fg-white", text)
        self.assertIn("Breakpoints", text)

    def test_the_window_is_tall_enough_for_what_it_shows(self):
        self.demo.update_idletasks()
        self.assertGreaterEqual(self.demo.winfo_reqheight(), uc.DEMO_HEIGHT)

    def test_the_breakpoint_line_follows_the_width(self):
        status = [widget for widget in uc._widgets_in(self.demo)
                  if "text" in widget.keys()
                  and "pixels wide" in str(widget.cget("text"))]
        self.assertEqual(len(status), 1)
        self.assertIn("so lg is on", str(status[0].cget("text")))


class AuditTests(unittest.TestCase):
    """audit() says what is wrong, why it matters, and what to write instead."""

    def setUp(self):
        self.page = fresh(bg="bg-white")

    def findings(self, kind=None):
        found = uc.audit(ROOT, out=False)
        if kind is None:
            return found
        return [finding for finding in found if finding["kind"] == kind]

    def test_a_finding_is_three_lines_and_comes_back_as_data(self):
        label = tk.Label(self.page, text="Use the email you signed up with")
        uc.apply(label, "bg-white fg-slate-400 text-sm")
        label.pack()
        ROOT.update()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            found = uc.audit(ROOT)
        printed = [line for line in buffer.getvalue().splitlines() if line]
        self.assertEqual(len(found), 1)
        # three lines for the finding, one for the count at the end
        self.assertEqual(len(printed), 4)
        self.assertIn("Use the email you signed up with", printed[0])
        self.assertIn("2.6 to 1", printed[0])
        self.assertIn("WCAG AA", printed[1])
        self.assertTrue(printed[2].startswith("Replace fg-slate-400 with fg-"))
        self.assertIn("1 problem found", printed[3])
        finding = found[0]
        self.assertEqual(finding["kind"], "contrast")
        self.assertEqual(finding["widget"], str(label))
        self.assertIn("file", finding)
        self.assertIn("line", finding)
        self.assertEqual(finding["replaces"], "fg-slate-400")
        self.assertEqual(finding["classes"], "fg-slate-500")
        self.assertAlmostEqual(finding["measured"]["ratio"], 2.56, places=2)
        self.assertEqual(finding["measured"]["required"], 4.5)

    def test_the_suggested_colour_really_raises_the_contrast_it_named(self):
        label = tk.Label(self.page, text="Hint")
        uc.apply(label, "bg-white fg-slate-400")
        label.pack()
        ROOT.update()
        finding = self.findings("contrast")[0]
        before = finding["measured"]["ratio"]
        uc.apply(label, finding["classes"])
        ROOT.update()
        after = uc.contrast_ratio(label.cget("fg"), label.cget("bg"))
        self.assertGreater(after, before)
        self.assertGreaterEqual(after, finding["measured"]["required"])
        self.assertAlmostEqual(finding["measured"]["fix_ratio"], after, places=2)
        self.assertEqual(self.findings("contrast"), [])

    def test_large_text_is_held_to_the_lower_ratio(self):
        small = tk.Label(self.page, text="Small")
        uc.apply(small, "bg-white fg-[#8a8a8a] text-sm")
        small.pack()
        large = tk.Label(self.page, text="Large")
        uc.apply(large, "bg-white fg-[#8a8a8a] text-3xl")
        large.pack()
        ROOT.update()
        reported = self.findings("contrast")
        self.assertEqual([finding["widget"] for finding in reported], [str(small)])
        self.assertEqual(reported[0]["measured"]["required"], 4.5)
        # the same colour at 30 pixels is large text, so 3 to 1 is enough
        self.assertGreaterEqual(uc.contrast_ratio("#8a8a8a", "#ffffff"), 3.0)

    def test_a_ttk_widget_is_measured_from_the_colours_the_theme_paints(self):
        label = ttk.Label(self.page, text="Ttk hint")
        uc.apply(label, "fg-slate-400")
        label.pack()
        ROOT.update()
        reported = self.findings("contrast")
        self.assertEqual(len(reported), 1)
        theme_background = ttk.Style(label).lookup("TLabel", "background")
        self.assertEqual(reported[0]["measured"]["background"],
                         theme_background.lower())

    def test_text_on_a_transparent_background_is_left_alone(self):
        label = tk.Label(self.page, text="Hint")
        uc.apply(label, "bg-transparent fg-slate-400")
        label.pack()
        ROOT.update()
        self.assertEqual(self.findings("contrast"), [])

    def test_small_text_gets_a_size_that_fixes_it(self):
        label = tk.Label(self.page, text="Terms")
        uc.apply(label, "bg-white fg-slate-700 text-[10]")
        label.pack()
        ROOT.update()
        finding = self.findings("text-size")[0]
        self.assertEqual(finding["replaces"], "text-[10]")
        self.assertEqual(finding["classes"], "text-xs")
        self.assertIn("10 pixels tall", finding["problem"])
        uc.apply(label, finding["classes"])
        ROOT.update()
        self.assertEqual(self.findings("text-size"), [])

    def test_a_small_button_gets_padding_that_reaches_the_minimum(self):
        button = tk.Button(self.page, text="x")
        uc.apply(button, "bg-slate-100 fg-slate-900 px-0 py-0")
        button.pack()
        ROOT.update()
        finding = self.findings("target-size")[0]
        self.assertEqual(finding["widget"], str(button))
        self.assertLess(finding["measured"]["width"], 24)
        uc.apply(button, finding["classes"])
        ROOT.update()
        self.assertGreaterEqual(button.winfo_width(), 24)
        self.assertGreaterEqual(button.winfo_height(), 24)
        self.assertEqual(self.findings("target-size"), [])

    def test_the_padding_fix_never_shrinks_a_button(self):
        # a Tk button starts with padding of its own, so a smaller class would
        # make it smaller instead of bringing it up to the minimum
        button = tk.Button(self.page, text="a long enough label to be wide")
        uc.apply(button, "bg-slate-100 fg-slate-900")
        button.pack()
        ROOT.update()
        if button.winfo_height() >= uc.TARGET_SIZE_PX:
            button.configure(pady=0)
            ROOT.update()
        finding = self.findings("target-size")
        self.assertEqual(len(finding), 1)
        before = (button.winfo_width(), button.winfo_height())
        uc.apply(button, finding[0]["classes"])
        ROOT.update()
        self.assertGreaterEqual(button.winfo_height(), 24)
        self.assertGreaterEqual(button.winfo_width(), before[0])

    def test_a_rounded_button_with_nothing_on_focus_is_reported(self):
        button = tk.Button(self.page, text="Continue")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2 rounded-lg")
        button.pack()
        ROOT.update()
        finding = self.findings("focus")[0]
        self.assertEqual(finding["widget"], str(button))
        self.assertEqual(finding["classes"], "focus:border-2 focus:border-blue-600")
        self.assertIn("takes the keyboard", finding["problem"])

    def test_the_focus_fix_draws_something_when_the_keyboard_arrives(self):
        button = tk.Button(self.page, text="Continue")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2 rounded-lg")
        button.pack()
        ROOT.update()
        finding = self.findings("focus")[0]
        self.assertEqual(button.cget("highlightthickness"), 0)
        uc.apply(button, finding["classes"])
        ROOT.update()
        self.assertEqual(self.findings("focus"), [])
        on, off = button._uc_focus
        on()
        ROOT.update()
        # the corner masks now draw a two pixel edge in blue-600
        self.assertEqual(button._uc_round["thickness"], 2)
        self.assertEqual(button._uc_round["border"], "#2563eb")
        off()
        ROOT.update()
        self.assertEqual(button._uc_round["thickness"], 0)

    def test_the_focus_fix_turns_on_tks_own_ring_on_a_square_button(self):
        button = tk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2 ring-0")
        button.pack()
        ROOT.update()
        self.assertEqual(str(button.cget("highlightthickness")), "0")
        finding = self.findings("focus")[0]
        # the ring was switched off on purpose, so the fix puts a ring back
        self.assertEqual(finding["classes"], "focus:ring-2 focus:ring-blue-600")
        uc.apply(button, finding["classes"])
        on, off = button._uc_focus
        on()
        ROOT.update()
        self.assertEqual(str(button.cget("highlightthickness")), "2")
        self.assertEqual(button.cget("highlightcolor"), "#2563eb")
        off()
        ROOT.update()
        self.assertEqual(str(button.cget("highlightthickness")), "0")

    def test_a_focus_class_of_its_own_is_enough(self):
        button = tk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white rounded-lg focus-bg-blue-800")
        button.pack()
        ROOT.update()
        self.assertEqual(self.findings("focus"), [])

    def test_tks_own_focus_ring_is_enough(self):
        button = tk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2")
        button.pack()
        ROOT.update()
        self.assertEqual(self.findings("focus"), [])

    def test_a_ttk_button_is_not_judged_for_focus(self):
        # ttk draws its own indicator, which tkwind cannot measure
        button = ttk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white")
        button.pack()
        ROOT.update()
        self.assertEqual(self.findings("focus"), [])

    def test_a_widget_that_cannot_take_the_keyboard_is_not_judged(self):
        button = tk.Button(self.page, text="Save")
        uc.apply(button, "bg-blue-600 fg-white rounded-lg")
        button.configure(takefocus=0)
        button.pack()
        ROOT.update()
        self.assertEqual(self.findings("focus"), [])

    def test_only_the_four_checks_are_ever_reported(self):
        # a colour used as the only signal is not checked: tkwind knows colours,
        # not what they mean, and a guess is worse than silence
        label = tk.Label(self.page, text="Error", fg="red")
        uc.apply(label, "bg-white fg-red-500 text-[9]")
        label.pack()
        button = tk.Button(self.page, text="x")
        uc.apply(button, "bg-white px-0 py-0 rounded")
        button.pack()
        ROOT.update()
        kinds = {finding["kind"] for finding in self.findings()}
        self.assertTrue(kinds)
        self.assertLessEqual(kinds, {"contrast", "text-size", "target-size", "focus"})

    def test_every_contrast_fix_it_offers_passes_on_its_own_background(self):
        checked = 0
        for background in ("bg-white", "bg-slate-900"):
            for foreground in ("fg-slate-200", "fg-slate-300", "fg-slate-400",
                               "fg-slate-500", "fg-[#8a8a8a]", "fg-white"):
                label = tk.Label(self.page, text="Hint")
                uc.apply(label, "%s %s" % (background, foreground))
                label.pack()
                ROOT.update()
                found = [finding for finding in uc.audit(ROOT, out=False)
                         if finding["widget"] == str(label)
                         and finding["kind"] == "contrast"]
                if found:
                    checked += 1
                    required = found[0]["measured"]["required"]
                    uc.apply(label, found[0]["classes"])
                    ROOT.update()
                    ratio = uc.contrast_ratio(label.cget("fg"), label.cget("bg"))
                    self.assertGreaterEqual(
                        ratio, required,
                        "%s for %s on %s only reached %.2f"
                        % (found[0]["classes"], foreground, background, ratio))
                    self.assertEqual(
                        [finding for finding in uc.audit(ROOT, out=False)
                         if finding["widget"] == str(label)
                         and finding["kind"] == "contrast"], [])
                label.destroy()
                ROOT.update()
        self.assertGreater(checked, 4)

    def test_a_real_window_is_clean_once_every_fix_is_applied(self):
        card = tk.Frame(self.page)
        uc.apply(card, "bg-white p-4")
        card.pack(fill="both", expand=True)
        hint = tk.Label(card, text="Use the email you signed up with")
        uc.apply(hint, "bg-white fg-slate-400 text-sm")
        hint.pack(anchor="w")
        fine = tk.Label(card, text="Terms and privacy")
        uc.apply(fine, "bg-white fg-slate-500 text-[10]")
        fine.pack(anchor="w")
        small = tk.Button(card, text="x")
        uc.apply(small, "bg-slate-100 fg-slate-900 px-0 py-0")
        small.pack(anchor="w")
        save = tk.Button(card, text="Continue")
        uc.apply(save, "bg-blue-600 fg-white px-4 py-2 rounded-lg")
        save.pack(anchor="w")
        ROOT.update()
        found = uc.audit(ROOT, out=False)
        self.assertEqual(sorted(finding["kind"] for finding in found),
                         ["contrast", "focus", "target-size", "text-size"])
        for finding in found:
            uc.apply(ROOT.nametowidget(finding["widget"]), finding["classes"])
        ROOT.update()
        self.assertEqual(uc.audit(ROOT, out=False), [])

    def test_a_colour_outside_the_theme_is_named_in_words_not_as_a_code(self):
        label = ttk.Label(self.page, text="Ttk hint")
        uc.apply(label, "fg-slate-400")
        label.pack()
        ROOT.update()
        finding = self.findings("contrast")[0]
        self.assertNotIn("#", finding["problem"])
        self.assertIn("light", finding["problem"])

    def test_the_finding_says_where_the_widget_was_styled(self):
        label = tk.Label(self.page, text="Hint")
        expected = inspect.currentframe().f_lineno + 1
        uc.apply(label, "bg-white fg-slate-400")
        label.pack()
        ROOT.update()
        finding = self.findings("contrast")[0]
        self.assertTrue(finding["file"].endswith("test_tkwind.py"))
        self.assertEqual(finding["line"], expected)
        self.assertIn("test_tkwind.py line %d" % expected, finding["problem"])

    def test_the_line_reported_is_the_caller_s_not_the_library_s(self):
        label = tk.Label(self.page, text="Hint")
        uc.apply(label, "bg-white fg-slate-400")
        label.pack()
        ROOT.update()
        finding = self.findings("contrast")[0]
        self.assertNotIn(os.sep + "tkwind.py", finding["file"])

    def test_a_widget_styled_inside_the_library_reports_the_line_that_asked_for_it(self):
        # the demo styles its own widgets, so the nearest line in the caller's own
        # file is the one that opened it, never a line inside tkwind.py
        line = inspect.currentframe().f_lineno + 1
        window = uc.demo()
        try:
            found = [finding for finding in uc.audit(window, out=False)
                     if finding["kind"] == "contrast"]
        finally:
            try:
                for after_id in window.tk.eval("after info").split():
                    window.after_cancel(after_id)
            except tk.TclError:
                pass
            try:
                window.destroy()
            except tk.TclError:
                pass
            ROOT.update()
        self.assertTrue(found)
        for finding in found:
            self.assertNotIn(os.sep + "tkwind.py", finding["file"])
            self.assertEqual(finding["line"], line)
            self.assertIn("test_tkwind.py line %d" % line, finding["problem"])

    def test_a_restyled_widget_keeps_the_line_it_was_created_on(self):
        label = tk.Label(self.page, text="Hint")
        expected = inspect.currentframe().f_lineno + 1
        uc.apply(label, "bg-white fg-slate-400")
        label.pack()
        ROOT.update()
        uc.apply(label, "text-sm")
        ROOT.update()
        self.assertEqual(self.findings("contrast")[0]["line"], expected)


    def test_the_capture_can_be_turned_off(self):
        self.assertTrue(uc.capture_sites())
        try:
            uc.capture_sites(False)
            label = tk.Label(self.page, text="Hint")
            uc.apply(label, "bg-white fg-slate-400")
            label.pack()
            ROOT.update()
            finding = self.findings("contrast")[0]
            self.assertIsNone(finding["file"])
            self.assertIsNone(finding["line"])
            self.assertNotIn(" line ", finding["problem"])
        finally:
            uc.capture_sites(True)
        self.assertTrue(uc.capture_sites())

    def test_a_widget_can_be_handed_over_instead_of_a_window(self):
        card = tk.Frame(self.page)
        uc.apply(card, "bg-white")
        card.pack()
        hint = tk.Label(card, text="Hint")
        uc.apply(hint, "bg-white fg-slate-400")
        hint.pack()
        ROOT.update()
        found = uc.audit(hint, out=False)
        self.assertEqual([finding["widget"] for finding in found], [str(hint)])

    def test_a_clean_window_has_nothing_to_say(self):
        label = tk.Label(self.page, text="Sign in")
        uc.apply(label, "bg-white fg-slate-900 text-base")
        label.pack()
        button = tk.Button(self.page, text="Continue")
        uc.apply(button, "bg-blue-600 fg-white px-4 py-2 rounded-lg "
                         "focus:border-2 focus:border-blue-600")
        button.pack()
        ROOT.update()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            found = uc.audit(ROOT)
        self.assertEqual(found, [])
        self.assertEqual(buffer.getvalue().strip(), "No problems found.")

    def test_auditing_leaves_the_window_as_it_was(self):
        label = tk.Label(self.page, text="Hint")
        uc.apply(label, "bg-white fg-slate-400 text-[10]")
        label.pack()
        button = tk.Button(self.page, text="x")
        uc.apply(button, "bg-slate-100 fg-slate-900 px-0 py-0 rounded")
        button.pack()
        ROOT.update()
        def snapshot():
            return [(str(widget), uc._cget(widget, "background"),
                     uc._cget(widget, "foreground"), widget.winfo_width(),
                     widget.winfo_height(), str(widget._uc_record["classes"]))
                    for widget in uc._widgets_in(ROOT)]

        before = snapshot()
        uc.audit(ROOT, out=False)
        ROOT.update()
        self.assertEqual(before, snapshot())

    def test_every_fix_it_names_is_a_class_tkwind_has(self):
        label = tk.Label(self.page, text="Hint")
        uc.apply(label, "bg-white fg-slate-300 text-[10]")
        label.pack()
        button = tk.Button(self.page, text="x")
        uc.apply(button, "bg-slate-100 fg-slate-900 px-0 py-0 rounded")
        button.pack()
        ROOT.update()
        found = self.findings()
        self.assertEqual(len(found), 4)
        for finding in found:
            parsed = uc.parse(finding["classes"])  # raises on an unknown class
            self.assertTrue(parsed)

    def test_contrast_ratio_is_the_wcag_one(self):
        self.assertAlmostEqual(uc.contrast_ratio("#000000", "#ffffff"), 21.0, places=2)
        self.assertAlmostEqual(uc.contrast_ratio("black", "white"), 21.0, places=2)
        self.assertAlmostEqual(uc.contrast_ratio("#ffffff", "#ffffff"), 1.0, places=2)
        with self.assertRaises(ValueError):
            uc.contrast_ratio("not a colour", "#ffffff")

    def test_an_empty_window_says_so(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            found = uc.audit(ROOT)
        self.assertEqual(found, [])
        self.assertEqual(buffer.getvalue().strip(), "No problems found.")


class DemoTests(unittest.TestCase):
    """The demos live in demos/, one file each, and say how to run themselves."""

    def setUp(self):
        self.folder = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "demos")

    def test_every_demo_is_one_file_with_a_docstring_and_a_run_line(self):
        names = sorted(name for name in os.listdir(self.folder)
                       if name.endswith(".py"))
        self.assertGreaterEqual(len(names), 3)
        for name in names:
            path = os.path.join(self.folder, name)
            with open(path, encoding="utf-8") as handle:
                source = handle.read()
            docstring = ast.get_docstring(ast.parse(source, path))
            self.assertTrue(docstring, name)
            self.assertIn("python demos/" + name, docstring, name)
            compile(source, path, "exec")

    def test_the_gallery_demo_is_the_window_python_m_tkwind_opens(self):
        with open(os.path.join(self.folder, "gallery.py"), encoding="utf-8") as handle:
            self.assertIn("uc.demo()", handle.read())

    def test_the_library_still_sits_at_the_root(self):
        root = os.path.dirname(self.folder)
        if not os.path.isfile(os.path.join(root, "tkwind.py")):
            # no checkout here, only an installed copy: nothing to check the layout of
            self.skipTest("running against an installed tkwind")
        self.assertFalse(os.path.isdir(os.path.join(root, "tkwind")))
        self.assertTrue(os.path.isdir(os.path.join(root, "tests")))
        for loose in ("describe_simple.py", "describe_test.py", "test.py"):
            self.assertFalse(os.path.isfile(os.path.join(root, loose)), loose)


class AuditKeyTests(unittest.TestCase):
    """Ctrl+Shift+A says the audit of the window, and prints it as it always did."""

    AUDIT_KEY = "<Control-Shift-KeyPress-a>"
    # state 5 is Control and Shift together; state 7 adds Caps Lock
    CAPS_OFF, CAPS_ON = 5, 7

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = 0
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh(bg="bg-white")
        # one widget that both arms the keys and carries a contrast problem
        self.label = tk.Label(self.page, text="Monthly report", anchor="w")
        uc.apply(self.label, "bg-white fg-slate-400 text-sm describe")
        self.label.pack(fill="x")
        ROOT.update()
        self.voice.said = []

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._unbind_describe_keys(ROOT)
        uc._WALK.pop(ROOT, None)
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()

    def press(self, sequence=None, keysym=None, state=None):
        """Press a key, keeping what it printed in self.printed."""
        ROOT.focus_force()
        ROOT.update()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            if keysym is None:
                ROOT.event_generate(sequence)
            else:
                ROOT.event_generate("<KeyPress>", keysym=keysym, state=state)
            ROOT.update()
        self.printed = buffer.getvalue()

    def test_the_key_goes_through_the_letters_table(self):
        self.assertEqual(uc.AUDIT_WINDOW_KEY, "Ctrl+Shift+A")
        self.assertEqual(uc.DESCRIBE_LETTERS["a"], "audit")
        # and it sits with the other three keys, not in a binding of its own
        self.assertEqual(ROOT.bind("<Control-Shift-A>"), "")

    def test_the_key_says_the_count_then_the_three_lines_then_the_class(self):
        self.press(self.AUDIT_KEY)
        said = self.voice.said
        self.assertEqual(len(said), 5)
        self.assertEqual(said[0], "1 problem found: 1 contrast.")
        self.assertIn("its text is slate-400 on white", said[1])
        self.assertTrue(said[2].startswith("WCAG AA asks for 4.5 to 1"))
        self.assertTrue(said[3].startswith("Replace fg-slate-400 with fg-slate-500."))
        self.assertEqual(said[4], "The last class to paste is fg-slate-500.")

    def test_the_key_fires_with_caps_lock_off_and_on(self):
        for keysym in ("a", "A"):
            for state in (self.CAPS_OFF, self.CAPS_ON):
                mark = len(self.voice.said)
                self.press(keysym=keysym, state=state)
                said = self.voice.said[mark:]
                self.assertEqual(len(said), 5, (keysym, state, said))
                self.assertTrue(said[0].startswith("1 problem found"), (keysym, state))

    def test_altgr_does_not_audit(self):
        mark = len(self.voice.said)
        self.press(keysym="a", state=self.CAPS_OFF | uc.ALT_STATE)
        self.assertEqual(self.voice.said[mark:], [])

    def test_the_terminal_still_gets_the_printout(self):
        self.press(self.AUDIT_KEY)
        printed = [line for line in self.printed.splitlines() if line]
        self.assertIn("its text is slate-400 on white", printed[0])
        self.assertEqual(printed[-1], "1 problem found: 1 contrast.")

    def test_the_printout_is_unchanged_by_the_key(self):
        self.press(self.AUDIT_KEY)
        called = io.StringIO()
        with contextlib.redirect_stdout(called):
            uc.audit(ROOT)
        self.assertEqual(self.printed, called.getvalue())

    def test_a_window_with_no_problems_says_so_in_one_line(self):
        uc.apply(self.label, "fg-slate-900")
        ROOT.update()
        self.press(self.AUDIT_KEY)
        self.assertEqual(self.voice.said, ["No problems found."])

    def test_with_no_voice_only_the_printout_happens(self):
        uc._SPEECH = FakeVoice(running=False)
        self.press(self.AUDIT_KEY)
        self.assertEqual(uc._SPEECH.said, [])
        self.assertIn("1 problem found", self.printed)

    def test_the_spoken_form_is_the_count_then_three_lines_each(self):
        findings = [
            {"kind": "contrast", "problem": "P1", "why": "W1", "fix": "F1",
             "classes": "fg-slate-500"},
            {"kind": "target-size", "problem": "P2", "why": "W2", "fix": "F2",
             "classes": "px-2 py-1"},
        ]
        self.assertEqual(uc._audit_spoken(findings),
                         ["2 problems found: 1 contrast and 1 target size.",
                          "P1", "W1", "F1", "P2", "W2", "F2",
                          "The last class to paste is px-2 py-1."])
        self.assertEqual(uc._audit_spoken([]), ["No problems found."])


class AuditFixKeyTests(unittest.TestCase):
    """Ctrl+Shift+F fixes the live window and writes a corrected copy beside the source."""

    FIX_KEY = "<Control-Shift-KeyPress-f>"

    # a small application, written to a real file so the copy has somewhere to go
    SOURCE = '''import tkinter as tk

import tkwind as uc


def build(parent):
    card = tk.Frame(parent)
    uc.apply(card, "bg-white p-4")
    card.pack(fill="both", expand=True)
    hint = tk.Label(card, text="Use the email", anchor="w")
    uc.apply(hint, "bg-white fg-slate-400 text-sm")
    hint.pack(fill="x")
    built = tk.Label(card, text="Built from parts", anchor="w")
    uc.apply(built, "bg-white " + "fg-slate-400")
    built.pack(fill="x")
    return card
'''

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = 0
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh(bg="bg-white")
        self.folder = tempfile.mkdtemp(prefix="tkwind-audit-")
        self.path = os.path.join(self.folder, "app.py")
        with open(self.path, "w", encoding="utf-8") as handle:
            handle.write(self.SOURCE)
        namespace = {"__name__": "app", "__file__": self.path}
        with open(self.path, encoding="utf-8") as handle:
            exec(compile(handle.read(), self.path, "exec"), namespace)
        # the window is built by the file, so every widget carries its line
        self.mark = tk.Label(self.page, text="arm the keys")
        uc.apply(self.mark, "bg-white fg-slate-900 describe")
        self.mark.pack()
        namespace["build"](self.page)
        ROOT.update()
        self.voice.said = []

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._unbind_describe_keys(ROOT)
        uc._WALK.pop(ROOT, None)
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        shutil.rmtree(self.folder, ignore_errors=True)

    def press(self):
        ROOT.focus_force()
        ROOT.update()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            ROOT.event_generate(self.FIX_KEY)
            ROOT.update()
        self.printed = buffer.getvalue()

    def copy_path(self):
        return os.path.join(self.folder, "app.audit-fixed.py")

    def test_the_key_is_in_the_letters_table(self):
        self.assertEqual(uc.FIX_WINDOW_KEY, "Ctrl+Shift+F")
        self.assertEqual(uc.DESCRIBE_LETTERS["f"], "fix")
        self.assertEqual(ROOT.bind("<Control-Shift-F>"), "")

    def test_the_window_is_fixed_and_the_audit_comes_back_clean(self):
        self.assertEqual(len(uc.audit(ROOT, out=False)), 2)
        self.press()
        self.assertEqual(uc.audit(ROOT, out=False), [])

    def test_it_says_what_was_fixed_and_where_the_copy_went(self):
        self.press()
        said = self.voice.said
        self.assertEqual(len(said), 2)
        self.assertEqual(said[0], "2 problems fixed: fg-slate-500.")
        self.assertIn("A corrected copy is in", said[1])
        self.assertIn("app.audit-fixed.py", said[1])
        self.assertIn("1 line rewritten", said[1])
        self.assertIn("1 class could not be placed there", said[1])

    def test_the_copy_holds_the_fix_and_leaves_the_original_alone(self):
        with open(self.path, "rb") as handle:
            before = handle.read()
        self.press()
        with open(self.path, "rb") as handle:
            self.assertEqual(handle.read(), before)
        with open(self.copy_path(), encoding="utf-8") as handle:
            copy = handle.read()
        self.assertIn('uc.apply(hint, "bg-white fg-slate-500 text-sm")', copy)
        # built from two strings, so its class string is not on the line and is
        # left exactly as it was rather than guessed at
        self.assertIn('uc.apply(built, "bg-white " + "fg-slate-400")', copy)
        self.assertEqual(len(copy.splitlines()), len(self.SOURCE.splitlines()))

    def test_the_copy_is_the_only_file_written(self):
        before = sorted(os.listdir(self.folder))
        uc.audit(ROOT, out=False)
        self.assertEqual(sorted(os.listdir(self.folder)), before)
        self.press()
        self.assertEqual(sorted(os.listdir(self.folder)),
                         sorted(before + ["app.audit-fixed.py"]))

    def test_nothing_to_fix_writes_nothing(self):
        self.press()
        os.remove(self.copy_path())
        before = sorted(os.listdir(self.folder))
        self.press()
        self.assertEqual(sorted(os.listdir(self.folder)), before)
        self.assertEqual(self.voice.said[-1], "Nothing to fix.")

    def test_it_prints_what_it_says(self):
        self.press()
        printed = [line for line in self.printed.splitlines() if line]
        self.assertEqual(printed[-2], "2 problems fixed: fg-slate-500.")
        self.assertIn("app.audit-fixed.py", printed[-1])


class KeysWithoutAMarkerTests(unittest.TestCase):
    """Audit and fix answer on any window tkwind styles; the reading stays opt-in."""

    AUDIT_KEY = "<Control-Shift-KeyPress-a>"
    FIX_KEY = "<Control-Shift-KeyPress-f>"
    WINDOW_KEY = "<Control-Shift-KeyPress-d>"
    NEXT_KEY = "<Control-Shift-KeyPress-j>"

    def setUp(self):
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()
        uc.OPENING_DELAY_MS = 0
        self.voice = FakeVoice()
        uc._SPEECH = self.voice
        self.page = fresh(bg="bg-white")
        # not one describe marker in this window
        self.label = tk.Label(self.page, text="Use the email", anchor="w")
        uc.apply(self.label, "bg-white fg-slate-400 text-sm")
        self.label.pack(fill="x")
        self.entry = tk.Entry(self.page)
        uc.apply(self.entry, "bg-white fg-slate-900")
        self.entry.pack(fill="x")
        ROOT.update()
        self.opened = list(self.voice.said)
        self.voice.said = []

    def tearDown(self):
        uc.OPENING_DELAY_MS = OPENING_DELAY
        uc.stop_describe()
        uc._unbind_describe_keys(ROOT)
        uc._WALK.pop(ROOT, None)
        uc._SPEECH = uc._SPEECH_UNTRIED
        uc._DESCRIBE_ON = True
        uc._SPEECH_ON = True
        uc._DESCRIBE_PRINTED = weakref.WeakSet()
        uc._DESCRIBE_PENDING = {}
        uc._SPOKEN_AT = weakref.WeakKeyDictionary()

    def press(self, sequence=None, keysym=None, state=None):
        ROOT.focus_force()
        ROOT.update()
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            if keysym is None:
                ROOT.event_generate(sequence)
            else:
                ROOT.event_generate("<KeyPress>", keysym=keysym, state=state)
            ROOT.update()
        self.printed = buffer.getvalue()

    def test_the_keys_are_bound_with_no_marker_in_the_window(self):
        self.assertEqual(len(uc._MARKED), 0)
        self.assertTrue(ROOT.bind("<KeyPress>"))
        self.assertNotIn(ROOT, uc._ARMED_ROOTS)

    def test_the_window_stays_silent_when_it_opens(self):
        self.assertEqual(self.opened, [])

    def test_ctrl_shift_a_says_the_audit(self):
        self.press(self.AUDIT_KEY)
        said = self.voice.said
        self.assertEqual(len(said), 5)
        self.assertTrue(said[0].startswith("1 problem found"))
        self.assertIn("its text is slate-400 on white", said[1])
        self.assertEqual(said[4], "The last class to paste is fg-slate-500.")

    def test_ctrl_shift_f_fixes_the_window(self):
        called = []
        original = uc._write_fixed_copies
        uc._write_fixed_copies = lambda applied: (
            called.append(len(applied))
            or "A corrected copy is in app.audit-fixed.py, 1 line rewritten.")
        try:
            self.press(self.FIX_KEY)
        finally:
            uc._write_fixed_copies = original
        self.assertEqual(called, [1])
        self.assertEqual(uc.audit(ROOT, out=False), [])
        self.assertEqual(self.voice.said[0], "1 problem fixed: fg-slate-500.")
        self.assertIn("A corrected copy is in", self.voice.said[1])

    def test_ctrl_shift_d_does_nothing_without_a_marker(self):
        self.press(self.WINDOW_KEY)
        self.assertEqual(self.voice.said, [])

    def test_the_walk_does_nothing_without_a_marker(self):
        self.press(self.NEXT_KEY)
        self.assertEqual(self.voice.said, [])
        self.assertNotIn(ROOT, uc._WALK)

    def test_typing_a_letter_still_reaches_the_widget(self):
        self.entry.focus_force()
        ROOT.update()
        self.entry.event_generate("<KeyPress>", keysym="d", state=0)
        ROOT.update()
        # the key reached the widget and typed its letter, and nothing was read out
        self.assertEqual(self.entry.get(), "d")
        self.assertEqual(self.voice.said, [])

    def test_a_toplevel_gets_its_own_handler(self):
        window = tk.Toplevel(ROOT)
        try:
            label = tk.Label(window, text="Hint")
            uc.apply(label, "bg-white fg-slate-400")
            label.pack()
            window.update()
            self.assertTrue(window.bind("<KeyPress>"))
            self.assertTrue(ROOT.bind("<KeyPress>"))
            self.assertNotEqual(window.bind("<KeyPress>"), ROOT.bind("<KeyPress>"))
        finally:
            try:
                window.destroy()
            except tk.TclError:
                pass
            ROOT.update()

    def test_stop_describe_lets_the_keys_go(self):
        uc.stop_describe()
        self.assertEqual(ROOT.bind("<KeyPress>"), "")
        # and nothing puts them back while it stays off
        plain = tk.Label(self.page, text="after")
        uc.apply(plain, "bg-white")
        plain.pack()
        ROOT.update()
        self.assertEqual(ROOT.bind("<KeyPress>"), "")


if __name__ == "__main__":
    unittest.main()
