---
# Design tokens. build/diagrams.py reads this block, so the drawings always match this file.
colors:
  paper: "#FFFFFF"
  surface: "#F4F6F8"
  surface-strong: "#E4E9EE"
  hairline: "#C3CBD4"
  ink: "#1B2430"
  muted: "#4F5B69"
  line: "#66727F"
  accent: "#00566B"
  accent-soft: "#E3F0F3"
severity:
  low: {fill: "#DCE8E1", text: "#1B2430"}
  medium: {fill: "#EBC85E", text: "#1B2430"}
  high: {fill: "#B5531F", text: "#FFFFFF"}
  critical: {fill: "#6E0F24", text: "#FFFFFF"}
maturity:   # level 0 to 5
  - {fill: "#FFFFFF", text: "#1B2430"}
  - {fill: "#E4E9EE", text: "#1B2430"}
  - {fill: "#A9B6C3", text: "#1B2430"}
  - {fill: "#5B6B7B", text: "#FFFFFF"}
  - {fill: "#37444F", text: "#FFFFFF"}
  - {fill: "#1B2430", text: "#FFFFFF"}
type:
  family: "'Segoe UI', 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif"
  title: 18
  body: 13
  label: 12
  line-height: 15
space: [4, 8, 12, 16, 24, 32, 48]
svg:
  width: 840
  margin: 24
  radius: 3
  flow: 1.25
  command: 3
---

# Design

One style for everything in this project that has something to look at: the system diagrams, the threat matrix, the maturity chart, the risk heat map, and the HTML and PDF report. Colours, type sizes and the main line widths are set in the block above. Small drawing details, such as arrowhead sizes, are in `build/diagrams.py`.

## Character

A technical document that prints well. White paper, dark ink, thin rules, one accent colour. No shadows, gradients, background pictures or decorative icons.

## Colour

- **Ink and neutrals** do almost all the work. Text is `ink` or `muted`. Both pass WCAG AA on `paper`, `surface`, `surface-strong` and `accent-soft`.
- **Accent** has one meaning in the diagrams: the command path. In the report it may also mark links. It is never decoration.
- **Severity** colours mark the level of a threat or a risk. They get darker from low to critical, so the order survives greyscale. A severity is always written as a word next to its colour.
- **Maturity** levels use greys, from white for level 0 to ink for level 5. They are not severity colours, because a level is not a severity, and not the accent, which means the command path.

Colour never carries a meaning alone.

## Type

System fonts only, so nothing is downloaded and the files stay small. Sizes are 18 for titles, 13 for names and body, and 12 for labels. Nothing is smaller than 12. Weight 600 is for names and titles. No all-capitals text.

## Spacing and shape

Pages and the report use the spacing steps in `space`. Diagram positions are set by hand. Boxes have a thin 1 px border and a 3 px corner. Depth comes from a change of surface, never from a shadow.

## Diagrams

- Drawn as SVG by `build/build.py` from the YAML data. Positions are set by hand in `build/diagrams.py`. IDs, directions, the command path and the names of single elements come from the data. A box or arrow that stands for several elements or flows has a name I wrote.
- 840 px wide, which is about the width of a README on GitHub, so text shows at its real size.
- Every drawing has its own white background and border. It looks the same in GitHub's light and dark modes and on paper.
- **Command path:** a 3 px line with a large solid arrowhead, and a 3 px box border. A box gets that border only if everything in it is on the command path. Other flows have a 1.25 px line with a small open arrowhead. The difference is thickness and shape first, colour second.
- **Trust boundary:** a dashed outline with its `TB-NN` label at the top, moved aside where a line would touch it.
- **Outside party:** square corners and a grey fill.
- Labels sit beside lines, never on them. No label may touch another label, a box or a line. `build/test_build.py` checks this.
- Each drawing has a title and a text description for screen readers. The tables in `docs/system-model.md` give the same content as text.

## Threat matrix

Drawn by `build/threats.py`, with the same width, background and border as the diagrams. Every cell says its level as a word, including the empty ones. Only cells that hold a threat are filled with the level's colour.

## Maturity chart

Drawn by `build/controls.py`, with the same width, background and border as the diagrams. One row for each category and one square for each subcategory. The level is a number in every square, and the key gives its name.

## Risk heat map

Drawn by `build/risks.py`, with the same width, background and border as the diagrams. Two grids of the same size: today on the left, after the planned treatment on the right. They share one likelihood scale, so a risk can be followed from left to right by its ID. As in the threat matrix, every cell says its level as a word and only cells that hold a risk are filled.

## Report

One HTML file from `build/templates/report.html.j2`, with the colours and the font from the block above. The PDF is the same file printed by the browser.

- **Order:** the summary comes first and fits on one printed page. Long tables are in the appendices.
- **Headings:** 34, 26 and 18 px on screen. A 2 px rule in `ink` starts a section, and a 1 px rule starts a risk in appendix D. Body text is 16 px and at most 72 characters wide. Tables are 14 px and use the full width.
- **Tables:** hairlines between rows, no zebra stripes and no boxes. Numbers are right-aligned.
- **Severity label:** the level as a word on its colour, with the score beside it in plain text. All labels have the same minimum width, so a column can be scanned.
- **Links** use the accent colour and an underline on screen. In print they look like text.
- **Screen:** the contents stay on the left. Below 960 px they move under the summary, and wide tables and drawings scroll inside their own frame.
- The file loads nothing from other places. The drawings are inside it.

## Print

Drawings and pages must be readable in greyscale and fit an A4 page without rotating it. Body text is 10 pt, tables are 8.5 pt and the labels in drawings are about 7.5 pt. Rows never split across pages, and a table repeats its head on each page. Every page says that the company is fictional.

## Where the ideas came from

Three entries on [getdesign.md](https://getdesign.md) were the references for this: IBM for hairlines and flat surfaces, WIRED for a print-like page with black text and very little colour, and SpaceX to see how a space company uses plain contrast. Only general ideas were taken. The colours, type choices and diagram rules here belong to this project, and no logo, font or brand colour was copied.
