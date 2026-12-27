# Changelog

Released versions before 0.1.5 are recorded on the PyPI release page:
<https://pypi.org/project/tkwind/#history>.

## 0.1.5

The spacing family, so a class string can lay a page out without hand-written numbers in
`pack()` and `grid()`.

### Added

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

### Not added

- Negative margins (`-m-4`, `-space-x-2`). Tk refuses a negative pad, so these stay
  `UnknownUtility` rather than being accepted and then failing at layout time.

### Docs

- The README quick start uses `m-6` on the card instead of `pack(padx=24, pady=24)`, and the
  spacing section covers margins, `space-*` and the axis forms of `gap-*`.
