# tkwind logo, chosen mark: navy tile

This is the mark Ahmed picked: the rounded square tile with "tk" and two wind waves, filled deep navy with no outline. Everything outside the tile is transparent, so the tile drops onto a white page or a dark page without a border or a box behind it.

## Files

| File | Use |
| --- | --- |
| `tkwind-A1-navy-tile-512.png` | the standard mark: PyPI sidebar, GitHub avatar, web |
| `tkwind-A1-navy-tile-2048.png` | master for high-DPI, print at large size, social previews |
| `tkwind-A1-navy-tile-256.png`, `-128.png` | app icons, lists, larger thumbnails |
| `tkwind-A1-navy-tile-64.png`, `-32.png` | small icons, favicon sources |
| `tkwind-A1-navy-tile.svg` | vector source, any size |
| `tkwind-A1-navy-tile-preview.png` | the check sheet: 512 on white and on dark, then 128, 64 and 32 on both |

Every PNG is transparent outside the rounded tile and carries the navy inside it.

## Colours

- navy tile `#0A1A2F`
- letters `#FFFFFF` (17.5:1 on the navy)
- waves `#0EA5E9` (6.3:1 on the navy)

## Geometry

512 canvas. Tile 384 px across, corner radius 100, no stroke. "tk" in Poppins Bold at 210 px with letterspacing tightened 2 percent, centred at x 256, y 206. Two waves below, each 140 px wide, 18 px thick, rounded ends, at y 330 and y 372, amplitude 16.

## Fonts

Letterforms are outlined from Poppins Bold. Poppins is licensed under the SIL Open Font License, so shipping these outlines is fine, and the SVG needs no font installed to render.

## Not Tailwind

One flat blue, a rounded square, two hand-drawn wind curves. Nothing here uses the Tailwind logo, its shape, or its blue-to-cyan gradient. "Tailwind-style" is fine as a description of the class strings the library handles, but nothing should imply affiliation.
