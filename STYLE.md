# Iso Soda Isometric Pixel Notes

These notes describe a reference method for isometric pixel art: draw the object flat first, then fold the front, side and top into place with a 2:1 diagonal shift. Every rule is a simple column offset at screen-pixel resolution; no real 3D projection is needed.

## What to study

- Flat first, volume later. Draw the sign, shelves and buttons clearly from the front and reserve just one side strip for depth instead of sketching in perspective from the start.
- Diagonals are 2:1, not 45°. Travel 2 pixels sideways for every 1 pixel vertically. The front slopes down to the right; the side slopes up to the right.
- Shear at screen-pixel granularity. Moving each screen column by 1 pixel produces the fine 2:1 staircase seen in classic pixel art.
- Shade all three faces from one light source. The top is lightest, the front sits between, the side is darkest. A dark outer outline tightens the silhouette.
- Ground and shadow anchor the object. The floor grid follows the same 2:1 diagonals, and a cast shadow falls to the lower right.

## 2:1 geometry

All parameters live at the top of `src/generate.py`:

| Name | Value | Meaning |
| --- | --- | --- |
| `W × H` | 22 × 28 | Pixel size of the flat front drawing |
| `D` | 10 | Depth of the side and top faces |
| `S` | 14 | Screen pixels per art pixel |
| `t` | 0 → 1 | Shear progress: 0 is flat, 1 is the finished volume |

For a front column `x`, a side column `z` and a top cell `(x, z)`, the offsets from the flat drawing are:

```text
Front: x' = x                 y' = y + t · x / 2
Side:  x' = W - 1 + z         y' = y + t · ((W - 1) / 2 - z / 2)
Top:   x' = x + z             y' = t · (x - z) / 2
```

Read separately, the shear does three things:

1. **The front drops to the right.** Its rightmost column sits `t · W / 2` screen pixels lower than its leftmost column.
2. **The side folds upward.** Anchored to the right edge of the front, it rises as it goes right, forming the opposite 2:1 diagonal.
3. **The top unfolds.** At `t = 1`, the front edge of the top meets the top edge of the front, and its back corner meets the top edge of the side. The three faces share exact boundaries.

Do the shear at screen-pixel resolution, shifting each column by 1 pixel. Downscaling the art to 22 × 28 first and moving whole "art pixel" columns gives coarse steps and tears the text and details apart.

## Faces and shading

Light comes from the upper left:

| Face | Base | Highlight / shade | Notes |
| --- | --- | --- | --- |
| Top | `#e87588` | Inset `#c43c56`, highlight `#fff7ea` | Lightest face, a light pink field with one highlight bar |
| Front | `#c43c56` | Left edge `#e87588`, bottom edge `#581a2c` | Main face: sign, shelves and control column |
| Side | `#8e2740` | Recessed panel `#581a2c`, top edge `#e87588` | Darkest face, just louver slots and a panel line |
| Outline | `#17111a` | — | Dilate 4 screen pixels around the whole silhouette |

A dark red seam marks the boundary between front and side. The top and front separate by colour alone and need no extra black line.

## Palette

| Use | Colours |
| --- | --- |
| Machine reds | `#c43c56` `#e87588` `#8e2740` `#581a2c` |
| Cream sign | `#f4e8d6` `#cdb5a1` |
| Dark glass / outline / pickup slot | `#241a2b` `#3e2e4a` `#1c1420` `#17111a` |
| Cans and buttons | `#f5c04c` `#f08a35` `#4d9bf0` `#8fd6ff` `#9a6fe0` `#f58aa8` `#58bd68` `#9ae59a` |
| Metal parts / screen | `#b9b2bf` `#716a7c` `#7fe0de` |
| Floor and shadow | `#c18e5c` `#b07c4d` `#98653a` |

## Common pitfalls

- **It shears, but looks chewed up.** Our first pass shifted whole columns of the 22 × 28 art grid, and the SODA lettering and shelf rows turned into giant steps. Shifting columns after scaling the faces up to screen resolution gives the smooth 2:1 edges from the reference clip.
- **Holes or jagged edges on the top face.** Scatter-mapping integer coordinates leaves missing pixels after a diagonal shear. Sample the source from each destination pixel in reverse, or apply an affine transform, and the top stays solid.
- **Seams open during the in-between frames.** Drive all three faces from the same `t` and the same boundary formulas so they meet exactly at `t = 1`. The top face only appears once `t ≥ 0.12`, when it has enough area to be visible.
- **The outline distorts when sheared.** Add the outer outline after compositing all faces by dilating the finished silhouette; never paint it onto a single face beforehand.
- **Floor lines point the wrong way.** Draw the diamond grid with level sets of `2y ± x`; the slopes are automatically ±1/2 and match the 2:1 edges.

## Checklist

1. Define a flat front rectangle and add a depth strip on its right.
2. Shift the front down by `x / 2`, fold the side up by `z / 2`, and unfold the top with `x - z`.
3. Shade the top lightest, the front in the middle and the side darkest; leave a 1-pixel seam between faces.
4. Composite the faces, then add one outer outline around the silhouette.
5. Lay a 2:1 diamond floor and cast a diagonal shadow to the lower right.
6. Scrub `t` from 0 to 1 and check the in-between states for seams or broken lettering.
