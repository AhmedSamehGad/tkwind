# tkwind

![tkwind logo](https://raw.githubusercontent.com/AhmedSamehGad/tkwind/da9b8e47ab8acabb684d08750dfe50315ff16c93/assets/logo/tkwind-logo-512.png)

Tailwind-style class strings for Tkinter widgets.

You write `bg-slate-900 p-4 text-sm font-bold`, tkwind turns it into `bg`, `fg`, `font`
and padding options on the widget, and when the window is resized it re-applies whichever
`md:` / `lg:` / `xl:` / `2xl:` classes now fit.

It is one module, and it styles both classic `tk` widgets and `ttk` widgets from the same
class string. It depends on Pillow, which is what draws the rounded corners: Tk itself
cannot antialias a Canvas polygon, so the corners would be jagged without it.

## Links

- DevStorm: [devstorm.dev](https://devstorm.dev)
- Portfolio: [ahmedgad.devstorm.dev](https://ahmedgad.devstorm.dev)

## Install

```
pip install tkwind
```

That installs the current release, 0.2.1.

Python 3.9 or newer. Tkinter ships with Python; on some Linux distributions you also need
the system package (`sudo apt install python3-tk`). Pillow comes with tkwind, because the
rounded corners are drawn as images.

Install Pillow with pip, not from a distribution package that splits it up. tkwind needs
`PIL.ImageTk` to draw smooth corners, and some distros ship it separately (on Ubuntu,
`python3-pil` has no ImageTk and `python3-pil.imagetk` does). Without it tkwind still works,
but the corners come out hard-edged and it warns you once to say why.

## Quick start

```python
import tkinter as tk
from tkinter import ttk

import tkwind as uc

root = tk.Tk()
root.title("tkwind")
uc.apply(root, "bg-slate-100")

card = tk.Frame(root)
uc.apply(card, "bg-white p-6 m-6 border border-slate-200")
card.pack(fill="x")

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

**Spacing** - `p-*`, `px-*`, `py-*`, `pt-*`, `pb-*`, `pl-*`, `pr-*`, `m-*`, `mx-*`, `my-*`,
`mt-*`, `mr-*`, `mb-*`, `ml-*`, `space-x-*`, `space-y-*`, `gap-*`, `gap-x-*` and `gap-y-*`
use Tailwind's full spacing scale, including the fractional steps and `px` for one pixel:
`0.5`, `1.5`, `2.5`, `3.5`, then 1 through 96.

Padding is the widget's own inside space and margin is the space around it, and they reach
Tk by different roads. `p-*` becomes the widget's padding option. `m-*` becomes `padx` and
`pady` on your own `pack()` or `grid()` call, because that is the only place Tk spaces a
widget from its neighbours:

```python
uc.apply(card, "bg-white p-6 m-6")
card.pack(fill="x")            # 24px inside the card, 24px around it
```

You do not write the numbers in the geometry call, and your own `padx` still works: a margin
adds to whatever you pass. `mx-auto` and `my-auto` centre the widget on that axis instead of
padding it, which for `pack` is the anchor.

`space-x-*` and `space-y-*` go on the container and space its children from each other, and
`gap-*` does the same thing outside a flex container:

```python
uc.apply(column, "gap-3")
for name in ("One", "Two", "Three"):
    label = tk.Label(column, text=name)
    uc.apply(label, "bg-white")
    label.pack()
```

- A bare `gap-*` spaces along the direction the children are stacked: down for
  `pack(side="top")`, across for `pack(side="left")`. `gap-x-*` and `gap-y-*` name the axis.
- In a `grid`, `gap-*` lands between rows and between columns, and adds nothing to the first
  row or the first column.
- Inside a flex container `gap-*` is the layout's own spacing, and `gap-x-*` / `gap-y-*` pick
  one axis of it.
- Children added after the class still get the space, and a child's own margin adds to it.
  New children are picked up when the container resizes, so a fixed-size container (a Frame
  with `pack_propagate(False)`) wants its children styled, or added before the class goes
  on.

**Fonts** - `font-thin` through `font-black` are all accepted, but Tk draws only normal and
bold, so everything below `font-semibold` renders normal and everything from `font-semibold`
up renders bold. `font-italic` and `font-not-italic` set the slant.

**Borders** - `border` is 1px, `border-0`, `border-2`, `border-4` and `border-8` set the
width, and `border-{colour}` sets the colour. With no colour given a border uses `gray-200`,
which is Tailwind's default border colour.

**Corners** - `rounded`, `rounded-sm` through `rounded-3xl` and `rounded-full` round the
widget's actual corners, on the same scale as the spacing utilities, and a text widget's
padding is raised to match. See [Rounded corners](#rounded-corners) for how.

**States** - prefix any utility with `hover-`, `focus-` or `disabled-`, written either
`hover-bg-blue-700` or `hover:bg-blue-700`. Hover and focus work on `tk` and `ttk` widgets,
and the two stack: a focused button the pointer is over shows the hover colours on top of the
focus ones. `disabled-*` goes through the ttk style's own state map, so it applies to `ttk`
widgets and not to classic `tk` ones.

**Other** - `underline`, `line-through`, `truncate`, `leading-*` (a `tk.Text` only),
`cursor-*`, `ring-*` (Tk's highlight ring), `shadow-*` (a bevel, not a real shadow) and
`order-*` inside a flex container.

## Rounded corners

`rounded-*` rounds the widget itself, not a picture of it:

```python
card = tk.Frame(root)
uc.apply(card, "bg-white p-6 rounded-xl border border-slate-200")

pill = tk.Label(row, text="Confirmed")
uc.apply(pill, "bg-emerald-100 fg-emerald-700 text-xs px-3 py-1 rounded-full")
```

The scale is Tailwind's: `rounded-none` 0, `rounded-sm` 2px, `rounded` 4px, `rounded-md` 6px,
`rounded-lg` 8px, `rounded-xl` 12px, `rounded-2xl` 16px, `rounded-3xl` 24px, and
`rounded-full` for a pill. `rounded-[10]` works too. It combines with the rest of the class
string, so `bg-*`, `border-*`, a border width and `hover-bg-*` all shape the same corners,
and a rounded bordered card is one class string.

**How it works.** Tk cannot round a widget's own rectangle, so tkwind paints four corner
masks over it: small Canvases that put the colour behind the widget back into the corners
the shape cuts away, and draw the border along the arc. The widget keeps its background,
its text, its children, its class and its bindings; only the four corners are repainted.
The masks follow the widget when the window is resized, and `rounded-full` re-measures the
widget so a pill stays a pill.

**One border.** With `border-*` the widget's own frame is turned off, on `tk` widgets and on
the ttk style alike, and tkwind draws the whole edge itself: the arc at each corner and the
straight run between two arcs. Leaving the native frame on would put a square border under a
rounded one, and at the corners the two would show as a doubled line with a step where the
arc leaves the run.

Pillow renders each mask as an image, supersampled and scaled down, which is where the
smooth edge comes from, and Pillow is installed with tkwind, so that is the path you get.

If Pillow is missing, or is there without `PIL.ImageTk`, the library still works: the same
shape is drawn with Canvas items, which is the right geometry with hard pixel edges. The two
are not the same situation, so `uc.rounded_backend()` tells them apart:

| value | meaning |
| --- | --- |
| `"image"` | Pillow drew the corners, antialiased. What `pip install tkwind` gets. |
| `"canvas"` | Pillow is not installed, or `TKWIND_ROUND_BACKEND=canvas` forced it. |
| `"canvas-no-imagetk"` | Pillow is installed but `PIL.ImageTk` is not. tkwind warns once, when it first draws a rounded corner, saying so. |

Nothing else about your code changes either way. The same kind of switch covers the padding
rule below: `TKWIND_ROUND_PADDING=0` turns it off.

**Padding follows the radius.** A mask is a square at each corner, so text that starts
closer to an edge than the radius can land inside the cut. You do not have to size padding to
match the corner: on a widget that draws its own text, tkwind raises the padding to the
radius, on `padx` and `pady` for `tk` widgets and on the ttk style's own padding for `ttk`
ones. The rule is one line, minimum padding = the radius, so `rounded-3xl` on its own is
readable.

- A larger padding you set is kept, and the padding is only ever raised, never lowered:
  `rounded-lg px-6 py-6` keeps its 24px.
- Only text widgets are touched. A Frame's masks sit under its children, so a card can be
  `rounded-3xl p-2` and its contents stay where they are.
- `rounded-full` is the exception: its radius is half the widget's height, so raising the
  vertical padding would raise the radius with it and the widget would grow every time it
  was measured. It keeps your vertical padding and widens the horizontal one to the radius
  instead, which clears the two ends of the pill and leaves a pill a pill. A Frame has no
  text to protect, so a `rounded-full` Frame that is nearly square still masks its middle:
  use it on pills, on wide bars, or on a Frame with no text in it.
- To keep your own padding exactly as written, set `TKWIND_ROUND_PADDING=0` (or `off`). The
  padding is then yours alone, and a corner bigger than it reaches the text.

The masks are extra children of the widget they belong to (or of its parent, for a Label or
a Button). They are marked with `_uc_round_overlay`, and tkwind's own flex and wrap layout
skip them, so code that walks `winfo_children()` should skip them the same way.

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
- A state can be prefixed too: `md:hover-bg-blue-700` is a hover colour that only
  exists at `md` and wider, not a background colour that arrives with it.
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
- `gap-*` is the space between children, on the same scale as padding, and
  `gap-x-*` / `gap-y-*` pick one axis of it.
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

## Grid layout

Tk already has a grid geometry manager, so tkwind does not build one: `grid` marks a
container and its children are placed in it, in creation order, the way CSS auto-placement
fills a grid.

```python
form = tk.Frame(root)
uc.apply(form, "grid grid-cols-3 gap-3 p-4 bg-white")

for name in ("Name", "Email", "Phone"):
    label = tk.Label(form, text=name)
    uc.apply(label, "bg-white text-sm")

note = tk.Label(form, text="Everything above is optional")
uc.apply(note, "bg-white col-span-3")
```

- `grid` on its own is one column. `grid-cols-1` to `grid-cols-12` set equal-width columns,
  and the columns share the container's width as it is resized.
- Children fill the grid row by row. `col-span-*` takes more than one column and `row-span-*`
  more than one row, and a child that does not fit in what is left of a row starts the next
  one. A span wider than the grid is held to the grid's width.
- `gap-*` is the space between the columns and between the rows, and `gap-x-*` and `gap-y-*`
  pick one axis. The gap lands between the cells and adds nothing around the outside, and a
  child's own `m-*` adds to it.
- A cell stretches to fill its share: a widget the grid places is given `sticky="nsew"`, which
  is what CSS does with an item that has no size of its own.
- A child is placed when it or the container is styled, so style every child you want in the
  grid. A child the application places with its own `grid()` call keeps its place, and the
  cells it covers stay out of the auto-placement.
- Taking `grid` off the container hands the children back to plain geometry, so
  `md:grid-cols-2` can reshape a form as the window grows.

## Arbitrary values

Bracket syntax escapes the scale, as it does in Tailwind:

```python
uc.apply(button, "bg-[#1da1f2] text-[15] px-[1.5rem] rounded-[6] border-[3]")
```

Numbers are pixels and the `px` and `rem` suffixes are understood. Colours can be `#rgb`,
`#rrggbb`, or any X11 colour name Tk knows.

## Describing a widget

Write the word `describe` in a widget's class string, and that widget describes itself when the
window opens:

```python
save = ttk.Button(card, text="Save changes")
uc.apply(save, "bg-blue-600 fg-white px-4 py-2 rounded-lg describe")
```

Nothing else in the application calls anything. The window opens and is read out in two phases.
First its shape: the window itself, then one short line for each widget in layout order, so the
whole window arrives quickly. Then, straight after, the detail: each widget in full, one after
another, the same words the walk gives for it. On Windows with NVDA installed it is spoken;
anywhere else it is printed:

```
The window "Monthly report", 480 by 320 pixels, holding 5 widgets.
A frame, in the middle.
A label reading "Monthly report", across the top.
A text field, in the middle.
A ttk button reading "Save changes", down the left side.
Now the details, one widget at a time.
A frame. It is 480 by 320 pixels. Background slate-100, a very light grey-blue. 24 pixels of
padding on all sides. Styled by bg-slate-100 p-6. It takes 100 percent of the window's width and
100 percent of its height, in the middle.
... and then the same in full for the label, the text field and the button.
```

Every widget in the window is read, not only the marked ones: the marker says "read this window
out", and a widget that cannot take the keyboard, such as a Label, belongs in the picture as much
as the rest. Any of the three keys below stops the run at once, so a big window cannot talk for
minutes on end. The opening happens once per window, and a widget whose line has just been spoken is
not repeated when the keyboard lands on it straight afterwards.

Marked widgets are found wherever they are: inside frames and nested containers, `tk` and `ttk`
alike. The word paints nothing and changes no layout. An application with no marked widget prints
nothing at all.

The window also takes the keyboard when it opens. A Tk window started from a terminal does not
always get it: the terminal keeps it, and the window then answers no key at all, which is not
something a blind user can fix by clicking the window. A window that carries the marker takes the
keyboard itself, so the script can be launched and heard without touching anything else. On
Windows it also asks to be the front window for a moment, because Windows keeps the keyboard with
the front window. An application that does not use the marker is left alone.

`uc.stop_describe()` takes the marker off every widget that carried it and stops the reading, so
the application behaves as if the word had never been written. `uc.undescribe()` is the same
function under the name it was first asked for.

### Hearing it

Where NVDA is installed, the descriptions are spoken rather than printed. tkwind finds NVDA's own
controller client (`nvdaControllerClient64.dll`, or the 32-bit one for a 32-bit Python) in the
NVDA install directory on the machine, through the `NVDA_PATH` environment variable, the `nvda.exe`
entry Windows keeps for it, or the usual `Program Files` places, and asks it to say each
description. A marked widget also says itself again when it takes keyboard focus, so a window can
be read by walking through it with Tab, and a description that was just read out is not repeated.

`uc.describe_speech(False)` turns the speaking off and `uc.describe_speech(True)` turns it back
on; `uc.describe_speech()` with no argument says which it is. Speech is on by default wherever a
voice can be reached.

### The whole window, and the walk through it

Two of the keys work on any window tkwind styles, marked or not, because they only speak when
they are pressed:

- **Ctrl+Shift+A** audits the window: it says how many problems were found, then each finding in
  its three lines, then the class string to paste for the last one. The terminal still prints the
  whole audit, with the same findings and the count at the end; the key adds the voice to it, and
  in a window with no problems it says so in one line.
- **Ctrl+Shift+F** fixes the window: it puts every suggested class on the widget it belongs to,
  audits the window again, writes a corrected copy of the source beside the original, and says in
  two lines what was fixed and where the copy went. It never asks a question and never touches the
  original file.

The other three need the marker, and do nothing on a window without one: reading a window that was
never meant to speak is not what the marker promised.

- **Ctrl+Shift+D** reads the whole window again, in the same two phases as the opening: the shape
  of the window first, then every widget in full, and the walk starts again from the top.
- **Ctrl+Shift+J** and **Ctrl+Shift+K** walk the window one widget at a time, forwards and back,
  reading each one as it lands on it. J and K sit next to each other on the home row and J carries
  the physical bump, so they are found without looking and without leaving the keyboard. The walk
  covers every widget, including the ones that cannot take the keyboard: a Label never gets focus,
  so Tab alone would never reach it. It never moves the real keyboard focus, the list is fixed
  when the walk starts so pressing the key again goes on through the same widgets, and it starts
  again from the top once the window has been described.
- **F8** and **Shift+F8** walk it the same way, for anyone used to them.

Any of the keys stops the opening run, or a reading that is still going, wherever it has got to:
the rest of the queued lines are cut, and the key does what it says. After an interruption the walk is at the top, so the next
Ctrl+Shift+J gives the first widget and Ctrl+Shift+K the last. The controller NVDA exposes has no
way to say which line is being spoken, so the run cannot know how far it got; the walk starting
from the top is the one place it can pick up from.

A bare letter is never bound: a plain J would be typed into an Entry and lost before the
application could see it, and the walk would swallow the key from anyone typing.

Caps Lock being on is normal for anyone using it as the NVDA key. The keys are not matched by Tk at
all: one handler on the window reads each keypress, lowercases the key it was and looks at the
Control and Shift bits. Caps Lock is not one of the bits it looks at, so neither Caps Lock nor the
case the keyboard happens to report can break it.

Ctrl+Tab would have been the obvious key for the walk, but ttk's own Notebook already cycles its
tabs with it. Tk, ttk and Windows leave Ctrl+Shift+D, Ctrl+Shift+A, Ctrl+Shift+F, Ctrl+Shift+J and
Ctrl+Shift+K alone, and NVDA only takes a key while its own modifier is held down, so these reach
the application.

The same picture is a call, for anything that wants it in code:

```python
print(uc.describe_window(root))                    # the whole window, one paragraph
for line in uc.describe_window(root, lines=True):  # one widget per line
    print(line)
```

which reads like this:

```
The window "Monthly report", 480 by 320 pixels, holding 5 widgets. A frame, 480 by 320 pixels, it
takes 100 percent of the window's width and 100 percent of its height, in the middle. A label
reading "Monthly report", 432 by 38 pixels, it takes 90 percent of the window's width and 12
percent of its height, across the top.
```

The percentages are the widget's measured width and height against the window's measured width and
height, rounded to the nearest whole number, and "less than 1 percent" where a widget is too small
to round up. The position is the widget's centre against the window, cut into thirds: top, middle
or bottom, and left, centre or right.

With no NVDA, with NVDA not running, on Linux or macOS, or with speech turned off, there is no
voice to use: the descriptions are printed to the console exactly as they were before there was
any speech. A missing DLL is an ordinary case, not an error.

Every colour is named and then described: `slate-500` reads as `slate-500, a mid grey-blue`. A
colour from outside the theme is described from its own hue and lightness, so `bg-[#1da1f2]`
reads as `#1da1f2, a bright sky blue`. Sizes carry their unit, padding says which sides it is on,
and every state the widget has says what changes in it. A limit that would otherwise mislead is
said out loud: a `ring-*` on a `ttk` widget is reported as a ring that widget does not draw.

The same description is available directly, without the marker:

```python
print(uc.describe(save))                 # one paragraph
for line in uc.describe(save, lines=True):   # one sentence per line, for a screen reader
    print(line)
print(uc.describe_classes("bg-white p-4"))   # a class string, with no widget at all
```

`demos/describe_by_hand.py` and `demos/describe_demo.py` are runnable examples. The first prints
five widgets by hand; the second is the marker form, with no print call in it at all:

```
python demos/describe_demo.py
```

## Auditing a window

`uc.audit(window)` looks at every widget in a window and says what is wrong with it. It does not
stop at what is wrong: every finding comes with the class string that puts it right, ready to
paste into the widget's own class string.

```python
import tkwind as uc

uc.audit(window)
```

Each finding is three lines, so one can be heard once and acted on: what is wrong, why it
matters, and the class to write instead. This is a real run over a card with a heading, a hint, a
small button and a Continue button:

```
A label reading "Use the email you signed up with", at app.py line 17: its text is slate-400 on white, 2.6 to 1.
WCAG AA asks for 4.5 to 1 at this text size, so the letters are hard to make out.
Replace fg-slate-400 with fg-slate-500.
```

The file and line are where the widget was styled, which is the line to go and change. tkwind
records it in `apply()`, from the first frame outside its own code, so a finding points into your
source and never at the library's insides. The walk costs about 5 microseconds per styled widget,
once, when the window is built; `uc.capture_sites(False)` turns it off and no location is reported.

The findings come back as data too, one dictionary each, with the widget's path, the three lines,
the class to paste, the class it replaces, the file and line, and the numbers it was measured from:

```python
for finding in uc.audit(window, out=False):
    print(finding["widget"], finding["kind"], finding["classes"])
```

```python
{'widget': '.!frame.!label2', 'kind': 'contrast',
 'problem': 'A label reading "Use the email you signed up with", at app.py line 17: its text is slate-400 on white, 2.6 to 1.',
 'why': 'WCAG AA asks for 4.5 to 1 at this text size, so the letters are hard to make out.',
 'fix': 'Replace fg-slate-400 with fg-slate-500.',
 'classes': 'fg-slate-500', 'replaces': 'fg-slate-400',
 'file': '/home/you/app.py', 'line': 17,
 'measured': {'ratio': 2.56, 'required': 4.5, 'text_colour': '#94a3b8',
              'background': '#ffffff', 'fix_colour': '#64748b',
              'fix_ratio': 4.76, 'text_size_px': 14}}
```

Nothing here needs a screen reader to be installed: it measures the colours and sizes Tk actually
painted. The last line of a run counts what was found, and a window with nothing wrong says
`No problems found.`

**Ctrl+Shift+A** says the same audit out loud, on any window tkwind styles: the count first, then
each finding in its three lines, then the class to paste for the last one, and a window with
nothing wrong says `No problems found.` The printout happens either way; the key adds the voice. It
does not need the marker, because it only speaks when it is pressed.

**Ctrl+Shift+F** then puts every class the audit suggested on the widget it belongs to, audits the
window again, and writes a corrected copy of the source beside the original, named
`app.audit-fixed.py`. It says two lines: what was fixed, and where the copy went. The original file
is never opened for writing, and the copy only holds a change it is sure of. Where a class string
was built from variables, or spread over two `apply()` calls, the class string is not on the line
verbatim: that line is left exactly as it was and the spoken line says how many classes could not be
placed there. Guessing at a line you cannot check is worse than saying so.

### What it checks

- **Contrast between text and its background**, from the colours actually painted, against WCAG
  AA: 4.5 to 1 for ordinary text, and 3 to 1 for large text, which is 24 pixels or more, or 18.67
  pixels or more when bold. The fix is the nearest theme colour that reaches the ratio, so it is
  the smallest change that works rather than a jump to black.
- **The size of anything clickable**, against the 24 by 24 pixel minimum in WCAG 2.2 AA (Target
  Size). The fix is a padding class worked out from the padding the widget already has, because a
  Tk button starts with padding of its own and a smaller class would shrink it instead of growing
  it.
- **A widget that takes the keyboard and shows nothing when it does.** Tk's own highlight ring
  counts as something, so only a widget with that ring switched off, or a rounded widget whose
  corners replaced it, is reported. The fix is a focus class that draws a two pixel edge in
  blue-600.
- **Text smaller than 12 pixels**, the smallest size the theme itself offers. No WCAG rule sets a
  minimum text size, so this floor is our own and is a comfort floor, not a conformance one.

Every fix named is a class tkwind has, and the tests apply each one and measure the result: the
suggested colour is checked to reach the ratio the finding named, and the suggested padding to
reach the minimum size.

### What it does not check

- **A colour used as the only way to carry a meaning.** tkwind knows colours, not what they mean,
  and a red label is not always an error. Guessing here would report problems that are not there.
- **ttk widgets and focus.** A ttk widget draws a focus indicator of its own, out of the theme,
  and tkwind cannot measure it, so ttk widgets are not judged for focus at all.
- **Text widgets and focus.** An Entry or a Text shows a caret when it holds the keyboard, which
  is a visible indication, so those are not judged either.
- **Text on a transparent background**, because what shows through cannot be known from the
  widget.
- **The spacing exception in the target size rule**, and the other exceptions WCAG allows for
  inline or essential targets. Only the measured size is compared.
- **Whether a screen reader can name a widget.** A text field with no label beside it is a real
  problem, and it is not one that can be seen in a colour or a size.

## Demos

Every demo is one file in `demos/`, runs from the repository root, and imports the checkout it
sits in, so none of them needs tkwind installed to be run from a clone. Each one's docstring says
what it shows. They ship with the source as well as living in the repository, so
`pip download --no-binary :all: tkwind` unpacks them too. The scripts that used to sit loose in the
repository root and in `examples/` are all here now.

| Demo | Run it | What it shows |
| --- | --- | --- |
| Gallery | `python -m tkwind` or `python demos/gallery.py` | Every class family in one window, each example labelled with its own class string, reading itself out |
| Audit | `python demos/audit_demo.py` | A window with four deliberate accessibility problems, and the three-line findings that say what to write instead; add `--fixed` to see the same window with every suggested class applied |
| Describe | `python demos/describe_demo.py` | A small window that reads itself out from the `describe` marker alone, with the keys to read it again and walk it |
| Describe by hand | `python demos/describe_by_hand.py` | The same descriptions asked for one widget at a time, printed, with no marker anywhere |
| Contrast chart | `python demos/contrast_chart.py` | For every colour family, the first shade that reaches 4.5 to 1 on white and on slate-900, so a colour can be picked by ear |
| Rounded corners | `python demos/rounded_corners.py` | Every radius, on two backgrounds and at three widths, with which painter this machine used |
| Playground | `python demos/playground.py` | A scratch pad to edit: change a class string, run it again, hear what happened |

The gallery is the one `python -m tkwind` opens. Its window holds every class family at once,
with the sections colours, fonts, spacing, borders and corners, hover and focus, breakpoints,
flex and grid layout, and the marker itself. Each widget's own text is the class string that
styled it, so a screen reader says what produced what, and every example carries the `describe`
marker: the window reads itself out when it opens, Ctrl+Shift+D reads it again, Ctrl+Shift+A
audits it, Ctrl+Shift+F fixes it, and Ctrl+Shift+J and Ctrl+Shift+K walk it.

`uc.demo()` builds the same window and returns it, if you would rather open it from your own
code.

## What tkwind does not do

These utilities are rejected with `UnknownUtility` instead of being quietly accepted, because
Tk has no way to express them:

- `absolute`, `relative`, `inset-*`, `z-*` - the only positioning Tk has is `place()`, and
  stacking is widget order.
- `flex-1`, `grow`, `shrink`, `basis-*` - Tk sizes a widget by what it asks for, so there is
  no free space to divide. `w-full` and `h-full` are the real alternatives.
- `min-w-*`, `max-w-*`, `min-h-*`, `max-h-*`, `w-screen`, `h-screen` - a geometry manager
  gives a widget either the size it asked for or all the space available, with nothing in
  between to clamp.
- `divide-*`, `border-t`/`border-b`/`border-l`/`border-r` - Tk borders are drawn on all
  four sides or not at all.
- `-m-*` and `-space-x-*` - a negative margin needs a negative pad, and Tk rejects one
  (`bad pad value "-8": must be positive screen distance`), so the class is refused rather
  than half applied.
- `sm:` and `xs:` - not offered, see Breakpoints.
- `opacity-*`, `mix-blend-*`, `bg-gradient-*`, `outline-*` - Tk draws flat, opaque
  rectangles.
- `transform-*`, `rotate-*`, `scale-*`, `translate-*`, `transition-*`, `duration-*`,
  `animate-*` - no transforms and no animation in Tk.
- `tracking-*` - Tk fonts have no letter spacing.
- `overflow-*`, `line-clamp-*` - Tk widgets clip or scroll their own way.

Some classes are accepted but draw nothing, because there is nothing in Tk to draw them
with:

- `bg-transparent` parses, and then paints nothing: a Tk widget always paints its own
  background, so a label still needs a `bg-*` matching its parent.
- `items-*` / `justify-*` on a widget that is not a flex container.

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

## Tests

The suite is plain `unittest` and it opens real windows, so it needs Tk and a display. On a
desktop:

```
python -m unittest discover -s tests -t tests
```

On a machine with no display, such as a server:

```
xvfb-run -a python -m unittest discover -s tests -t tests
```

GitHub Actions runs the same suite on every push and pull request, on Python 3.9 to 3.13.
Pushing a tag that starts with `v` also builds the wheel and the sdist and publishes them to
PyPI with trusted publishing, so no API token is stored in the repository. The workflow is
`.github/workflows/ci.yml`, and the tag has to match the version in `pyproject.toml` and
`tkwind.__version__` or the build stops before it uploads anything.

## Status

tkwind is at 0.2.1 and is still being worked on. More of the Tailwind utility set is added
over time, working towards covering all of it.

## Licence

MIT. See `LICENSE`.

## Trademark

tkwind is not affiliated with, endorsed by, or sponsored by Tailwind Labs Inc. Tailwind CSS
is a trademark of Tailwind Labs Inc.
