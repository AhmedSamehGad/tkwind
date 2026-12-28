# Changelog

Released versions before 0.1.5 are recorded on the PyPI release page:
<https://pypi.org/project/tkwind/#history>.

## Unreleased

### Grid

- **`grid`**: a container lays its children out in Tk's own grid. The children fill it row by
  row in creation order, the way CSS auto-placement does, and `grid-cols-1` to `grid-cols-12`
  set equal-width columns that share the container's width as it resizes.
- **`col-span-*` and `row-span-*`**: a child takes more than one column or more than one row,
  and a child that no longer fits in what is left of a row starts the next one. A span wider
  than the grid is held to the grid's width.
- **`gap-*` inside a grid container** is the space between the columns and between the rows,
  with `gap-x-*` and `gap-y-*` for one axis, nothing added around the outside, and a child's
  own margin adding to it.
- **A child the application places itself** with its own `grid()` call keeps its place, and the
  cells it covers stay out of the auto-placement. Taking `grid` off the container hands the
  children back to plain geometry, so `md:grid-cols-2` can reshape a form as the window grows.

## 0.2.1

The audit, the two keys that speak and apply it, and the demos gathered into one folder.
Nothing that was in 0.2.0 changes: every class string that worked there draws the same, and the
new work sits beside it.

### Audit

- **`audit(window)`**: every widget in a window is checked, and each problem comes back as three
  lines said once: what is wrong, why it matters, and the class string that puts it right, ready
  to paste into that widget's own class string. The findings are returned as data as well, one
  dictionary each, with the widget's path, the three lines, the class to paste, the class it
  replaces and the numbers it was measured from. A widget can be handed over instead of a window,
  and then it is checked along with everything inside it.
- **What it measures**: the contrast of text against the background actually painted, against WCAG
  AA at the text size in use (4.5 to 1, or 3 to 1 for text of 24 pixels or more, or 18.67 pixels
  when bold); the size of anything clickable, against the 24 by 24 pixel minimum in WCAG 2.2 AA;
  a widget that takes the keyboard and shows nothing when it does; and text under 12 pixels, the
  smallest size the theme itself offers.
- **Every fix is a class tkwind has, and it is measured**: the colour suggested is the nearest one
  in the theme that reaches the ratio the finding named, and the padding suggested is worked out
  from the padding already in use, so the widget grows to the minimum instead of shrinking under
  a smaller class. The tests apply each fix and measure the result.
- **Every finding says where the widget was styled**: the file and the line, taken from the first
  frame outside tkwind's own code as `apply()` runs, so a finding points into your source and never
  at the library's insides. The location is in the spoken lines and in each returned dictionary.
  It is recorded once, when the widget is first styled, at about 5 microseconds per widget, and
  `capture_sites(False)` turns it off for a window that would rather not pay it; a finding whose
  location was not recorded then says what is wrong without one rather than guessing.
- **What it leaves out, and says so**: a colour used as the only signal, a ttk widget's focus
  indicator, the caret in a text widget, text on a transparent background and WCAG's spacing
  exception are not judged, because tkwind cannot measure them. `README.md` lists each one beside
  the checks it does make.
- **`contrast_ratio(one, two)`**: the WCAG contrast ratio between two colours, from 1 to 21.

### Keys

- **Ctrl+Shift+A** speaks the audit of the window it is pressed on: the count first, then each
  finding in its three lines, and a window with nothing wrong says `No problems found.` The
  printout happens either way; the key adds the voice.
- **Ctrl+Shift+F** puts every class the audit suggested on the widget it belongs to, audits the
  window again, and writes a corrected copy of the source beside the original, named
  `<name>.audit-fixed<extension>`. It says two lines: what was fixed, and where the copy went. The
  original file is never opened for writing, and nothing is written on import, on audit or on any
  other path: only the keypress writes. A class string that is not on its line verbatim, because it
  was built from variables or spread over two `apply()` calls, is left exactly as it was, and the
  spoken line says how many classes could not be placed there.
- **Both keys answer on every window tkwind styles**, not only on a window that carries the
  `describe` marker. The marker still decides which windows read themselves out when they open, so
  a window without it stays quiet until a key asks.

### Demo

- **The demos live in `demos/`**: one file each, run from the repository root, importing the
  checkout they sit in so none of them needs tkwind installed. The gallery is still what
  `python -m tkwind` opens; the audit demo builds a window with four deliberate problems and
  prints what to write instead, and `--fixed` applies every suggested class and audits again; the
  describe demo reads itself out from the marker alone; the contrast chart prints, for every
  colour family, the first shade that reaches 4.5 to 1 on white and on slate-900. The scripts that
  were loose in the repository root moved in with them: `describe_simple.py`,
  `describe_test.py`, `examples/rounded.py` and `test.py` are now `demos/describe_demo.py`,
  `demos/describe_by_hand.py`, `demos/rounded_corners.py` and `demos/playground.py`. The library
  stays at the repository root, so `import tkwind` is unchanged.
