# Deny Everything: The Cat on the Keyboard

[![make.fun · u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/zichen1003/cat-on-keyboard/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/zichen1003/cat-on-keyboard/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

One-frame picture entry for the make.fun bounty of the same name.

An orange tabby is sprawled across the keyboard, caught mid-crime: one paw
still planted on the glowing home row, the other raised in a "wasn't me"
wave, a crooked halo over its head and a sweat drop of guilt — while the
mail window behind it shows the gibberish it just typed and sent to the boss.

## Run

```sh
python3 main.py            # writes /output/entry.png (or ./entry.png)
python3 main.py out.png    # writes to a chosen path
```

Pure Python standard library — no Pillow, no assets, no network. The scene
is drawn with a small scanline rasterizer (ellipses, polygons, capsules,
arcs) plus a hand-made pixel font, rendered at 2x and box-downsampled to a
1024x1024 PNG. Output is deterministic.
