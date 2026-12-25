# Iso Soda

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

A pixel-art soda vending machine you can take apart with a slider. Draw a flat 22 × 28 pixel front, shift the image diagonally at a 2:1 pixel ratio, and the front slopes down, the side folds up to the right and the top unfolds from a single line. The flat drawing becomes isometric pixel art.

The repository is both the finished piece and a reference implementation of the old pixel-art trick: a generator script, an interactive page and notes on the geometry, palette and steps.

<p align="center">
  <a href="examples/media/demo.mp4"><img src="examples/media/demo.gif" width="420" alt="A flat pixel soda vending machine folding into isometric pixel art at a 2:1 ratio"></a>
</p>

<p align="center">
  <a href="examples/media/demo.mp4"><strong>▶ Full demo (MP4)</strong></a> · 2 seconds · 600 × 746 · 30 fps · <a href="examples/media/preview.png">Key frames</a>
</p>

![Flat drawing, 2:1 shear and isometric result side by side](examples/media/comparison.png)

## Three steps

| Step | What to do | Keep in mind |
| --- | --- | --- |
| 01 Flat drawing | Draw the 22 × 28 front and a 10-pixel dark side strip on the right | The sign, shelves and pickup slot share one plane; skip perspective for now |
| 02 Shear 2:1 | Every 2 pixels to the right, the front drops 1 pixel and the side rises 1 pixel | Work at screen-pixel granularity so the edges stay a fine staircase and the lettering and shelves stay intact |
| 03 Isometric finish | Unfold the top from the top edge, shade each face, then add an outline, wood floor and cast shadow | Light comes from the upper left: the top is lightest, the front sits in the middle and the side is darkest |

## Interactive demo

Live demo: **https://4fuu.github.io/style-ref-iso-pixel/**

Open [`index.html`](index.html) directly, or drag the slider from 0 to 1 to watch the full shear. **Play fold** runs the whole sequence automatically. The page has no external dependencies and works from any static file server:

```bash
python3 -m http.server 8080
# http://localhost:8080/
```

![Iso Soda interactive page](examples/media/index.jpg)

## Files

```
index.html              Interactive demo: drag the slider or play the fold
src/generate.py         Generator for every still and video
STYLE.md                Style notes: 2:1 geometry, face shading, palette, pitfalls
examples/media/
  flat.png              Flat drawing
  shear.png             50% shear state
  isometric.png         Final isometric piece
  comparison.png        Three-step comparison
  preview.png           Animation key frames
  demo.gif / demo.mp4   Folding animation
```

## Regenerate media

Requires Python 3.10+, Pillow and ffmpeg for the MP4 encode:

```bash
python3 -m pip install pillow
python3 src/generate.py
```

The script rewrites the generated pixel stills and videos under `examples/media/` (`index.jpg` is a page screenshot and is not regenerated). Pixel data, palette and geometry parameters live at the top of `src/generate.py`.

## Style notes

See [STYLE.md](STYLE.md) for the full 2:1 formulas, palette table, face rules and common pitfalls.

## Source and license

The old pixel-art trick comes from [若是叶睦降临 on Douyin](https://v.douyin.com/7k7UQFSLses/). The vending machine sprite, generator, page and media in this repository are original; the source clip is referenced as inspiration only and is not redistributed.

Iso Soda is licensed under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE), SPDX identifier `LicenseRef-MITNC-1.0`. This is a modified MIT license with the NO CLAUDE exclusion in Section 2, not the standard MIT license.