- **`demo()`**: one window that shows every class family in one place, and `python -m tkwind`
  opens it. Each example's own text is the class string that styled it, so the description says
  what produced what, and every example carries the `describe` marker, so the window reads
  itself out when it opens and the keys and the walk work over it. Colours, fonts, spacing,
  borders and corners, hover and focus, breakpoints, flex and grid layout and the marker
  itself each have a section, and a line at the top of the breakpoints section says which
  breakpoint the window is at and changes as the window is resized.

### Describe

- **The frames a flex container puts between its children** to distribute free space are an
  implementation detail, so `describe_window()` and the walk no longer read them out as
  widgets with no classes on them.
- **A window closed while its opening reading is still waiting** no longer leaves an `after()`
  behind, so nothing prints a Tcl error about a command that has gone.

## 0.2.0

Describe, and the spacing family, in one release. The spacing classes were on PyPI for a
day as 0.1.5; 0.2.0 is the release that carries them together with describe, so this is
the one to install.

### Describe

- **The `describe` marker**: the word in a class string, `uc.apply(save, "bg-blue-600 describe")`,
  marks a widget, and when the window opens the window is read out in two phases: its shape first
  (the window itself, then one short line for each widget in layout order), and then each widget
  in full, one after another. No print call is needed in the application, marked widgets inside
  frames and nested containers are found, and both `tk` and `ttk` widgets work. The word paints
  nothing and changes no layout, and an application with no marked widget reads nothing at all.
- **`describe(widget)`**: what a widget looks like, in words. A colour is named and then described
  (`slate-500, a mid grey-blue`), a size carries its unit, padding says which sides it is on, and
  every state the widget has says what changes in it. `lines=True` returns the sentences as a
  list, one per line, for a screen reader. `describe_classes()` does the same for a class string
  with no widget, and `describe_test.py` at the root is a runnable example.
- **`describe_window(window)`** describes the whole window: the window itself with its title and
  size, then every widget inside it in layout order, each with what it is, the text it shows, its
  own size, how much of the window's width and height it takes, and where it sits.
- **Speaking the descriptions**: where NVDA is installed, a description is spoken through NVDA's
  own controller client instead of printed, and a marked widget says itself again when it takes
  keyboard focus. The client DLL is found from the NVDA install directory, the `NVDA_PATH`
  environment variable, the `nvda.exe` entry Windows keeps, or the usual `Program Files` places.
  No NVDA, NVDA not running, no Windows, or no DLL: the descriptions are printed exactly as
  before, and nothing else changes.
- **`describe_speech(on=None)`** turns the speaking off and on, and reports which it is. It is on
  by default wherever a voice can be reached.
- **The window takes the keyboard when it opens**: a Tk window started from a terminal does not
  always get it, and the window then answers no key at all, which a blind user cannot fix by
  clicking it. A window that carries the marker takes the keyboard itself when the opening run
  begins, and on Windows asks to be the front window for a moment so the console cannot keep it.
  An application without the marker is left alone.
- **Three keys** on every window that has a marked widget: **Ctrl+Shift+D** reads the whole window
  again in the same two phases as the opening, and **Ctrl+Shift+J** / **Ctrl+Shift+K** walk it one
  widget at a time, forwards and back, reading each as it lands on it, including widgets that
  cannot take the keyboard. The walk never moves the real focus, keeps its list while it is used,
  and starts again from the top after the window has been described. J and K are under the hand on the home row; F8 and Shift+F8 walk it
  the same way for anyone used to them. A bare letter is never bound, since it would be typed into
  an Entry and lost. Ctrl+Tab was the obvious choice for the walk and was left alone because
  ttk's Notebook cycles its tabs with it. Any of the keys stops the opening run where it has got
  to, cutting the rest of the queued lines, and the walk starts again from the top.
- **`stop_describe()`** takes the marker off every widget that carried it, unbinds the keys and
  stops the reading, so the application behaves as if the class had never been there.
  `undescribe()` is an alias.
- **`focus-*`**: the keyboard state, alongside `hover-*`. It changes the widget while the widget
  holds the focus and puts it back when the focus leaves, on `tk` and `ttk` widgets alike. Hover
  and focus stack, with hover on top. Tk sends a focus event to a widget's parents as well, so a
  container only lights up when it is the widget holding the focus.

