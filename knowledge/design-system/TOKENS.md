# Design tokens (v0.2)

Source of truth in code: `apps/web/src/app/globals.css` (CSS variables, mapped to Tailwind v4 colours in `@theme inline`).
Brand hex is provisional (Q-BRAND-01 OPEN): the official KCST logo and exact maroon replace the placeholders when supplied.

## Colour tokens
| Token | Light | Dark | Notes |
|---|---|---|---|
| `bg` | #FFFFFF | #161616 | Fixed (e2e checks it) |
| `card` | #FFFFFF | #222222 | The single card level |
| `surface-2` | #F6F4F1 | #1C1C1C | Table headers, hover rows, inactive chips |
| `border` | #ECECEC | #303030 | Decorative dividers and card borders |
| `border-strong` (new) | #8F8F8F | #808080 | Form control borders (>= 3:1 non-text contrast) |
| `text` | #1A1A1A | #F2F2F2 | |
| `muted` | #5F5F5F | #B0B0B0 | Secondary text, AA on bg/card/surface-2 |
| `subtle` (new) | #6B6B6B | #A0A0A0 | Placeholders, hints; AA on bg |
| `brand` | #7A1F2B (provisional maroon) | #E08A96 (lighter tint, AA) | Primary actions, active nav, key numbers |
| `brand-strong` (new) | #5E1620 | #F0A3AD | Primary button hover |
| `brand-soft` (new) | #F7EBED | #3A2226 | Active nav pill, emphasised stat tile, "brand" badge. `brand` text on it is AA |
| `brand-contrast` | #FFFFFF | #161616 | Text on `brand` |
| `success` / `success-soft` (new) | #1D6B3A / #E6F4EA | #6FD08F / #1F3326 | Done, holiday. Semantic only |
| `warning` / `warning-soft` (new soft) | #8A5A00 / #FDF3DC | #F5C26B / #3A2F17 | Provisional notices, deadlines |
| `danger` / `danger-soft` (new soft) | #B42318 / #FDECEA | #FF8A80 / #3D2220 | Errors |
| `elev` -> `shadow-card` (new) | 0 1px 2px rgb(0 0 0/.05), 0 1px 3px rgb(0 0 0/.04) | 0 1px 2px rgb(0 0 0/.4) | The only shadow; subtle |

No new brand colours beyond semantic states. Colour is never the only signal: badges and notices always carry text.

## Type, spacing, shape
- Font: IBM Plex Sans Arabic then IBM Plex Sans then system-ui (`font-sans`). Numerals use `tabular-nums` (`.num`) in tables and stats.
- Scale: page title `text-2xl font-semibold`; card/section heading `text-base font-semibold`; body `text-sm`/base; stat value `text-3xl`/`text-4xl font-bold`; hints `text-xs`.
- Spacing: page `px-4 py-8`, max width `max-w-5xl`; card padding `p-5`; grid gaps `gap-4`; page header margin `mb-6`.
- Radius: cards `rounded-xl`; controls/notices `rounded-lg`; pills/badges `rounded-full`.
- Motion: <= 150 ms colour/background/border transitions only; all transitions and animations are disabled under `prefers-reduced-motion`.

## Layout and direction rules
- Logical properties only (`ms-`, `me-`, `ps-`, `pe-`, `start-`, `end-`, `text-start`, `border-s`); never `ml/mr/pl/pr/left/right`. Header, tables and forms must read correctly in both Arabic RTL and English LTR.
- Latin identifiers (course codes, rooms, times, grades, GPA) are wrapped `dir="ltr"`.
- One card level only: never a card inside a card; inside a card use dividers or `surface-2` rows.
- Students never see internal scores, weights, penalties or learning stages.

## Component rules
- **Header** (`Shell`): sticky, `card` surface, bottom border + `shadow-card`. Row: wordmark (start), nav, controls group (end: language pill, theme icon button, sign-out). Text wordmark "KCST Compass" until the official logo is supplied (Q-BRAND-01); do not invent a logo.
- **Nav**: pills, min height 36 px. Active = `bg-brand-soft text-brand font-semibold` plus `aria-current="page"`. Inactive = `text-muted`, hover `surface-2`. Below `md` the nav is its own row and scrolls horizontally (no wrapping, hidden scrollbar).
- **Theme toggle**: `<button aria-label>` with inline SVG sun/moon; the icon shown is the theme you switch to (CSS-driven, no hydration mismatch). 36 px target.
- **PageHeader**: the one `h1` per page, optional subtitle (`text-sm muted`) and trailing aside.
- **Card**: `rounded-xl border bg-card p-5 shadow-card`, `h2` title. **Stat tile**: same level; small muted label over a large value; `emphasis` uses `brand-soft` (used for GPA).
- **Table** (`.table-wrap > .data-table`): header row on `surface-2` with rounded ends, row dividers, hover `surface-2`, numeric cells `.num`. Wide tables scroll inside `.table-wrap`.
- **Form field** (`.input`, `Field`): label `text-sm font-medium` above, 40 px min height, `border-strong`, brand border on hover/focus, 2 px brand focus ring. Optional marker in muted text.
- **Button** (`.btn .btn-primary`): brand fill, `brand-contrast` text, hover `brand-strong`, disabled 60% opacity. Text-only/ghost buttons for sign-out and secondary actions.
- **Badge** (`Badge`, tones neutral/brand/success/warning/danger): `rounded-full text-xs font-medium`, soft background + matching text. Used for plan status and calendar categories.
- **Notice**: `rounded-lg bg-warning-soft text-warning px-4 py-3` for provisional/unavailable messages.
- Focus: global 2 px brand outline with 2 px offset on `:focus-visible`.
