# tkwind

![tkwind logo](https://raw.githubusercontent.com/AhmedSamehGad/tkwind/da9b8e47ab8acabb684d08750dfe50315ff16c93/assets/logo/tkwind-logo-512.png)

Tailwind-style class strings for Tkinter widgets.

You write `bg-slate-900 p-4 text-sm font-bold`, tkwind turns it into `bg`, `fg`, `font`
and padding options on the widget, and when the window is resized it re-applies whichever
`md:` / `lg:` / `xl:` / `2xl:` classes now fit.

It is one module, it has no dependencies, and it styles both classic `tk` widgets and
`ttk` widgets from the same class string.

## Links

- DevStorm: [devstorm.dev](https://devstorm.dev)
- Portfolio: [ahmedgad.devstorm.dev](https://ahmedgad.devstorm.dev)

## Install

```
pip install tkwind
```

Python 3.9 or newer. Tkinter ships with Python; on some Linux distributions you also need
the system package (`sudo apt install python3-tk`).

## Quick start

```python
import tkinter as tk
from tkinter import ttk

import tkwind as uc

root = tk.Tk()
root.title("tkwind")
uc.apply(root, "bg-slate-100")

card = tk.Frame(root)
uc.apply(card, "bg-white p-6 border border-slate-200")
card.pack(fill="x", padx=24, pady=24)

title = tk.Label(card, text="Monthly report", anchor="w")
uc.apply(title, "bg-white fg-slate-900 text-xl font-bold pb-2")
title.pack(fill="x")

body = tk.Label(card, text="Styled by class strings, not by hand.", anchor="w")
uc.apply(body, "bg-white fg-slate-500 text-sm pb-4")
body.pack(fill="x")

save = ttk.Button(card, text="Save changes")
uc.apply(save, "bg-blue-600 fg-white text-sm font-bold px-4 py-2 hover-bg-blue-700")
save.pack(anchor="w")

root.mainloop()
```

`uc.apply(widget, "classes")` styles the widget and returns the style dict it resolved.
Classes are read left to right and the last one wins, the same way CSS works:

```python
>>> uc.parse("p-4 px-2")
{'padx': 8, 'pady': 16}
```

An unknown class raises `uc.UnknownUtility` instead of being ignored, so a typo is not a
silently unstyled widget. Pass `strict=False` to `parse()` if you would rather collect them
in the returned dict under `unknown`.

## Class names

The theme is Tailwind v3.4's default theme with the rem values converted to pixels at
1rem = 16px, so `p-4` is 16px and `text-sm` is 14px.

**Colours** - `bg-*` paints the background, `fg-*` paints the text. All 22 families from
`slate` to `rose` in shades 50 to 950, plus `white`, `black` and `transparent`:

```python
uc.apply(card, "bg-white")
uc.apply(label, "fg-emerald-700")
uc.apply(badge, "bg-rose-500 fg-white")
```

`text-*` is the font size, not the colour, so a widget can carry both `text-sm` and
`fg-slate-700`. Sizes run `text-xs` 12px through `text-9xl` 128px, and `text-left`,
`text-center` and `text-right` align the widget's own content.

**Spacing** - `p-*`, `px-*`, `py-*`, `pt-*`, `pb-*`, `pl-*`, `pr-*` and `gap-*` use
Tailwind's full spacing scale, including the fractional steps and `px` for one pixel:
`0.5`, `1.5`, `2.5`, `3.5`, then 1 through 96.

**Fonts** - `font-thin` through `font-black` are all accepted, but Tk draws only normal and
bold, so everything below `font-semibold` renders normal and everything from `font-semibold`
up renders bold. `font-italic` and `font-not-italic` set the slant.

**Borders** - `border` is 1px, `border-0`, `border-2`, `border-4` and `border-8` set the
width, and `border-{colour}` sets the colour. With no colour given a border uses `gray-200`,
which is Tailwind's default border colour.

**Corners** - `rounded`, `rounded-sm` through `rounded-3xl` and `rounded-full` are parsed and
kept on the style dict, but Tk widgets are square, so they paint nothing. See the limits
below.

**States** - prefix any utility with `hover-` or `disabled-`, written either `hover-bg-blue-700`
or `hover:bg-blue-700`. Hover works on `tk` and `ttk` widgets. `disabled-*` goes through the
ttk style's own state map, so it applies to `ttk` widgets and not to classic `tk` ones.

**Other** - `underline`, `line-through`, `truncate`, `leading-*` (a `tk.Text` only),
`cursor-*`, `ring-*` (Tk's highlight ring), `shadow-*` (a bevel, not a real shadow) and
`order-*` inside a flex container.

## Breakpoints

A class can be limited to a window width:

```python
uc.apply(title, "text-2xl xl:text-4xl")
uc.apply(row, "flex flex-row lg:flex-col")
```

| prefix | applies at |
| --- | --- |
| `md:` | 768 px |
| `lg:` | 1024 px |
| `xl:` | 1280 px |
| `2xl:` | 1536 px |

There is no `sm:` and no `xs:`. tkwind is for desktop windows, so layouts start at the small
end and grow.

- The width that counts is the window's own width, never the screen's and never the
  container's.
- A prefixed class applies at its breakpoint and at every wider one, so `md:w-full` is still
  in force at `lg`.
- When two breakpoints set the same property the wider one wins: `md:bg-slate-100
  lg:bg-slate-800` is slate-100 at 900px and slate-800 at 1100px.
- A prefixed class beats an unprefixed class of the same property once it applies.
- Resizing re-resolves every styled widget in the window, 120 ms after the last resize
  event. A class that stops applying puts the widget's previous value back.

## Flex layout

Tk has no flexbox, so tkwind builds one on `pack`, `place` and spacer frames. Put `flex` on a
container and its children lay themselves out as you style them:

```python
column = tk.Frame(root)
uc.apply(column, "flex flex-col gap-3 p-6 bg-slate-900")

row = tk.Frame(column)
uc.apply(row, "flex flex-row gap-2 justify-center w-full bg-slate-900")

for text in ("One", "Two", "Three"):
    button = tk.Button(row, text=text)
    uc.apply(button, "bg-blue-600 fg-white text-sm font-bold px-4 py-2")
```

- `flex` marks a container, `flex-row` and `flex-col` pick the direction.
- `gap-*` is the space between children, on the same scale as padding.
- `items-start`, `items-center`, `items-end` and `items-stretch` align children on the cross
  axis; `justify-start`, `justify-center`, `justify-end` and `justify-between` distribute
  them on the main axis, using spacer frames because `pack` cannot distribute free space.
- `order-*` reorders children inside the container.
- `w-full` and `h-full` mean `pack(fill="x")` and `pack(fill="y")`.
- A child that already has a geometry manager is left alone, so your own `pack()`, `grid()`
  or `place()` always wins.

`flex-wrap` on a row container is real wrapping: children are measured and placed by hand,
as many per line as fit, and a new line starts when the next one would overflow. It is row
only, `justify-*` does not apply under wrap, and the container sets its own height from the
lines it drew.

## Arbitrary values

Bracket syntax escapes the scale, as it does in Tailwind:

```python
uc.apply(button, "bg-[#1da1f2] text-[15] px-[1.5rem] rounded-[6] border-[3]")
```

Numbers are pixels and the `px` and `rem` suffixes are understood. Colours can be `#rgb`,
`#rrggbb`, or any X11 colour name Tk knows.

## What tkwind does not do

These utilities are rejected with `UnknownUtility` instead of being quietly accepted, because
Tk has no way to express them:

- `grid`, `grid-cols-*`, `col-span-*`, `absolute`, `relative`, `inset-*`, `z-*` - the only
  positioning Tk has is `place()`, and stacking is widget order.
- `flex-1`, `grow`, `shrink`, `basis-*` - Tk sizes a widget by what it asks for, so there is
  no free space to divide. `w-full` and `h-full` are the real alternatives.
- `min-w-*`, `max-w-*`, `min-h-*`, `max-h-*`, `w-screen`, `h-screen` - a geometry manager
  gives a widget either the size it asked for or all the space available, with nothing in
  between to clamp.
- `space-*`, `divide-*`, `border-t`/`border-b`/`border-l`/`border-r` - Tk borders are drawn
  on all four sides or not at all.
- `sm:` and `xs:` - not offered, see Breakpoints.
- `opacity-*`, `mix-blend-*`, `bg-gradient-*`, `outline-*` - Tk draws flat, opaque
  rectangles.
- `transform-*`, `rotate-*`, `scale-*`, `translate-*`, `transition-*`, `duration-*`,
  `animate-*` - no transforms and no animation in Tk.
- `tracking-*` - Tk fonts have no letter spacing.
- `overflow-*`, `line-clamp-*` - Tk widgets clip or scroll their own way.

Some classes are accepted but draw nothing, because there is nothing in Tk to draw them
with:

- `rounded-*` is parsed and kept on the style dict, but Tk widgets are square. Real rounded
  corners need a Canvas-drawn widget with its own layout and hit testing.
- `bg-transparent` parses, and then paints nothing: a Tk widget always paints its own
  background, so a label still needs a `bg-*` matching its parent.
- `gap-*` outside a flex container, and `items-*` / `justify-*` on a widget that is not a
  flex container.

And some classes work only where Tk has something to hang them on:

- `shadow-*` is a raised bevel of 1 to 5 pixels, not a blurred shadow, and it does nothing
  on classic Buttons, which tkwind forces flat so hover colours work.
- `ring-*` is Tk's highlight ring, so it does nothing on `ttk` widgets, and a `border-*`
  colour is ignored while a ring is set because both use the same option.
- `leading-*` needs a `tk.Text`; a Label has no line-spacing option.
- `truncate` needs a label that gets a width from its parent.
- `text-center` on a `ttk.Button` or `ttk.Entry` does nothing, because neither widget has an
  anchor option.
- `w-*` and `h-*` only apply where Tk means pixels: `Frame`, `Toplevel` and `Canvas`. On a
  Button, Label or Entry those options mean characters, so they are skipped.

## Status

tkwind is at 0.1.0 and is still being worked on. More of the Tailwind utility set is added
over time, working towards covering all of it.

## Licence

MIT. See `LICENSE`.

## Trademark

tkwind is not affiliated with, endorsed by, or sponsored by Tailwind Labs Inc. Tailwind CSS
is a trademark of Tailwind Labs Inc.