### Spacing

Margins, auto margins, `space-x-*` / `space-y-*` and `gap-*` outside a flex container, so a
class string can lay a page out without hand-written numbers in `pack()` and `grid()`.

- **Margins**: `m-*`, `mx-*`, `my-*`, `mt-*`, `mr-*`, `mb-*`, `ml-*` on the full spacing
  scale, plus the bracket form (`m-[13]`, `mt-[1.5rem]`). A margin is `padx` / `pady` on
  the widget's own `pack()` or `grid()` call, so it works with either geometry manager and
  on both `tk` and `ttk` widgets. Your own `padx` and `pady` are kept, and the margin adds
  to them.
- **Auto margins**: `mx-auto`, `my-auto` and the four one-sided forms centre the widget on
  that axis instead of padding it. In `pack` that is the anchor; in `grid` the cell already
  centres, so it means no padding.
- **`space-x-*` and `space-y-*`** on a container: the space between its children, applied to
  every child after the first.
- **`gap-x-*` and `gap-y-*`**, and the bracket form for both.

### Changed

- **`gap-*` works outside a flex container.** It used to parse and do nothing. It now spaces
  the children along the direction they are stacked, and in a `grid` it lands between rows
  and between columns.
- Inside a flex container `gap-x-*` and `gap-y-*` are honoured, and `flex-wrap` rows use
  them for the space between items and between lines.
- `flex-wrap` measures child margins as part of each child, so a wrapped row keeps them.

### Fixed

- The opening run lost the first widgets: it queued the descriptions behind NVDA's own
  announcement of the new window, so the opening ones were cut off. It now waits for the window to
  settle, cancels once, and queues the lines in order with nothing cancelled in between.
- The opening run only ever read the widgets that carried the marker, so a window's other widgets
  never arrived unless the keyboard happened to reach them. It now reads the whole window, the
  shape first and then every widget in full, and a widget that cannot take the keyboard, such as a
  Label, is in it like any other.
- **Ctrl+Shift+D, Ctrl+Shift+J and Ctrl+Shift+K did nothing while Caps Lock was on.** Tk counts
  Caps Lock as a modifier of its own, and the keyboard reports a shifted letter in whichever case
  it likes, so the key patterns did not match. The keys are read in code now: one handler on the
  window lowercases the key it was, checks the Control and Shift bits, and ignores Caps Lock and
  everything else, so nothing depends on how Tk spells the modifiers. One keypress is still one
  step, and a plain letter still types.
- A `hover-*` on a `ttk` widget built its style without the `disabled-*` colours, so a widget that
  was both hovered and disabled lost them. Both variants carry them now.
- `truncate` raised `unknown option "-text"` on any widget that has no text of its
  own: a Frame, a Canvas, a Listbox, a Text, a Toplevel, a `ttk.Frame`, a
  `ttk.Treeview`, a `ttk.Notebook`. It is now skipped on those, the way `w-*` is
  skipped where Tk has no pixel width.
- Styling a `ttk.Progressbar` or a `ttk.Scale` raised `Layout
  Horizontal.UC...TProgressbar not found`. The generated style now keeps the
  widget's own style in front of it, orientation and all, so the layout is found.
- A second `apply()` now adds to the first instead of fighting it: a class the
  new string names takes the later value, a class it does not name keeps what it
  had, and the widget and its stored style no longer disagree about what is on it.
  An empty class string clears the widget, and a breakpoint that stops applying
  still takes its own classes off.
- `justify-center` spread its children across the row instead of keeping them
  together in the middle.
- Destroying a child of a flex row left the layout as it was: the gap moved onto
  the child that became first, and a spacer stayed behind. The row now lays itself
  out again when a child goes.
- `order-*` was ignored for a child added after the ordered one.
- A flex class that stopped applying, such as `md:flex md:flex-row` at a narrow
  width, left the container laying its children out. Losing the class now puts the
  children back to a plain pack.
- `md:hover-*` and `md:disabled-*` were applied as plain classes at the
  breakpoint, so the hover colour became the background. A state under a
  breakpoint is a state now.
- Dropping `cursor-*` from a ttk widget left the cursor behind.
- `underline` and `line-through` were lost in a second Tk root in the same
  process, because the cached font belonged to the first interpreter.

### Not added

- Negative margins (`-m-4`, `-space-x-2`). Tk refuses a negative pad, so these stay
  `UnknownUtility` rather than being accepted and then failing at layout time.

### Docs

- The README quick start uses `m-6` on the card instead of `pack(padx=24, pady=24)`, and the
  spacing section covers margins, `space-*` and the axis forms of `gap-*`.
