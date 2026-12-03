---
name: Bored Ape Watch Club
description: A navigable 3D ape office clubhouse with public project reports.
colors:
  ink: "#f3eddb"
  canvas: "#171e19"
  muted: "#b5bca8"
  line: "#465043"
  accent: "#d8ba79"
  focus: "#f0cf8e"
  room-tag: "#202a22"
  room-tag-active: "#334130"
  room-tag-line: "#77846b"
  room-tag-note: "#c3c8b4"
  watching: "#bbd59c"
  attention: "#ffb761"
  stale: "#c4aa82"
  unavailable: "#e79178"
  setup: "#a0b5c2"
typography:
  display:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "clamp(2.2rem, 3.7vw, 3.5rem)"
    fontWeight: 800
    lineHeight: 1.15
    letterSpacing: "-.035em"
  display-mobile:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "2rem"
    fontWeight: 800
    lineHeight: 1.15
    letterSpacing: "-.035em"
  wordmark:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "1.05rem"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-.025em"
  project:
    fontFamily: "ClubDisplay, sans-serif"
    fontSize: "2.5rem"
    fontWeight: 800
    lineHeight: 1.2
  headline:
    fontFamily: "ClubText, sans-serif"
    fontSize: "1.3rem"
    fontWeight: 500
    lineHeight: 1.55
    letterSpacing: "-.02em"
  headline-mobile:
    fontFamily: "ClubText, sans-serif"
    fontSize: "1.15rem"
    fontWeight: 500
    lineHeight: 1.55
    letterSpacing: "-.02em"
  room-name:
    fontFamily: "ClubText, sans-serif"
    fontSize: "1.2rem"
    fontWeight: 500
    lineHeight: 1.55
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
  compact-body:
    fontFamily: "ClubText, sans-serif"
    fontSize: ".95rem"
    fontWeight: 400
    lineHeight: 1.55
  control:
    fontFamily: "ClubText, sans-serif"
    fontSize: ".9rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "ClubText, sans-serif"
    fontSize: ".875rem"
    fontWeight: 400
    lineHeight: 1.55
  caption:
    fontFamily: "ClubText, sans-serif"
    fontSize: ".8125rem"
    fontWeight: 400
    lineHeight: 1.55
  caption-mobile:
    fontFamily: "ClubText, sans-serif"
    fontSize: ".75rem"
    fontWeight: 400
    lineHeight: 1.55
  source-facts:
    fontFamily: "ui-monospace, monospace"
    fontSize: ".875rem"
    fontWeight: 400
    lineHeight: 1.6
rounded:
  tag: "2px"
  tool: "3px"
  circle: "50%"
spacing:
  compact: ".5rem"
  base: "1rem"
  section: "2rem"
  gutter: "48px"
  tablet-gutter: "32px"
  phone-gutter: "20px"
components:
  button-report:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.control}"
    rounded: "{rounded.tag}"
    padding: ".65rem 1.2rem"
  button-report-hover:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.canvas}"
  button-quiet:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
    typography: "{typography.label}"
    padding: ".35rem 0"
  scene-tool:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.muted}"
    rounded: "{rounded.tool}"
    size: "40px"
  room-tag:
    backgroundColor: "{colors.room-tag}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.tag}"
    padding: "8px 12px"
  room-tag-active:
    backgroundColor: "{colors.room-tag-active}"
  room-directory:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    padding: ".6rem 0 .8rem"
  navigation:
    textColor: "{colors.muted}"
    typography: "{typography.control}"
  watch-row:
    textColor: "{colors.ink}"
    typography: "{typography.compact-body}"
    padding: ".5rem 0"
    width: "100%"
  filter:
    backgroundColor: "transparent"
    textColor: "{colors.muted}"
    typography: "{typography.control}"
    padding: ".4rem 0"
  filter-selected:
    textColor: "{colors.ink}"
  finding:
    textColor: "{colors.ink}"
    padding: "1.3rem 0"
  source-disclosure:
    textColor: "{colors.muted}"
    typography: "{typography.body}"
    padding: ".75rem 0"
---

# Design System: Bored Ape Watch Club

## Overview

**Creative North Star: "The Cutaway Clubhouse"**

An original, real-time architectural miniature gives the watch a physical home. The cutaway opens onto a furnished office for Themis on the left and two visibly unfinished rooms on the right. Warm timber, an italic club wordmark, and a few purposeful props give the office its character.

The dark olive stage continues into the site chrome and report pages. Compact room labels and plain office buttons connect the scene to a report surface with readable findings, observation times, and source evidence.

**Key Characteristics**

- An open-sided office miniature with a furnished room and two rooms under construction.
- A continuous dark olive canvas, warm cream type, and restrained brass trim.
- An original animated ape and report states named in text.

## Colors

Warm cream and brass meet dark olive in the interface. The scene adds walnut, honey-toned floorboards, pale plaster, and green furniture.

### Primary

- **Warm Cream** (`ink`) carries headings, primary text, and selected navigation and findings filters.
- **Brass** (`accent`) marks entry actions, the Themis tag border, selected directory rows, and the report button.
- **Warm Focus** (`focus`) marks keyboard focus with a 2px outline and 5px offset. The canvas uses the same outline with a 5px inset.

### Secondary

- The Themis dot uses **Watching Green**, **Attention Amber**, **Stale Tan**, **Unavailable Terracotta**, and **Setup Blue**. The office monitor responds to the same report state with its own in-scene materials.

### Neutral

