# Thought

A dark navy theme for [Omarchy](https://omarchy.org), in the colours of its wallpaper.

![Thought](preview.png)

## Install

```bash
omarchy theme install https://github.com/AyushKr2003/omarchy-thought-theme
```

## Made for long sessions

Thought is a pastel navy palette with rules, so it stays easy to read all day:

| Rule | Why |
|:---|:---|
| Text stays between Lc 75 and 90 on windows and panels | Bright enough to read, without the glare of near-white on near-black |
| The background is a quiet navy | It fills most of the screen, so it carries less colour than the text does |
| Comments are dimmer than code, and never below 4.5:1 | They step back but stay readable |
| Every colour reaches Lc 53 and 4.5:1 on the background | No dark blue or red that disappears in a terminal |
| The seven main colours stay apart with red-green colour blindness | Errors, warnings and diffs don't merge |

Lc is [APCA](https://github.com/Myndex/SAPC-APCA) contrast. `tools/theme.py` checks all of this, and `tools/theme.py build` writes `shell.toml` from Omarchy's own template.

| | Window | Text | Comment | Accent | Red | Orange | Yellow | Green | Cyan | Blue | Magenta |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| Hex | `#182336` | `#d6dce9` | `#8c9cb8` | `#b2c8ec` | `#f58e9f` | `#de9d66` | `#e9ca8d` | `#a2e6c2` | `#76d3ec` | `#83b1f9` | `#c1a0cc` |

`omacale.toml` holds the colours for the [Omacale](https://github.com/AyushKr2003/omacale) shell, shown above. Without Omacale it does nothing.

The wallpaper is not my work; its rights stay with its artist.
