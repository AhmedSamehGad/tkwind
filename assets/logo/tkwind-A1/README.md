# tkwind logo, A1

Final mark: rounded square tile with "tk" and two wind waves beneath.

## Which file to use where

| Need | File |
| --- | --- |
| Main mark, any background, favicon, PyPI sidebar, GitHub avatar, dark UI | `tkwind-A1-solid-dark-*.png` |
| Light UI where the dark tile feels heavy | `tkwind-A1-solid-light-*.png` |
| Print, one colour, black on white | `tkwind-A1-mono-black-*.png` |
| One colour, white on dark or over a photo | `tkwind-A1-mono-white-*.png` |
| Website header, README banner, docs | `tkwind-A1-lockup-light.*` / `tkwind-A1-lockup-dark.*` |
| Browser tab | `tkwind-A1-favicon.ico` (16, 32, 48, 64 px frames) |
| Vector editing, any size | the matching `.svg` |

## Sizes

PNGs come at 2048, 512, 256, 128, 64 and 32 px, for each of the four versions. The name carries the version and the size: `tkwind-A1-<version>-<size>.png`, and every file is exactly that many pixels square.

- 512 is the standard mark for a PyPI sidebar, a GitHub avatar and most web use.
- 2048 is the master for high-DPI screens, print at large size, and social preview images.
- 128, 64 and 32 cover app icons, favicons and lists.

Lockups are 1532x640 PNG and a 766x320 SVG. The .ico holds 16, 32, 48 and 64 px frames.

## Colours

- deep slate `#0F172A` (tile on the dark version, letters on the light version)
- pale slate `#E2E8F0` (tile on the light version)
- white `#FFFFFF` (letters on the dark version)
- brand blue `#0EA5E9` (the two waves)
- mono versions are pure `#000000` and pure `#FFFFFF`

The solid versions carry their own background inside the square, so they need no backdrop. The mono versions are transparent.

## Geometry

512 canvas, tile 384 px across, corner radius 100. "tk" in Poppins Bold at 210 px with letterspacing tightened 2 percent, centred at x 256, y 206. Two waves below, each 140 px wide, 18 px thick, rounded ends, at y 330 and y 372, amplitude 16.

## Fonts

Letterforms are outlined from Poppins Bold ("tk") and Poppins SemiBold (the "tkwind" wordmark). Poppins is licensed under the SIL Open Font License, so shipping these outlines is fine. No font file is needed to render the SVGs.

## Not Tailwind

The mark uses one flat blue and a rounded square. It does not use the Tailwind logo, its shape, or its blue-to-cyan gradient. Keep any public description to "a rounded tile with tk and two wind waves"; "Tailwind-style" is fine as a description of the class strings the library handles, but nothing should imply affiliation.
