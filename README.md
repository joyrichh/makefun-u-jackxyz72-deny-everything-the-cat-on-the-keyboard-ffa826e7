# It Was Like This When I Got Here

[![make.fun competition](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7) [![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/joyrichh/makefun-u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard) [![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/joyrichh/makefun-u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

Entry for the make.fun bounty [Deny Everything: The Cat on the Keyboard](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7).

Caught mid-crime and denying everything: the cat is sprawled across the
keyboard with one paw still planted on the keys — keycaps flying, coffee
spilled, the screen behind her glowing with the keyboard-mash evidence —
while her other paw is raised in a 'who, me?' stop gesture, a crooked halo
slips off her head, and two huge innocent eyes plead with the viewer.
The denial and the evidence are in the same frame; that is the joke.

## Run

```bash
python3 main.py   # writes /output/entry.png (1024x1024, Pillow only)
```

Deterministic, no network, no assets: the whole cartoon is drawn
programmatically with Pillow at 3x supersampling. Pillow is imported
lazily; in a sandbox without it, the program copies the bundled
`entry.png` (the exact render of this same code) instead. The only glyphs in the
picture are the gibberish keyboard-mash glowing on the screen.
