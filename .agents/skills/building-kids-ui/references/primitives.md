# Starter Primitives ("Pit of Success") for Ages 5–6 Kids UI

Use these drop-in patterns when building or refactoring kids UI so hit targets, touch defenses, debounce locking, audio unlock, and Parental Gate behavior are right by default.

## 1. CSS Defenses & Kid Hit Target Base (`kid-primitives.css`)

```css
/* Global touch & selection defenses */
body, button, canvas, [role="button"] {
  user-select: none;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
}

button, [role="button"] {
  touch-action: manipulation;
}

.drag-surface {
  touch-action: none;
}

/* Minimum 64px hit target for all kid-facing controls */
.kid-btn {
  min-width: 64px;
  min-height: 64px;
  padding: 12px 20px;
  border-radius: 18px;
  border: 2px solid var(--border);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 800;
  cursor: pointer;
  transition: transform 150ms ease, box-shadow 150ms ease, border-color 150ms ease;
}

.kid-btn:active {
  transform: scale(0.96);
}
```

## 2. Double-Tap Debounce & AudioContext Unlock (`kid-audio.js`)

```js
let audioCtx = null;
let uiLocked = false;

export function unlockAudio() {
  if (!audioCtx) {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (Ctx) audioCtx = new Ctx();
  }
  if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume();
}

export function withTransitionLock(fn, lockMs = 350) {
  if (uiLocked) return;
  uiLocked = true;
  try { fn(); } finally {
    setTimeout(() => { uiLocked = false; }, lockMs);
  }
}

// Gentle rounded error tone (no harsh sawtooth buzzers)
export function playGentleRetryTone() {
  unlockAudio();
  if (!audioCtx) return;
  const now = audioCtx.currentTime;
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = 'sine';
  osc.frequency.setValueAtTime(320, now);
  osc.frequency.exponentialRampToValueAtTime(240, now + 0.18);
  gain.gain.setValueAtTime(0.12, now);
  gain.gain.exponentialRampToValueAtTime(0.001, now + 0.2);
  osc.connect(gain);
  gain.connect(audioCtx.destination);
  osc.start(now);
  osc.stop(now + 0.2);
}
```

## 3. Simple Arithmetic Parental Gate (`parental-gate.js`)

```js
// Gate settings, global mute override, reset progress, or external links
export function createArithmeticGate() {
  const a = 3 + Math.floor(Math.random() * 6); // 3..8
  const b = 2 + Math.floor(Math.random() * 5); // 2..6
  const answer = a + b;
  const choices = [answer, answer + 1, Math.max(1, answer - 2)]
    .sort(() => Math.random() - 0.5);
  return { prompt: `家長驗證：${a} + ${b} = ?`, answer, choices };
}
```
