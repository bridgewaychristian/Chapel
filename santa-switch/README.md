# Santa Switch — Christmas LED wall piece (3840 x 1080, 62 s)

One continuous take, mapped to the LED wall's lit areas (top band in three screens + the two legs):

| Time | Beat |
|---|---|
| 0–9 s | The elves' Thanksgiving break at one long banquet table. Sign: "ELF'S BREAK – EATING THANKSGIVING FOOD" |
| 9–19 s | Santa walks in, reads the sign, chuckles, grips the tablecloth (drum roll) |
| 19–25 s | The yank: the cloth sweeps in from both ends, and everything it passes turns to Christmas (cloth, food, wall, sign, leg corners). Santa tosses the bundle, which bursts into garlands, lights and ornaments. The elves celebrate |
| 25–27 s | Camera cranes up through a snowy forest to the logo |
| 29–37 s | Santa smacks the logo; it flips to the Christmas version (candy-stripe frame, snow cap, holly) |
| 37–49 s | Elves decorate it: run a light string around it, hook ornaments, garland the side screens, wrap the legs in lights, stack presents, throw on the star |
| 49–52 s | Wrapping paper rolls in from both ends, then ribbons, bows and a "MERRY CHRISTMAS" tag |
| 52–62 s | Held finale: Santa waves, elves dance, lights twinkle, snow |

## Logo

**The official Bridgeway logo is not in the repo yet.** The render currently shows a typeset
"BRIDGEWAY" wordmark as a stand-in. To use the real artwork:

1. Save it as `santa-switch/brand/logo.png` (transparent PNG, ideally 2000+ px wide) or `brand/logo.svg`.
2. Re-run `./build.sh`.

The logo is drawn unaltered, scaled to fit inside the plaque (about 1010 x 166 px, wide logos fit best).
The Christmas version only changes the frame around it, never the artwork.
`node render.js --stills 30,36` prints `logo: official` once the file is picked up.

## Build

```bash
./build.sh 4     # cues -> soundtrack -> 4 parallel render workers -> santa-switch-led-wall-3840x1080.mp4
```

- `santa-switch.html`: the animation (open it in a browser and click to preview live with sound)
- `soundtrack.py`: synthesized score (dinner tune, Santa's tiptoe, *Jingle Bells* in the public domain) and sound effects timed from `cues.json`
- `render.js`: Playwright frame capture to ffmpeg (`--stills t1,t2,…` for spot checks)
