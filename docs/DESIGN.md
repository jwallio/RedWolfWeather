# Design

- Plain words first, details below. Explain any term a neighbor would not know.
- Four tabs: Now, Almanac, Stations, Space. Phone layout (390 px) matters as much as desktop: no sideways scrolling.
- Light and dark modes both work. Use the color variables at the top of `index.html`; do not hard-code new colors.
- `--c-*` colors are for charts and text on both themes and must stay readable. Red is the brand color.
- Every chart section shows its values, not just a line.
- Keep the animated sky, wolf howl and forecast icons, and honor `prefers-reduced-motion`.
- Buttons need labels for screen readers, and pop-ups close with their Close button.
