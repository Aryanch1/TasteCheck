# TasteCheck

Design vocabulary and deterministic checks for interfaces built with coding agents, by Aryanmouli Cherupalli.

Ask an agent for a page with no guidance and the same tells appear: one default font, a purple to blue gradient, cards inside cards, gray text on colored fills, and copy that could belong to any product. TasteCheck gives you precise words for what you want, a scored review of what exists, and a detector that flags the tells with exact locations. No model, no API key, no third party dependencies. Python 3.9 or newer.

## Quick start

    python3 -m tastecheck demo
    python3 -m tastecheck detect examples/sloppy.html
    python3 -m tastecheck detect examples/clean.html
    python3 -m tastecheck move amplify the pricing section

## Design moves

Eighteen named moves, each a short playbook with steps, things to avoid, and a check you can run with your own eyes.

Steer: amplify, soften, simplify, colorlift, typelift, spacefix, motion, charm.

Review: critique, audit.

Finish: polish, harden, clarify, adapt, speedup, welcome.

Plan: shape, extract.

    python3 -m tastecheck moves
    python3 -m tastecheck move soften the settings page

Narrow targets work best. One section reviewed closely beats a whole page at a glance.

## The detector

Thirty two deterministic rules scan HTML, CSS, JSX, TSX, Vue, and Svelte source. Findings carry a severity from P0 blocking to P3 polish, the file and line, the evidence, and one concrete fix. The score starts at 100 and deducts by severity.

    python3 -m tastecheck detect src/
    python3 -m tastecheck detect src/ --json
    python3 -m tastecheck detect src/ --markdown --out report.md
    python3 -m tastecheck detect src/ --html --out report.html
    python3 -m tastecheck critique src/
    python3 -m tastecheck audit src/
    python3 -m tastecheck rules

Exit codes are a contract for CI: 0 means clean, 2 means findings, 1 means a target could not be read. A clean scan never looks like a failed one.

## Waivers

Waive one rule for one finding with a comment on the same line or the line above, and state the reason:

    <!-- tastecheck-disable default-font-only: Brand font approved by design team -->

Run with the unused waiver report so stale waivers fail CI instead of silently swallowing the next finding:

    python3 -m tastecheck detect src/ --report-unused-ignores

## Project setup

Capture who the product is for before building, and capture the visual system that already exists:

    python3 -m tastecheck init
    python3 -m tastecheck document src/
    python3 -m tastecheck extract src/

The init command writes BRIEF.md and never overwrites an existing brief. The document command writes STYLE.md from the colors, fonts, spacing, and radii actually used. The extract command prints the same tokens as JSON.

## Agent skill

A ready to use skill file lives at skills/tastecheck/SKILL.md. Drop it into your coding agent setup so the agent reads the brief, picks one move and one target, and runs the detector on every interface file it changes.

## Examples

The examples folder holds a deliberately sloppy page and a clean page. The demo command scans both so you can see the score gap and the finding format in seconds.

## Tests

    python3 -m unittest discover -s tests -v

## License

MIT. Copyright (c) Aryanmouli Cherupalli.
