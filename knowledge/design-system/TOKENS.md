# Design tokens (v0.1)
| Token | Light | Dark |
|---|---|---|
| `bg` | #FFFFFF | #161616 |
| `card` | #FFFFFF | #222222 |
| `surface-2` | #F6F4F1 | #1C1C1C |
| `border` | #ECECEC | #303030 |
| `brand` | KCST maroon (exact hex OPEN, Q-BRAND-01) | lighter tint of the same maroon for AA contrast on dark |
| `success/warning/danger` | semantic only, AA contrast checked | |

Rules: Tailwind logical properties (`ms-`, `me-`, `ps-`) everywhere for RTL; Arabic font with good numerals (candidate: IBM Plex Sans Arabic) and Latin pair (IBM Plex Sans or Inter); one card level only; icons only where they aid scanning; motion ≤ 200 ms, respects `prefers-reduced-motion`.
