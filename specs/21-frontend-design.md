# 21 · Frontend design

[Index](README.md) · P2 onward · visual and accessibility contract · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Design direction

Use a quiet charcoal analysis workspace with the trajectory or training curve as the main visual. A common vertical time cursor aligns the replay, feature rows and error trace. A fixed time boundary marks what was known at prediction. Observed history is solid, a baseline is dashed with a square tip, the selected model is cyan with a triangle and revealed truth has a hollow ring. Labels and a table preserve meaning without color.

| Token | Proposed value | Use |
| --- | --- | --- |
| Canvas / surface | `#101417` / `#191F24` | Background and one raised work area |
| Text / secondary | `#F0F4F6` / `#AEBCC5` | Headings, body and units |
| Accent / control edge | `#62D8F4` / `#718692` | Selection, focus and interactive outlines |
| Healthy / warning / critical | `#74D6A3` / `#F4BF68` / `#FF858B` | Verified states with text and icons |

Use local Segoe UI Variable or system sans for reading and Cascadia Mono or monospace with tabular digits for numerical comparisons. Sentence case, 24/32 page title, 18/24 section title, 14/21 body and 13/18 supporting text in CSS pixels. Align prose left, numeric columns right and units in headings. Space on a 4 px scale with 8, 12, 16 and 24 px intervals. Avoid ornamental gradients, glow, fake traces and identical card mosaics.

## Shell and behavior

Keep a persistent sidebar, compact status bar and contextual workspace. Allow a resizable inspector and a single synchronized timeline. At 1920×1080 use a 232 px sidebar, 48 px status and 360 px detail rail. At 1366×768 use 192 px, 44 px and a collapsible detail drawer. Preserve the plot and primary controls. At narrow widths or zoom use a labelled navigation toggle, stack details below and confine horizontal scroll to explicitly labelled tables.

Maintain clear headings, skip link, logical focus, visible focus ring, Escape dismissal and focus restoration. Every drag has a keyboard equivalent. No hover-only numbers. Use reduced motion preferences and no flashing. Keep transitions tied to user actions, normally 120–180 ms. Announce state changes politely and batch telemetry. Target [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/) with 4.5:1 body text and 3:1 meaningful graphical contrast, minimum 24 px targets and a 36 px preferred control height.

## First operating view

The [hardware timeline](../frontend/src/operations/Plot.tsx) uses measured local time, CPU as a solid line and circular marker, and GPU as a dashed line and square marker. Leave missing or delayed readings disconnected. Keep timestamp, source, units and a table available. The same sample drives the legend, keyboard slider, table selection and detail panel. A pinned timestamp stays fixed as new samples arrive until it leaves the window.

At wide sizes the detail rail adjusts from 300 to 480 CSS px in 20 px steps. At smaller sizes use a dismissible drawer with focus restoration. The [browser check](../tests/ui/verify_console.py) tests narrow reflow and labelled table scrolling. A reduced viewport is a proxy for increased zoom. Check physical zoom separately. Use the [interaction protocol](../docs/benchmarks/console-protocol.md) for the proposed p95 below 100 ms.

## Validate

The [style sheet](../frontend/src/base.css) owns shared tokens and responsive navigation. The [shell](../frontend/src/Shell.tsx) owns route focus, guide, status and sign-out. [Session handling](../frontend/src/connection.ts) owns the snapshot, replay cursor and write headers. [Operations](../frontend/src/operations) owns workspace-specific views and controls. [Palette tests](../frontend/src/palette.test.js) read the delivered source colors. The [operator walkthrough](../docs/tutorials/command-center.md) lists the locked checks.

First test the empty view and a single valid record. Test dense histories, long names, no connection, missing sensors, validation errors, keyboard-only operation and 200% zoom. Measure input latency with a worker running. Show timestamps, source, denominator and unit for every chart, with a text alternative and accessible data. See [layout studies and control flows](../docs/architecture/command-center.md).
