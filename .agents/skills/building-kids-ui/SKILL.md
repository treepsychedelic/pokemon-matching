---
name: building-kids-ui
description: Imperative, threshold-based UI/UX specification and verification checklist for ages 5–6 kid-friendly web apps (single-viewport layout, >=64px hit targets, two-tap + drag parity, gentle error recovery, Parental Gate, and CSS/audio defenses). Activate whenever building, restyling, or auditing children's learning web apps or games.
---
# UI Spec: Ages 5–6 Kid-Friendly Web App

## Layout & Navigation
- **Single viewport only**: `document.documentElement.scrollHeight <= window.innerHeight` on target tablet/desktop viewports (`1024x768`, `1280x800`) for primary play/home/preview screens. No vertical scrolling during active play.
- **Max 3–5 top-level interactive entry points per screen**: Use large illustrated cards or left/right pagination instead of multi-level menus, dropdowns, or hamburger icons.
- **Zero-reading operation**: Every primary action must use a concrete icon + short voice/sound cue. Text/Zhuyin is secondary; never require reading instructions to operate controls.
- **One instruction at a time**: Highlight/spotlight only the active step. Keep a large Replay Audio (`🔊`) control visible during learning/preview tasks.
- **Separate interactive elements from decoration**: Buttons need rounded corners, crisp `border-2`, soft elevation, and clear active/selected state feedback. Decorative backgrounds must be low-contrast and static.

## Touch, Ergonomics & Handedness
- **Minimum hit target**: `>= 64px` (target `64–88px`, ~2 cm) for all kid-facing interactive controls, with generous spacing between adjacent targets. Never rely on 24px/44px adult minimums.
- **No drag-only interactions**: Any drag/drop task (matching, sorting, puzzles) MUST also support two-tap placement (`tap item -> tap target`).
- **Forbidden triggers**: No `:hover`-only information, `dblclick`, `contextmenu` (right-click), or long-press interactions for kids.
- **Symmetric / centered primary actions**: Place primary CTAs ("Next", "Start", "Done") centered or symmetrically balanced—do NOT lock primary buttons in the bottom-right corner (keeps left-handed tablet users from blocking the screen).
- **Prevent double-tap misfires**: Lock/debounce interactive controls during transitions and card flips.

## Feedback & Safety
- **Multi-modal response within `100–200ms`**: Immediate visual (scale/glow/color) + gentle audio feedback on every tap.
- **Gentle error recovery**: Never use harsh sawtooth buzzers, large red X's, score wipes, or punitive timers. On wrong input, gently wobble/bounce and play a soft rounded tone.
- **Parental Gate required before**: Settings/customization, global mute override, reset progress, or external links. Hide adult controls in a low-prominence corner and gate behind simple arithmetic (e.g. `4 + 5 = ?`) or a sustained hold—never a single-click confirm.

## Required Browser / CSS Defenses
- Apply `user-select: none; -webkit-user-select: none; -webkit-touch-callout: none;` to interactive UI and canvases.
- Apply `touch-action: manipulation;` globally on buttons/controls (and `touch-action: none;` on custom drag surfaces).
- Unlock `AudioContext` on the first large tap. Isolate the global mute toggle behind the Parental Gate so kids don't accidentally silence the app.

## Stop & Ask When
- A requested feature conflicts with single-viewport layout or requires reading/typing.
- An external link, account flow, or irreversible delete lacks a Parental Gate design.

## Verification Criteria (Run Before Finishing)
- Check computed bounding boxes for all kid-facing interactive controls (`width >= 64` and `height >= 64`).
- Check viewport overflow (`scrollHeight <= innerHeight`, no horizontal scrollbar) on `1024x768` / `1280x800`.
- Verify two-tap placement works without drag events.
- Verify no interactive state depends on `:hover`, `ondblclick`, or `contextmenu`.
- Verify `user-select: none`, `-webkit-touch-callout: none`, `touch-action: manipulation`, and Parental Gate exist.

## Bundled Starter Primitives
- See `references/primitives.md` for drop-in CSS hit-target/touch defenses, audio unlock + debounce locking, gentle error tone, and arithmetic Parental Gate snippets.
