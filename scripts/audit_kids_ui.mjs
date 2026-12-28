#!/usr/bin/env node
/**
 * Deterministic Kids UI/UX Audit Script (Ages 5–6 Spec)
 * Usage: node scripts/audit_kids_ui.mjs [path/to/index.html]
 *
 * Checks measurable static/CSS/interaction rules from:
 *   .agents/skills/building-kids-ui/SKILL.md
 */
import fs from 'node:fs';
import path from 'node:path';

const targetPath = process.argv[2] || path.resolve('index.html');
if (!fs.existsSync(targetPath)) {
  console.error(`File not found: ${targetPath}`);
  process.exit(2);
}

const html = fs.readFileSync(targetPath, 'utf8');

const checks = [
  {
    name: 'CSS Defense: user-select: none',
    pass: /user-select\s*:\s*none/i.test(html),
    detail: 'Prevent accidental text highlighting during child taps/drags.'
  },
  {
    name: 'CSS Defense: -webkit-touch-callout: none',
    pass: /-webkit-touch-callout\s*:\s*none/i.test(html),
    detail: 'Prevent iOS/iPadOS long-press callout popups on images/cards.'
  },
  {
    name: 'CSS Defense: touch-action: manipulation',
    pass: /touch-action\s*:\s*manipulation/i.test(html),
    detail: 'Disable double-tap zoom delay on buttons and interactive controls.'
  },
  {
    name: 'No forbidden double-click / right-click triggers',
    pass: !/\b(ondblclick|dblclick|oncontextmenu|contextmenu)\b/i.test(html),
    detail: 'Kids ages 5–6 should never rely on double-click or right-click.'
  },
  {
    name: 'Gentle error audio (no harsh sawtooth buzzer)',
    pass: !/['"]sawtooth['"]/i.test(html),
    detail: 'Use soft sine/triangle tones instead of harsh sawtooth buzzers.'
  },
  {
    name: 'Minimum 64px hit target token/class present',
    pass: /(min-h-\[(6[4-9]|[7-9]\d|\d{3,})px\]|min-height\s*:\s*(6[4-9]|[7-9]\d|\d{3,})px|h-16\b|w-16\b)/.test(html),
    detail: 'Kid-facing primary controls must be >= 64px (target 64–88px).'
  },
  {
    name: 'Parental Gate present for adult/settings actions',
    pass: /(parental[-_]?gate|家長驗證|家長鎖)/i.test(html),
    detail: 'Gate settings, mute override, and progress resets behind a Parental Gate.'
  },
  {
    name: 'Double-tap / transition debounce guard present',
    pass: /(uiLocked|isTransitioning|debounce)/i.test(html),
    detail: 'Prevent double-tap misfires during transitions and card flips.'
  }
];

let failed = 0;
console.log(`\nKids UI Audit Report — ${targetPath}\n${'='.repeat(56)}`);
for (const c of checks) {
  const icon = c.pass ? 'PASS' : 'FAIL';
  console.log(`[${icon}] ${c.name}`);
  if (!c.pass) {
    failed += 1;
    console.log(`       -> ${c.detail}`);
  }
}
console.log(`${'='.repeat(56)}\nResult: ${checks.length - failed}/${checks.length} passed, ${failed} failed.\n`);
process.exit(failed > 0 ? 1 : 0);
