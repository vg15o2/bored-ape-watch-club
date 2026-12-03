---
name: Bored Ape Watch Club
description: A sparse illustrated clubhouse for project watchers.
colors:
  ink: "#f7f5ee"
  canvas: "#050505"
  muted: "#aaa9a4"
  line: "#353532"
  focus: "#ded8c7"
typography:
  display:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "clamp(4rem, 7.1vw, 6rem)"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-.035em"
  wordmark:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "clamp(1.05rem, 1.7vw, 1.6rem)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-.025em"
  action:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "1.1rem"
    fontWeight: 800
    lineHeight: 1.55
  lead:
    fontFamily: "ClubText, sans-serif"
    fontSize: "clamp(1.1rem, 1.8vw, 1.45rem)"
    fontWeight: 400
    lineHeight: 1.55
  headline:
    fontFamily: "ClubText, sans-serif"
    fontSize: "1.15rem"
    fontWeight: 600
    lineHeight: 1.55
    letterSpacing: "-.02em"
  title:
    fontFamily: "ClubText, sans-serif"
    fontSize: "1.1rem"
    fontWeight: 500
    lineHeight: 1.55
  body:
    fontFamily: "ClubText, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "ClubText, sans-serif"
    fontSize: ".875rem"
    fontWeight: 400
    lineHeight: 1.55
  source-facts:
    fontFamily: "ui-monospace, monospace"
    fontSize: ".875rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  square: "0px"
spacing:
  compact: ".5rem"
  base: "1rem"
  row: "1.5rem"
  section: "2rem"
  masthead: "2.5rem"
  navigation: "3rem"
  hero-columns: "4rem"
components:
  button-primary:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.action}"
    rounded: "{rounded.square}"
    padding: ".65rem 1.4rem"
  button-primary-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.canvas}"
  button-quiet:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
    typography: "{typography.label}"
    padding: ".35rem 0"
  navigation:
    textColor: "{colors.ink}"
    typography: "{typography.body}"
  watch-row:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    padding: ".25rem 0"
    width: "100%"
  filter:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
    typography: "{typography.body}"
    padding: ".4rem 0"
  filter-selected:
    textColor: "{colors.ink}"
  finding:
    textColor: "{colors.ink}"
    padding: "1.5rem 0"
  activity-time:
    textColor: "{colors.muted}"
    typography: "{typography.label}"
  source-disclosure:
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    padding: ".5rem 0"
---

# Design System: Bored Ape Watch Club

## Overview

**Creative North Star: "A Sparse Collectible Ape Club"**

Generous black space, a heavy italic project name, and one original ape portrait give the watch its clubhouse character. The approved comp establishes the composition and the transparent, cropped portrait. [Clean cutout comp](.impeccable/mocks/06-clean-cutout.png)

Plain watch rows show current states at a glance. Observation times sit beside the work they describe, and the detail view gives findings, next actions, and source observations room to read.

**Key Characteristics**

- One original head-and-shoulders ape directly on the black canvas.
- Broad negative space, a compact wordmark, and a single display-scale project name.
- Named watch states, restrained controls, and source evidence in plain text.

## Colors

The interface uses a warm monochrome palette. The ape carries the illustration color.

### Primary

- **Warm White** (`ink`) carries primary text and the main button border. On button hover it fills the button.

### Neutral

- **Near Black** (`canvas`) runs continuously behind the interface and the transparent portrait.
- **Muted Gray** (`muted`) carries watch states, timestamps, secondary actions, historical findings, and empty or unavailable notices.
- **Charcoal Rule** (`line`) separates activity, expanded details, findings, and source observations.
- **Warm Focus** (`focus`) marks keyboard focus with a solid outline (2px) and offset (6px).

**The Named State Rule.** Express monitoring states in words and pair them with observation times when available.

## Typography

ClubDisplay is the locally loaded italic display face (800). It appears on the uppercase project name, uppercase wordmark, and title-case primary action. ClubText is the locally loaded regular reading face (400–600), with sans-serif fallbacks for both families.