- **Dark Olive** (`canvas`) joins the HTML background and WebGL clear color.
- **Muted Sage** (`muted`) carries secondary text, timestamps, instructions, and inactive controls.
- **Olive Rule** (`line`) divides navigation, directory, findings, sources, and activity.
- **Tag Olive** (`room-tag`), **Raised Olive** (`room-tag-active`), **Tag Border** (`room-tag-line`), and **Tag Note** (`room-tag-note`) keep room names and secondary labels readable over the model.

**The Named State Rule.** Show the watch state in words and preserve its observation time when available. Themis’s room dot and monitor signal supplement the written state.

## Typography

Self-hosted ClubDisplay is an italic face at weight 800. Use it for the clubhouse heading, uppercase wordmark, and uppercase Themis report title. Self-hosted ClubText is the regular reading face for navigation, room names, reports, and metadata. Both have sans-serif fallbacks.

- **Display** uses 2.2–3.5rem at a 1.15 line height, with 2rem on mobile.
- **Project title and wordmark** use 2.5rem and 1.05rem respectively. Mobile uses 2.2rem and .85rem.
- **Headlines and titles** use ClubText at weight 500. Report section headings use 1.3rem, room names use 1.2rem, and finding titles use 1.1rem. Mobile room names use .95rem and report section headings use 1.15rem.
- **Body and labels** use a 1.55 line height. Body is 1rem. Watch rows, next actions, and activity messages use .95rem, and navigation and report buttons use .9rem. Compact labels and timestamps use .875rem and .8125rem. On mobile, scene hints and secondary office directory text use .75rem. The scene introduction uses a 1.6 line height.
- **Source facts** use a wrapping system monospace face (.875rem, 1.6 line height). Activity timestamps use tabular numerals.

## Layout

The main wrapper caps at 1400px with 48px gutters and a 98px masthead. The canvas spans the viewport behind the heading and controls. The scene is 78vw tall, with a 610px minimum and 790px cap, and rises to 820px at widths of 1600px and above.

At 1000px and below, gutters narrow to 32px, the scene uses 73vw with a 570px minimum, and the directory drops its secondary action text. At 650px and below, gutters narrow to 20px, the masthead is 85px, and the scene is 500px tall. Controls stack at the right. The mobile overview displays only the floating Themis label, while the three-column HTML directory keeps every room available. The room view clears the overview heading and caption from the composition so the office can fill the stage.

The report wrapper caps at 1100px. Its introduction and watch list use two columns that stack on mobile. Investigation summaries, finding paragraphs, and activity text cap at 70ch, 72ch, and 75ch. Mobile activity places each timestamp beneath its message.

## Elevation & Depth

The model’s geometry, perspective, warm directional light, cool fill, and cast shadows define the depth of the clubhouse. The HTML uses hairline rules and tonal changes. Floating room labels have a soft separation shadow (`0 6px 15px #0a100b30`).

**The Model Carries the Depth Rule.** Let the architecture carry the scene’s depth and keep the report surfaces flat.

## Shapes

Open walls expose the office floors and make the room boundaries readable from above. Straight framing and timber edges contrast with the rounded ape silhouette and soft furnishings. The ape, architecture, and props use original procedural geometry. The existing portrait appears as a small crop in the report introduction.

HTML uses straight 1px rules, lightly softened room tags and bordered report actions (2px), and square camera buttons with a 3px radius. Status dots and the loading ring are circular.

## Components

### Navigation and camera controls

Pair the line-drawn ape mark with the club wordmark. Navigation is muted at rest, warm cream for the current link, and underlined on hover. Mobile retains Clubhouse and Themis.

The camera toolbar uses named buttons with line icons for overview, zoom in, zoom out, and ambient motion. Desktop buttons are 40px square. Mobile uses 36px square buttons with a translucent olive background. Pause freezes ambient typing, blinking, head movements, and the fan while leaving navigation available.

### Room tags and office directory

Room tags follow their projected positions. Hover and selected tags use a raised olive fill and brass border. The selected room alone can retain a floating tag in room view when its anchor fits inside the viewport.

The directory uses three text buttons, upright rules between them, and a brass bottom rule for hover and selection. Buttons report selection with `aria-pressed`. Themis’s entry shows the written aggregate watch state. The other rooms show “Under construction” and explain that an agent has yet to be assigned.

### Clubhouse scene

Drag to orbit, scroll or pinch to zoom, and select room geometry, a floating tag, or an office directory button to visit. Home restores the overview. The focused canvas accepts arrow keys to orbit, plus or equals and minus to zoom, Home or Escape to restore the overview, and Enter to visit Themis. Native directory buttons provide a keyboard route to all rooms.

The normal room transition eases over 850ms. Reduced motion disables camera tweening, orbit damping, ambient animation, the loading spinner, room tag transitions, and smooth scrolling. If WebGL cannot start or loses context, the fallback offers a retry. The HTML directory and reports remain available.

### Report actions and evidence

Visiting Themis opens findings below the scene and keeps the current scroll position and focus. The brass-outlined “Open Themis reports” button and the plain watch rows move focus to the findings. A row opens its own category. “Close details” returns focus to the report button. Quiet actions underline on hover, and refresh temporarily shows “Reading reports” at half opacity.

Findings use unboxed rows with a top rule, a title, and muted state, source, and timing metadata. Selected filters use cream text and a 1px underline. Historical evidence has a written label. Source observations use a native disclosure with wrapping monospace facts. Activity uses true report times with a readable relative label and a full time where available.

## Do's and Don'ts

- **Do** keep the original miniature, room labels, and directory names aligned.
- **Do** preserve readable room controls, keyboard access, and report access in fallback.
- **Do** show observation times, source context, and written watch states.
- **Don't** present an unfinished room as an active project.
- **Don't** imply investigation activity through ambient character motion.