- **Display** uses a tight uppercase project heading (4–6rem, 1.05 line height). The wordmark uses its own smaller fluid scale (1.05–1.6rem) and shifts to 1rem with a 1.2 line height on mobile.
- **Lead** introduces the project in regular ClubText (1.1–1.45rem). It holds at 1.1rem on mobile.
- **Headlines and titles** use 600 at 1.15rem for section headings and 500 at 1.1rem for finding titles. Source titles use 500 at 1rem.
- **Body and labels** use regular ClubText for prose, navigation, watch rows, and metadata. The watch label is 1.1rem at full width and 1rem at 900px and below. Watch states use .95rem, notices .9rem, and timestamps and evidence labels .875rem.
- **Source facts** use a system monospace face (.875rem, 1.6 line height). Activity timestamps use tabular numerals.

## Layout

A centered wrapper caps the content at 1280px and starts with 48px side gutters. The desktop hero uses two equal columns and a 4rem gap, with the project copy first and the cutout centered in the second column. The hero is at least 690px tall, rising to 720px at 1500px and wider. The watch list is at most 34rem wide, and the portrait image is at most 40rem wide.

At 900px and below, the gutters narrow to 32px, the hero gap drops to 1rem, and the hero minimum height drops to 620px. At 650px and below, the gutters narrow to 20px and the hero becomes one column with content-driven height. The portrait follows the observation note and is centered at up to 27rem. The wordmark can wrap and the two navigation links stay inline. Activity timestamps move below their messages, and the footer uses a column.

Give evidence a readable measure. The investigation summary, finding paragraphs, and activity text cap at 70ch, 72ch, and 75ch respectively. Separate detail and activity sections with a rule and generous vertical padding (2.1rem above and 2.6rem below).

## Elevation & Depth

Use a single flat canvas. The portrait silhouette, open space, thin rules, and changes in type scale carry the visual hierarchy. The portrait itself has simple shading.

## Shapes

Use square controls, straight single-pixel rules, and unboxed evidence rows. The original Themis character is a transparent head-and-shoulders cutout with silver-gray fur, a sand muzzle, half-lidded eyes, and a black shirt. Preserve the contour and let the surrounding page supply the background.

## Components

### Primary and secondary actions

Open Themis is a square, transparent button with a 1px Warm White outline and .65rem by 1.4rem padding. Hover fills the outline with Warm White and switches the label to Near Black. Close details and Refresh reports use Muted Gray text and underline on hover. While refresh is running, its label changes to “Reading reports” and the control is disabled at half opacity.

### Navigation and focus

Place the club wordmark and two plain navigation links at opposite ends of the masthead. Navigation and footer links gain an underline on hover. Links, buttons, and the native source disclosure use the Warm Focus outline for keyboard focus. Opening details moves focus to the section and scrolls to it. Closing details returns focus to Open Themis. Page and detail scrolling use smooth motion and honor reduced motion.

### Watch rows and findings filters

Align each watch label left and its muted state right. Underline the label on row hover. A row opens details for its category, while Open Themis opens all findings. The initial `Loading` state gives way to `Watching`, `Needs review`, `Unavailable`, `Not connected`, or `Stale` from the reports. The observation note supplies timing and connection context. The portrait stays static.

Filters wrap as plain text buttons. The selected filter uses Warm White and a 1px underline, with selection conveyed by `aria-pressed`.

### Findings, source observations, and activity

An expanded finding uses an open row with a Charcoal Rule above it, a reading-face title, and muted category, state, source, and timing metadata. Historical evidence is labeled and muted. Next actions are shown when supplied. Source observations sit in a native disclosure with wrapping monospace facts. Activity uses a plain list with muted timestamps and an explicit message when the log is empty.

## Do's and Don'ts

- **Do** place original transparent ape cutouts directly on the canvas.
- **Do** preserve the hierarchy between the display-scale project name and the quieter reading face.
- **Do** show source and timing context for observations and keep unavailable or stale states visible.
- **Don't** add portrait backplates, room illustrations, or decorative badges to the watch surface.
- **Don't** substitute portrait colors or poses for written operational states.
