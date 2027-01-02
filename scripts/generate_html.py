import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "pokemon_506_full.json"
TRAINER_AVATARS_PATH = ROOT / "data" / "trainer_avatars.json"
HTML_PATH = ROOT / "index.html"
DEV_HTML_PATH = ROOT / "dev.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__APP_TITLE__</title>
  <meta name="description" content="專為小朋友設計的寶可夢國字連連看互動學習遊戲，完整收錄關都、城都、豐緣與帕底亞共 506 隻寶可夢。" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <script>
    (function () {
      const cs = getComputedStyle(document.documentElement);
      if (cs.getPropertyValue('--background').trim()) return;
      const s = document.createElement('style');
      s.textContent = `
        :root {
          --background: #f8fafc;
          --foreground: #0f172a;
          --card: #ffffff;
          --secondary: #e2e8f0;
          --border: #94a3b8;
          --primary: #2563eb;
          --primary-foreground: #ffffff;
          --success: #16a34a;
          --error: #dc2626;
          --placeholder: #64748b;
        }
        @media (prefers-color-scheme: dark) {
          :root {
            --background: #0f172a;
            --foreground: #f8fafc;
            --card: #1e293b;
            --secondary: #334155;
            --border: #64748b;
            --primary: #60a5fa;
            --primary-foreground: #0f172a;
            --success: #22c55e;
            --error: #f87171;
            --placeholder: #94a3b8;
          }
        }
      `;
      document.head.appendChild(s);
    })();
  </script>
  <style>
    * {
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
    }

    body, button, canvas, [role="button"] {
      user-select: none;
      -webkit-user-select: none;
      -webkit-touch-callout: none;
    }

    body {
      margin: 0;
      padding: 0;
    }

    button, [role="button"] {
      touch-action: manipulation;
    }

    .kid-hit-target {
      min-width: 64px;
      min-height: 64px;
    }

    /* 台灣國小課本風格：國字配右側直式注音 */
    .char-unit {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 2px;
      margin: 0 2px;
    }

    .char-glyph {
      font-size: clamp(1.55rem, 4.2vw, 2.5rem);
      font-weight: 800;
      line-height: 1.1;
      letter-spacing: 0.02em;
    }

    .char-glyph-sm {
      font-size: clamp(1.2rem, 3.2vw, 1.9rem);
      font-weight: 800;
      line-height: 1.1;
    }

    .zhuyin-col {
      display: inline-flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      font-size: 13px;
      line-height: 1.05;
      font-weight: 800;
      color: var(--foreground);
      opacity: 0.86;
      position: relative;
      min-width: 15px;
      padding-right: 7px;
    }

    .zhuyin-neutral {
      font-size: 13px;
      line-height: 0.72;
      margin-bottom: 1px;
    }

    .zhuyin-phonetic {
      display: flex;
      flex-direction: column;
      align-items: center;
      position: relative;
    }

    .zhuyin-tone {
      position: absolute;
      right: -8px;
      bottom: 1px;
      font-size: 13px;
      line-height: 1;
    }

    .hide-zhuyin .zhuyin-col {
      display: none;
    }

    /* 轉場與開場動畫 */
    @keyframes slideInRight {
      0% { opacity: 0; transform: translateX(28px) scale(0.985); }
      100% { opacity: 1; transform: translateX(0) scale(1); }
    }

    @keyframes slideInLeft {
      0% { opacity: 0; transform: translateX(-28px) scale(0.985); }
      100% { opacity: 1; transform: translateX(0) scale(1); }
    }

    @keyframes stageEnter {
      0% { opacity: 0; transform: translateY(16px) scale(0.975); }
      100% { opacity: 1; transform: translateY(0) scale(1); }
    }

    @keyframes stageExit {
      0% { opacity: 1; transform: translateY(0) scale(1); }
      100% { opacity: 0; transform: translateY(-12px) scale(0.975); }
    }

    @keyframes popIn {
      0% { transform: scale(0.9); opacity: 0; }
      70% { transform: scale(1.03); opacity: 1; }
      100% { transform: scale(1); opacity: 1; }
    }

    @keyframes splashZoom {
      0% { opacity: 0; transform: scale(0.8); }
      25% { opacity: 1; transform: scale(1.04); }
      78% { opacity: 1; transform: scale(1); }
      100% { opacity: 0; transform: scale(1.08); }
    }

    @keyframes floatSlow {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-5px); }
    }

    @keyframes shake {
      10%, 90% { transform: translateX(-3px); }
      20%, 80% { transform: translateX(5px); }
      30%, 50%, 70% { transform: translateX(-6px); }
      40%, 60% { transform: translateX(6px); }
    }

    .anim-slide-right {
      animation: slideInRight 0.34s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .anim-slide-left {
      animation: slideInLeft 0.34s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .anim-stage-in {
      animation: stageEnter 0.32s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .anim-stage-out {
      animation: stageExit 0.18s ease-in both;
    }

    .animate-pop {
      animation: popIn 0.28s cubic-bezier(0.22, 1, 0.36, 1) both;
    }

    .anim-splash {
      animation: splashZoom 0.92s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .anim-float {
      animation: floatSlow 3.2s ease-in-out infinite;
    }

    /* 高對比按鈕與卡片樣式（兼顧 Light / Dark 主題） */
    .hc-surface {
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.10), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }

    .tier-card, .option-card {
      box-shadow: 0 3px 12px rgba(0, 0, 0, 0.10);
      transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1),
                  box-shadow 0.2s ease,
                  border-color 0.2s ease,
                  background-color 0.2s ease;
    }

    .tier-card:hover {
      transform: translateY(-4px) scale(1.015);
      border-color: var(--primary);
      box-shadow: 0 12px 26px -8px rgba(0, 0, 0, 0.28), 0 0 0 2px var(--primary);
    }

    .tier-card:active {
      transform: scale(0.985);
    }

    .option-card:hover {
      transform: translateY(-2px);
      border-color: var(--primary);
    }

    .option-card.is-active {
      border-color: var(--primary);
      box-shadow: 0 0 0 3px var(--primary), 0 6px 16px -6px rgba(0, 0, 0, 0.2);
      background-color: var(--secondary);
    }

    .match-card {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
      transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1),
                  box-shadow 0.18s ease,
                  border-color 0.18s ease,
                  background-color 0.18s ease;
      touch-action: none;
    }

    .match-card:hover:not(.is-matched) {
      transform: translateY(-2px);
      border-color: var(--primary);
    }

    .match-card.is-selected {
      transform: scale(1.03);
      box-shadow: 0 0 0 3.5px var(--primary), 0 8px 20px -6px rgba(0, 0, 0, 0.25);
      border-color: var(--primary);
    }

    .match-card.is-hover-target {
      transform: scale(1.045);
      box-shadow: 0 0 0 3.5px var(--accent), 0 8px 20px -6px rgba(0, 0, 0, 0.25);
      border-color: var(--accent);
    }

    .match-card.is-matched {
      opacity: 0.96;
      border-color: var(--success);
      box-shadow: 0 0 0 2px var(--success);
    }

    .match-card.is-wrong {
      animation: shake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
      border-color: var(--error);
      box-shadow: 0 0 0 3.5px var(--error);
    }

    /* 高對比連接點 */
    .anchor-dot {
      width: 22px;
      height: 22px;
      border-radius: 9999px;
      border: 3.5px solid var(--foreground);
      opacity: 0.65;
      background: var(--card);
      transition: transform 0.15s ease, background-color 0.15s ease, border-color 0.15s ease, opacity 0.15s ease;
      flex-shrink: 0;
    }

    .match-card.is-selected .anchor-dot,
    .match-card.is-hover-target .anchor-dot {
      transform: scale(1.25);
      opacity: 1;
      border-color: var(--primary);
      background: var(--primary);
    }

    .match-card.is-matched .anchor-dot {
      opacity: 1;
      border-color: var(--success);
      background: var(--success);
    }

    .no-scrollbar::-webkit-scrollbar {
      display: none;
    }
    .no-scrollbar {
      -ms-overflow-style: none;
      scrollbar-width: none;
    }

    .connection-line {
      stroke-linecap: round;
      fill: none;
    }

    .drag-line {
      stroke-linecap: round;
      stroke-dasharray: 8 6;
      fill: none;
    }

    .poke-img {
      image-rendering: auto;
      filter: drop-shadow(0 5px 8px rgba(0, 0, 0, 0.2));
      pointer-events: none;
    }

    .char-glyph-xl {
      font-size: clamp(2.5rem, 7.5vw, 3.8rem);
      font-weight: 900;
      line-height: 1.1;
      letter-spacing: 0.04em;
    }

    /* 全螢幕沈浸式預習層、答題層與實驗戰鬥道館層 */
    #view-game, #view-preview, #view-battle-lab {
      position: fixed;
      inset: 0;
      z-index: 40;
      width: 100vw;
      height: 100dvh;
      overflow-y: auto;
      background-color: var(--background);
    }

    @keyframes safariBushRustle {
      0%, 100% { transform: rotate(0deg) scale(1); }
      25% { transform: rotate(-4deg) scale(1.03); }
      50% { transform: rotate(4deg) scale(1.05); }
      75% { transform: rotate(-2deg) scale(1.02); }
    }
    .animate-safari-bush {
      animation: safariBushRustle 1.8s ease-in-out infinite;
    }
    @keyframes safariBallWobble {
      0%, 100% { transform: rotate(0deg) translateX(0); }
      20% { transform: rotate(-22deg) translateX(-8px); }
      40% { transform: rotate(18deg) translateX(8px); }
      60% { transform: rotate(-14deg) translateX(-5px); }
      80% { transform: rotate(10deg) translateX(4px); }
    }
    .animate-safari-wobble {
      animation: safariBallWobble 0.72s ease-in-out infinite;
    }

    @keyframes lungeRight {
      0% { transform: translateX(0) scale(1); }
      40% { transform: translateX(36px) translateY(-10px) scale(1.1); }
      100% { transform: translateX(0) scale(1); }
    }

    @keyframes hitFlash {
      0%, 100% { opacity: 1; transform: translateX(0); }
      25% { opacity: 0.25; transform: translateX(10px); }
      50% { opacity: 1; transform: translateX(-8px); }
      75% { opacity: 0.35; transform: translateX(6px); }
    }

    @keyframes evolveGlow {
      0% { filter: brightness(1) drop-shadow(0 0 0px #facc15); transform: scale(1); }
      45% { filter: brightness(3.2) drop-shadow(0 0 28px #facc15); transform: scale(1.18); }
      100% { filter: brightness(1) drop-shadow(0 4px 6px rgba(0,0,0,0.2)); transform: scale(1); }
    }

    @keyframes lungeLeft {
      0% { transform: translateX(0) scale(1); }
      40% { transform: translateX(-36px) translateY(10px) scale(1.1); }
      100% { transform: translateX(0) scale(1); }
    }

    .anim-lunge { animation: lungeRight 0.85s cubic-bezier(0.22, 1, 0.36, 1); }
    .anim-enemy-lunge { animation: lungeLeft 0.85s cubic-bezier(0.22, 1, 0.36, 1); }
    .anim-hit { animation: hitFlash 0.9s ease 0.18s; }
    .anim-evolve { animation: evolveGlow 1.15s ease-in-out; }
    .silhouette-img { filter: brightness(0) contrast(1.2) drop-shadow(0 4px 8px rgba(0,0,0,0.25)); transition: filter 0.6s ease; }

    @keyframes vfxPulseRing {
      0% { transform: translate(-50%, -50%) scale(0.35); opacity: 0.95; }
      55% { transform: translate(-50%, -50%) scale(1.45); opacity: 0.7; }
      100% { transform: translate(-50%, -50%) scale(2.05); opacity: 0; }
    }
    @keyframes vfxParticleFly {
      0% { transform: translate(-50%, -50%) scale(0.5) rotate(0deg); opacity: 0; }
      18% { opacity: 1; }
      80% { opacity: 0.95; }
      100% { transform: translate(calc(-50% + var(--tx)), calc(-50% + var(--ty))) scale(1.25) rotate(var(--rot)); opacity: 0; }
    }
    @keyframes vfxBoltStrike {
      0% { transform: translate(-50%, -85%) scale(0.75); opacity: 0; }
      18% { transform: translate(-50%, -50%) scale(1.15); opacity: 1; }
      45% { transform: translate(-50%, -50%) scale(1.0); opacity: 0.85; }
      65% { transform: translate(-50%, -50%) scale(1.1); opacity: 1; }
      100% { transform: translate(-50%, -45%) scale(0.95); opacity: 0; }
    }
    @keyframes vfxScreenFlash {
      0% { opacity: 0; }
      22% { opacity: 0.32; }
      55% { opacity: 0.16; }
      100% { opacity: 0; }
    }
    .vfx-overlay {
      position: absolute;
      inset: 0;
      pointer-events: none;
      z-index: 25;
      overflow: hidden;
      border-radius: inherit;
    }
    .vfx-flash {
      position: absolute;
      inset: 0;
      animation: vfxScreenFlash 1.2s ease-out forwards;
    }
    .vfx-ring {
      position: absolute;
      width: 110px;
      height: 110px;
      border-radius: 9999px;
      border-width: 6px;
      border-style: solid;
      animation: vfxPulseRing 1.2s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    .vfx-ring-big {
      width: 150px;
      height: 150px;
      border-width: 8px;
    }
    .vfx-particle {
      position: absolute;
      font-size: 2rem;
      line-height: 1;
      animation: vfxParticleFly 1.25s cubic-bezier(0.16, 1, 0.3, 1) forwards;
      filter: drop-shadow(0 3px 6px rgba(0,0,0,0.25));
    }
    .vfx-center-fx {
      position: absolute;
      animation: vfxBoltStrike 1.15s ease-out forwards;
      filter: drop-shadow(0 0 14px rgba(255,255,255,0.8));
    }
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased min-h-screen">
  <!-- 慶祝彩帶畫布 -->
  <canvas id="confetti-canvas" class="fixed inset-0 pointer-events-none z-50"></canvas>

  <!-- 全螢幕戰鬥開場轉場（點選難度後 0.9 秒閃現） -->
  <div id="battle-splash" class="fixed inset-0 z-50 hidden items-center justify-center bg-[var(--background)] pointer-events-none">
    <div id="battle-splash-inner" class="flex flex-col items-center gap-4 text-center px-6">
      <div id="splash-art" class="flex items-center justify-center gap-2"></div>
      <div id="splash-badge" class="px-3.5 py-1 rounded-full text-xs font-black tracking-wider"></div>
      <div id="splash-title" class="text-3xl sm:text-4xl font-black tracking-tight"></div>
      <div id="splash-sub" class="text-sm font-bold text-[var(--muted-foreground)]"></div>
    </div>
  </div>

  <!-- 主頁面容器（首頁快速開玩 / 自訂設定 / 成績單） -->
  <div id="app-container" class="max-w-5xl mx-auto px-3 sm:px-6 py-4 sm:py-6 space-y-4">
    <!-- 頂部標題與常駐工具列 -->
    <header id="app-header" class="hc-surface bg-[var(--card)] border-2 border-[var(--border)] rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3">
      <div class="flex items-center gap-3 min-w-0">
        <div class="w-12 h-12 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)] flex items-center justify-center shrink-0" aria-hidden="true">
          <svg viewBox="0 0 40 40" class="w-8 h-8">
            <circle cx="20" cy="20" r="17" fill="#ef4444" stroke="#1f2937" stroke-width="2.5"/>
            <path d="M3 20 A17 17 0 0 0 37 20 Z" fill="#ffffff" stroke="#1f2937" stroke-width="2.5"/>
            <line x1="3" y1="20" x2="37" y2="20" stroke="#1f2937" stroke-width="3"/>
            <circle cx="20" cy="20" r="5.5" fill="#ffffff" stroke="#1f2937" stroke-width="2.5"/>
            <circle cx="20" cy="20" r="2.2" fill="#e5e7eb"/>
          </svg>
        </div>
        <div class="min-w-0">
          <h1 class="text-xl sm:text-2xl font-black tracking-tight truncate">寶可夢國字連連看 <span class="text-xs sm:text-sm font-extrabold px-2.5 py-0.5 rounded-full bg-[var(--secondary)] border-2 border-[var(--border)] align-middle ml-1">關都・城都・豐緣・帕底亞 506</span></h1>
          <p class="text-sm text-[var(--foreground)]/80 font-semibold truncate">選好地區與難度，立刻全螢幕開玩！</p>
        </div>
      </div>

      <!-- 大圖示高對比工具按鈕群 -->
      <div class="flex flex-wrap items-center gap-2">
        <span id="dev-flavor-badge" class="hidden min-h-[48px] items-center gap-1.5 px-3.5 py-2 rounded-2xl border-2 border-amber-500 bg-amber-500/15 text-amber-700 dark:text-amber-300 text-sm sm:text-base font-black">
          🧪 DEV 實驗版
        </span>

        <button id="btn-open-profile" type="button" title="訓練家檔案與切換"
          class="min-h-[48px] pl-2 pr-3.5 py-1.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black transition cursor-pointer flex items-center gap-2 shadow-xs">
          <span id="header-trainer-avatar" class="w-8 h-8 rounded-full bg-[var(--card)] border border-[var(--border)] overflow-hidden flex items-center justify-center shrink-0"></span>
          <span id="header-trainer-name" class="max-w-[96px] truncate">訓練家</span>
        </button>

        <button id="btn-ball-counter" type="button" class="min-h-[48px] flex items-center gap-1.5 px-3.5 py-2 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)] hover:border-[var(--primary)] text-base font-black transition cursor-pointer shadow-xs" title="已收集精靈球數（點擊查看檔案）">
          <svg viewBox="0 0 40 40" class="w-6 h-6 shrink-0" aria-hidden="true">
            <circle cx="20" cy="20" r="17" fill="#ef4444" stroke="#1f2937" stroke-width="2.6"/>
            <path d="M3 20 A17 17 0 0 0 37 20 Z" fill="#ffffff" stroke="#1f2937" stroke-width="2.6"/>
            <line x1="3" y1="20" x2="37" y2="20" stroke="#1f2937" stroke-width="3.2"/>
            <circle cx="20" cy="20" r="5.6" fill="#ffffff" stroke="#1f2937" stroke-width="2.6"/>
            <circle cx="20" cy="20" r="2.2" fill="#e5e7eb"/>
          </svg>
          <span id="star-count" class="tabular-nums">0</span>
        </button>

        <button id="btn-toggle-zhuyin" type="button"
          class="min-h-[48px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-extrabold transition cursor-pointer flex items-center gap-2 shadow-xs">
          <span class="text-lg font-black leading-none">ㄅ</span>
          <span>注音</span>
          <span id="zhuyin-state" class="px-2 py-0.5 rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)] text-xs sm:text-sm font-black">開</span>
        </button>

        <button id="btn-toggle-sound" type="button"
          class="min-h-[48px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-extrabold transition cursor-pointer flex items-center gap-2 shadow-xs">
          <span id="sound-icon" class="text-xl leading-none" aria-hidden="true">🔊</span>
          <span id="sound-state" class="hidden sm:inline">聲音開</span>
        </button>

        <button id="btn-open-dex" type="button"
          class="min-h-[48px] px-4 py-2 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm sm:text-base font-black transition cursor-pointer flex items-center gap-2 shadow-sm">
          <span class="text-xl leading-none" aria-hidden="true">📖</span>
          <span>圖鑑</span>
          <span id="caught-badge" class="px-2 py-0.5 rounded-lg bg-black/25 text-xs sm:text-sm font-black tabular-nums">0/506</span>
        </button>
      </div>
    </header>

    <!-- =================================================================== -->
    <!-- 畫面負一（重整優先顯示）：訓練家選擇與新增頁面                            -->
    <!-- =================================================================== -->
    <section id="view-trainer" aria-label="訓練家選擇頁面" class="hc-surface bg-[var(--card)] border-2 border-[var(--border)] rounded-3xl p-5 sm:p-8 shadow-sm space-y-6">
      <div class="text-center space-y-2">
        <div class="inline-flex items-center justify-center w-16 h-16 rounded-3xl bg-[var(--secondary)] border-2 border-[var(--border)] mx-auto" aria-hidden="true">
          <svg viewBox="0 0 40 40" class="w-11 h-11">
            <circle cx="20" cy="20" r="17" fill="#ef4444" stroke="#1f2937" stroke-width="2.5"/>
            <path d="M3 20 A17 17 0 0 0 37 20 Z" fill="#ffffff" stroke="#1f2937" stroke-width="2.5"/>
            <line x1="3" y1="20" x2="37" y2="20" stroke="#1f2937" stroke-width="3"/>
            <circle cx="20" cy="20" r="5.5" fill="#ffffff" stroke="#1f2937" stroke-width="2.5"/>
            <circle cx="20" cy="20" r="2.2" fill="#e5e7eb"/>
          </svg>
        </div>
        <h2 class="text-2xl sm:text-3xl font-black tracking-tight">歡迎回來！請選擇你的訓練家</h2>
        <p class="text-sm sm:text-base font-bold text-[var(--foreground)]/75">每位訓練家的精靈球、圖鑑收服與認字紀錄都會獨立保存喔！</p>
      </div>

      <!-- 訓練家列表面板 -->
      <div id="trainer-list-panel" class="space-y-5">
        <div id="trainer-cards-grid" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4"></div>
        <div class="flex justify-center pt-1">
          <button id="btn-show-create-trainer" type="button"
            class="min-h-[64px] px-7 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-lg font-black transition cursor-pointer flex items-center justify-center gap-2 shadow-md">
            <span class="text-2xl leading-none">➕</span>
            <span>新增訓練家</span>
          </button>
        </div>
      </div>

      <!-- 新增訓練家表單面板 -->
      <div id="trainer-create-panel" class="hidden space-y-5 max-w-2xl mx-auto">
        <div class="space-y-2">
          <label for="trainer-name-input" class="block text-base sm:text-lg font-black">1. 輸入訓練家名字</label>
          <input id="trainer-name-input" type="text" maxlength="12" placeholder="輸入你的名字（例：小智、皮皮）"
            class="w-full min-h-[56px] px-4 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] text-lg font-black text-[var(--foreground)] placeholder:text-[var(--placeholder)] focus:outline-none focus:border-[var(--primary)]" />
          <p id="trainer-name-error" class="text-sm font-bold text-[var(--error)] min-h-[20px]"></p>
        </div>

        <div class="space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <span class="text-base sm:text-lg font-black">2. 選擇你的頭像</span>
            <div class="flex items-center gap-2">
              <button id="btn-avatar-tab-pokemon" type="button"
                class="min-h-[48px] px-4 py-2 rounded-xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-sm sm:text-base font-black cursor-pointer transition">
                🐾 御三家寶可夢
              </button>
              <button id="btn-avatar-tab-trainer" type="button"
                class="min-h-[48px] px-4 py-2 rounded-xl border-2 border-[var(--border)] bg-[var(--secondary)] text-sm sm:text-base font-black cursor-pointer transition">
                🧢 歷代訓練家
              </button>
            </div>
          </div>
          <div id="trainer-avatar-grid" class="grid grid-cols-3 sm:grid-cols-4 gap-3"></div>
        </div>

        <div class="flex flex-wrap items-center justify-center gap-3 pt-2">
          <button id="btn-cancel-create-trainer" type="button"
            class="hidden min-h-[64px] px-6 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-base sm:text-lg font-black cursor-pointer transition">
            ⬅️ 返回列表
          </button>
          <button id="btn-confirm-create-trainer" type="button"
            class="min-h-[64px] px-8 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-lg font-black cursor-pointer transition shadow-md">
            ✅ 建立訓練家並出發！
          </button>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- 畫面零（首頁）：選擇地區 ＋ 直接開始遊玩（四大寶可夢難度）＋ 自訂入口        -->
    <!-- =================================================================== -->
    <section id="view-home" aria-label="直接開始遊玩" class="hidden hc-surface bg-[var(--card)] border-2 border-[var(--border)] rounded-2xl p-4 sm:p-6 space-y-5">
      <div class="text-center space-y-3">
        <h2 class="text-2xl sm:text-3xl font-black tracking-tight">選擇挑戰地區與難度，馬上開玩！</h2>

        <!-- 地區選擇列（關都 / 城都 / 全部） -->
        <div id="region-tabs" class="flex flex-wrap items-center justify-center gap-2.5 pt-1" role="tablist" aria-label="選擇寶可夢地區"></div>

        <!-- 考前閃卡預習開關 -->
        <div class="flex justify-center">
          <button id="btn-toggle-preview" type="button"
            class="min-h-[48px] inline-flex flex-wrap items-center justify-center gap-2.5 px-5 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black transition cursor-pointer shadow-xs">
            <span class="text-2xl leading-none">🃏</span>
            <span>考前閃卡預習</span>
            <span id="preview-toggle-badge" class="px-2.5 py-0.5 rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)] text-sm font-black">開</span>
            <span class="text-sm font-bold text-[var(--foreground)]/75">預習聽發音 ➔ 考試關語音鈕</span>
          </button>
        </div>
      </div>

      <!-- 四大寶可夢難度卡片 -->
      <div id="quick-tier-grid" class="grid grid-cols-1 sm:grid-cols-2 gap-4"></div>

      <!-- 🧪 實驗功能區：寶可夢捕獲與回合制戰鬥實驗模式（僅 dev.html 顯示） -->
      <div id="experimental-lab-section" class="pt-5 border-t-2 border-[var(--card-border)] space-y-3.5">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-2.5">
            <span class="text-2xl leading-none" aria-hidden="true">🧪</span>
            <div>
              <h3 class="text-lg sm:text-xl font-black tracking-tight flex items-center gap-2">
                <span>實驗功能區・捕獲與戰鬥實驗室</span>
                <span class="px-2 py-0.5 rounded-full text-xs font-black bg-[var(--primary)] text-[var(--primary-foreground)]">13 種新玩法</span>
              </h3>
              <p class="text-xs sm:text-sm font-semibold text-[var(--foreground)]/75">搭配上方選擇的地區（關都／城都／豐緣／帕底亞／全部），搶先體驗寶可夢 GO 滑動投球、草叢捕獲與戰鬥模式！</p>
            </div>
          </div>
        </div>
        <div id="lab-modes-grid" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3"></div>
      </div>

      <!-- 分隔線 + 保留原本的客製化設定入口 -->
      <div class="pt-4 border-t-2 border-[var(--card-border)] flex flex-col sm:flex-row items-center justify-between gap-3">
        <div class="text-sm sm:text-base font-bold text-[var(--foreground)]/80 text-center sm:text-left">
          想自訂連線數量（1對1～4對4）、題數或自由練習？
        </div>
        <button id="btn-open-custom" type="button"
          class="min-h-[50px] px-5 py-2.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black transition cursor-pointer shrink-0 flex items-center gap-2 shadow-xs">
          <span class="text-2xl leading-none">⚙️</span>
          <span>進階自訂設定</span>
        </button>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- 畫面一：進階逐頁自訂精靈（完整保留原功能）                               -->
    <!-- =================================================================== -->
    <section id="view-setup" aria-label="進階自訂設定精靈" class="hidden bg-[var(--card)] border border-[var(--border)] rounded-2xl p-4 sm:p-6 shadow-sm space-y-5 overflow-hidden">
      <div class="flex items-center justify-between gap-2 pb-2">
        <button id="btn-setup-home" type="button"
          class="px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs font-extrabold transition cursor-pointer">
          ⬅️ 回快速選難度
        </button>
        <span class="text-xs font-bold text-[var(--muted-foreground)]">進階自訂模式</span>
      </div>

      <!-- 步驟進度條 -->
      <nav aria-label="設定步驟" class="flex items-center justify-between gap-2 pb-4 border-b border-[var(--card-border)]">
        <button type="button" data-goto-step="1" class="step-pill flex-1 flex items-center justify-center gap-2 py-2 px-2 rounded-xl text-xs sm:text-sm font-extrabold transition cursor-pointer">
          <span class="step-num w-6 h-6 rounded-full flex items-center justify-center text-xs font-black">1</span>
          <span class="truncate">選互動模式</span>
        </button>
        <span class="text-[var(--muted-foreground)] text-xs">›</span>
        <button type="button" data-goto-step="2" class="step-pill flex-1 flex items-center justify-center gap-2 py-2 px-2 rounded-xl text-xs sm:text-sm font-extrabold transition cursor-pointer">
          <span class="step-num w-6 h-6 rounded-full flex items-center justify-center text-xs font-black">2</span>
          <span class="truncate">選連線數量</span>
        </button>
        <span class="text-[var(--muted-foreground)] text-xs">›</span>
        <button type="button" data-goto-step="3" class="step-pill flex-1 flex items-center justify-center gap-2 py-2 px-2 rounded-xl text-xs sm:text-sm font-extrabold transition cursor-pointer">
          <span class="step-num w-6 h-6 rounded-full flex items-center justify-center text-xs font-black">3</span>
          <span class="truncate">選字數與開始</span>
        </button>
      </nav>

      <!-- Step 1 -->
      <div id="setup-step-1" class="space-y-5">
        <div class="text-center space-y-1">
          <h2 class="text-xl sm:text-2xl font-black">步驟 1：選擇互動模式</h2>
          <p class="text-xs sm:text-sm text-[var(--muted-foreground)]">選擇「自由練習」輕鬆認字，或「題數挑戰」測驗拿大師球！</p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <button id="card-mode-free" type="button"
            class="option-card text-left p-5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] cursor-pointer space-y-2.5">
            <div class="flex items-center justify-between">
              <span class="text-3xl" aria-hidden="true">🎮</span>
              <span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-[var(--card)] border border-[var(--border)]">無壓力</span>
            </div>
            <div class="text-lg font-black">自由練習</div>
            <p class="text-xs sm:text-sm text-[var(--muted-foreground)] leading-relaxed">無限題庫輕鬆玩，不計分、隨時練習認國字與注音。</p>
          </button>

          <button id="card-mode-challenge" type="button"
            class="option-card text-left p-5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] cursor-pointer space-y-2.5">
            <div class="flex items-center justify-between">
              <span class="text-3xl" aria-hidden="true">🏆</span>
              <span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-[var(--card)] border border-[var(--border)]">計分＋重考</span>
            </div>
            <div class="text-lg font-black">題數挑戰</div>
            <p class="text-xs sm:text-sm text-[var(--muted-foreground)] leading-relaxed">自訂題數計分，結算頒發四級精靈球，附答錯複習與錯誤重考！</p>
          </button>
        </div>

        <div id="step1-challenge-options" class="hidden rounded-2xl bg-[var(--secondary)] border border-[var(--border)] p-4 space-y-3 animate-pop">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <label for="challenge-count-input" class="text-sm font-extrabold">🎯 設定本次挑戰題數：</label>
            <div class="flex items-center gap-2">
              <input id="challenge-count-input" type="number" min="1" max="50" value="10"
                class="w-20 px-2.5 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--card)] text-base font-black text-center tabular-nums focus:outline-none focus:ring-2 focus:ring-[var(--primary)]" />
              <span class="text-xs font-bold text-[var(--muted-foreground)]">題（1–50）</span>
            </div>
          </div>
          <div class="flex flex-wrap items-center gap-2">
            <span class="text-xs font-bold text-[var(--muted-foreground)]">快速選擇：</span>
            <button type="button" data-preset-count="5" class="preset-count-btn px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--card)] hover:opacity-90 text-xs font-extrabold cursor-pointer">5 題</button>
            <button type="button" data-preset-count="10" class="preset-count-btn px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--card)] hover:opacity-90 text-xs font-extrabold cursor-pointer">10 題</button>
            <button type="button" data-preset-count="15" class="preset-count-btn px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--card)] hover:opacity-90 text-xs font-extrabold cursor-pointer">15 題</button>
            <button type="button" data-preset-count="20" class="preset-count-btn px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--card)] hover:opacity-90 text-xs font-extrabold cursor-pointer">20 題</button>
          </div>
        </div>

        <div class="flex justify-end pt-2">
          <button id="btn-step1-next" type="button"
            class="px-6 py-3 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm sm:text-base font-extrabold transition cursor-pointer shadow-sm">
            下一步：選連線數量 ➡️
          </button>
        </div>
      </div>

      <!-- Step 2 -->
      <div id="setup-step-2" class="hidden space-y-5">
        <div class="text-center space-y-1">
          <h2 class="text-xl sm:text-2xl font-black">步驟 2：選擇連線數量難度</h2>
          <p class="text-xs sm:text-sm text-[var(--muted-foreground)]">左邊是寶可夢圖片數量，右邊是國字選項數量</p>
        </div>

        <div id="difficulty-cards" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3"></div>

        <div class="flex items-center justify-between pt-2">
          <button id="btn-step2-prev" type="button"
            class="px-4 py-2.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-sm font-bold transition cursor-pointer">
            ⬅️ 上一步
          </button>
          <button id="btn-step2-next" type="button"
            class="px-6 py-3 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm sm:text-base font-extrabold transition cursor-pointer shadow-sm">
            下一步：選字數難度 ➡️
          </button>
        </div>
      </div>

      <!-- Step 3 -->
      <div id="setup-step-3" class="hidden space-y-5">
        <div class="text-center space-y-1">
          <h2 class="text-xl sm:text-2xl font-black">步驟 3：選擇選項字數與節奏</h2>
          <p class="text-xs sm:text-sm text-[var(--muted-foreground)]">推薦「同字數選項」，讓每個選項字數一樣、練出真正認字力！</p>
        </div>

        <div id="length-cards" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3"></div>

        <div class="rounded-2xl bg-[var(--secondary)] border border-[var(--border)] p-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <div class="text-sm font-extrabold">⏱️ 答對後自動跳下一題</div>
            <div class="text-xs text-[var(--muted-foreground)]">每題連對完畢，倒數幾秒後自動進入下一題</div>
          </div>
          <div id="auto-delay-btns" class="flex flex-wrap items-center gap-1.5"></div>
        </div>

        <div class="rounded-2xl border border-[var(--border)] bg-[var(--background)] p-3.5 flex flex-wrap items-center justify-between gap-3">
          <div class="text-xs sm:text-sm font-bold text-[var(--muted-foreground)]">
            目前設定：<span id="setup-summary-text" class="text-[var(--foreground)] font-extrabold"></span>
          </div>
          <div class="flex items-center gap-2 w-full sm:w-auto justify-between sm:justify-end">
            <button id="btn-step3-prev" type="button"
              class="px-4 py-2.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-sm font-bold transition cursor-pointer">
              ⬅️ 上一步
            </button>
            <button id="btn-start-game" type="button"
              class="px-6 py-3 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm sm:text-base font-black transition cursor-pointer shadow-sm">
              🚀 開始答題！
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- 畫面三：題數挑戰結算成績單（四級精靈球 + 答錯複習 + 錯誤重考）             -->
    <!-- =================================================================== -->
    <section id="view-result" class="hidden bg-[var(--card)] border border-[var(--border)] rounded-2xl p-4 sm:p-6 shadow-sm space-y-5">
      <div class="rounded-2xl bg-[var(--secondary)] border border-[var(--border)] p-5 sm:p-6 flex flex-col sm:flex-row items-center gap-5">
        <div id="result-ball-svg" class="w-28 h-28 sm:w-32 sm:h-32 shrink-0 flex items-center justify-center"></div>
        <div class="flex-1 text-center sm:text-left space-y-2 min-w-0">
          <div class="flex flex-wrap items-center justify-center sm:justify-start gap-2">
            <span id="result-rank-badge" class="px-3 py-1 rounded-full text-sm font-extrabold">大師球</span>
            <span id="result-mode-badge" class="px-2.5 py-1 rounded-full text-xs font-bold bg-[var(--card)] border border-[var(--border)] text-[var(--muted-foreground)]">10 題挑戰</span>
          </div>
          <div id="result-score-wrap" class="flex items-baseline justify-center sm:justify-start gap-2">
            <span id="result-score" class="text-4xl sm:text-5xl font-black tabular-nums">100</span>
            <span class="text-lg font-bold text-[var(--muted-foreground)]">分</span>
          </div>
          <div id="result-retry-headline" class="hidden text-2xl sm:text-3xl font-black tracking-tight text-[var(--primary)]">
            🌟 錯題全部複習完成！
          </div>
          <div id="result-reward-pill" class="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-[var(--card)] border-2 border-[var(--primary)]/50 text-sm sm:text-base font-black text-[var(--primary)] shadow-xs">
            🎉 獲得 1 顆大師球！
          </div>
          <p id="result-message" class="text-sm font-semibold"></p>
          <div class="flex flex-wrap items-center justify-center sm:justify-start gap-2 pt-1 text-xs font-bold text-[var(--muted-foreground)] tabular-nums">
            <span id="stat-perfect" class="px-2.5 py-1 rounded-lg bg-[var(--card)] border border-[var(--border)]">一次連對：0 / 0</span>
            <span id="stat-mistakes" class="px-2.5 py-1 rounded-lg bg-[var(--card)] border border-[var(--border)]">失誤次數：0</span>
            <span id="stat-time" class="px-2.5 py-1 rounded-lg bg-[var(--card)] border border-[var(--border)]">花費時間：00:00</span>
          </div>
        </div>
      </div>

      <!-- 四等級分數對照條 -->
      <div id="result-tiers-grid" class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
        <div id="tier-pokeball" class="p-2.5 rounded-xl border border-[var(--border)] bg-[var(--background)] flex items-center gap-2">
          <span class="text-base">🔴</span>
          <div><div class="font-extrabold">精靈球</div><div class="text-[var(--muted-foreground)]">0–59 分</div></div>
        </div>
        <div id="tier-greatball" class="p-2.5 rounded-xl border border-[var(--border)] bg-[var(--background)] flex items-center gap-2">
          <span class="text-base">🔵</span>
          <div><div class="font-extrabold">超級球</div><div class="text-[var(--muted-foreground)]">60–79 分</div></div>
        </div>
        <div id="tier-ultraball" class="p-2.5 rounded-xl border border-[var(--border)] bg-[var(--background)] flex items-center gap-2">
          <span class="text-base">🟡</span>
          <div><div class="font-extrabold">高級球</div><div class="text-[var(--muted-foreground)]">80–94 分</div></div>
        </div>
        <div id="tier-masterball" class="p-2.5 rounded-xl border border-[var(--border)] bg-[var(--background)] flex items-center gap-2">
          <span class="text-base">🟣</span>
          <div><div class="font-extrabold">大師球</div><div class="text-[var(--muted-foreground)]">95–100 分</div></div>
        </div>
      </div>

      <!-- 操作按鈕群（大按鈕＋大圖示＋清晰文字） -->
      <div class="flex flex-wrap items-center justify-center sm:justify-between gap-3 pt-1">
        <div class="flex flex-wrap items-center justify-center gap-2.5">
          <button id="btn-retry-wrong" type="button"
            class="hidden min-h-[52px] px-5 py-3 rounded-2xl border-2 border-[var(--error)] bg-[var(--error)] text-white hover:opacity-90 text-base font-black transition cursor-pointer shadow-md flex items-center gap-2">
            <span class="text-xl leading-none">🔁</span>
            <span id="btn-retry-wrong-label">錯誤重考（0 隻）</span>
          </button>
          <button id="btn-play-again" type="button"
            class="min-h-[52px] px-6 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base font-black transition cursor-pointer shadow-md flex items-center gap-2">
            <span class="text-xl leading-none">🚀</span>
            <span>再挑戰一次</span>
          </button>
        </div>
        <div class="flex items-center gap-2.5">
          <button id="btn-result-home" type="button"
            class="min-h-[52px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black transition cursor-pointer flex items-center gap-2 shadow-xs">
            <span class="text-xl leading-none">🏠</span>
            <span>回首頁</span>
          </button>
          <button id="btn-result-setup" type="button"
            class="min-h-[52px] px-4 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-sm sm:text-base font-black transition cursor-pointer flex items-center gap-1.5 shadow-xs">
            <span class="text-xl leading-none">⚙️</span>
            <span>自訂</span>
          </button>
        </div>
      </div>

      <!-- 答錯複習字卡區 -->
      <div id="wrong-review-section" class="hidden pt-4 border-t-2 border-[var(--card-border)] space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="text-lg font-black">📝 答錯寶可夢複習字卡</h2>
            <p class="text-sm font-semibold text-[var(--foreground)]/80">點擊卡片可反覆聽發音、記住國字，準備好就可以按上方「錯誤重考」！</p>
          </div>
          <span id="wrong-count-pill" class="px-3 py-1 rounded-xl bg-[var(--secondary)] border-2 border-[var(--border)] text-sm font-black">共 0 隻</span>
        </div>
        <div id="wrong-review-grid" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3"></div>
      </div>

      <!-- 難度通關解鎖提示卡 -->
      <div id="tier-unlock-banner" class="hidden rounded-2xl border-2 border-[var(--primary)] bg-[var(--secondary)] p-4 text-center text-base font-black text-[var(--foreground)]"></div>

      <!-- 滿分零錯題賀卡 -->
      <div id="perfect-banner" class="hidden rounded-2xl border-2 border-[var(--success)] bg-[var(--background)] p-4 text-center text-base font-black text-[var(--success)]">
        🌟 零失誤完美通關！沒有任何答錯的寶可夢，太佩服你了！
      </div>
    </section>
  </div>

  <!-- ===================================================================== -->
  <!-- 畫面一之五：考前全螢幕閃卡預習（開注音、聽發音、記國字長相）                 -->
  <!-- ===================================================================== -->
  <section id="view-preview" aria-label="考前閃卡預習" class="hidden flex flex-col justify-between px-4 sm:px-8 py-4 sm:py-6">
    <!-- 頂部高對比大圖示進度與跳過鈕 -->
    <div class="max-w-3xl w-full mx-auto flex items-center gap-3 shrink-0">
      <button id="btn-preview-exit" type="button" title="離開預習" aria-label="離開預習"
        class="w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] flex items-center justify-center text-lg font-black text-[var(--foreground)] transition cursor-pointer shadow-sm shrink-0">
        ✕
      </button>
      <div class="flex-1 flex items-center gap-3 min-w-0">
        <span class="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] text-sm font-black shrink-0 shadow-xs">🃏 預習</span>
        <div class="flex-1 h-4 rounded-full bg-[var(--card)] overflow-hidden border-2 border-[var(--border)] shadow-inner">
          <div id="preview-progress-bar" class="h-full bg-[var(--primary)] transition-all duration-300 rounded-full" style="width: 0%"></div>
        </div>
        <span id="preview-counter" class="text-sm sm:text-base font-black tabular-nums shrink-0">1 / 10</span>
      </div>
      <button id="btn-preview-skip" type="button"
        class="min-h-[48px] px-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-sm sm:text-base font-black transition cursor-pointer shrink-0 shadow-sm flex items-center gap-1.5">
        <span class="text-xl leading-none">⏭️</span>
        <span>跳過</span>
      </button>
    </div>

    <!-- 中央大閃卡舞台 -->
    <div class="max-w-xl w-full mx-auto flex-1 flex flex-col items-center justify-center py-3">
      <div id="preview-card" title="點擊聽發音"
        class="hc-surface w-full rounded-3xl border-2 border-[var(--border)] bg-[var(--card)] p-5 sm:p-7 flex flex-col items-center gap-4 cursor-pointer transition hover:border-[var(--primary)]">
        <div class="w-full flex flex-wrap items-center justify-between gap-2 text-sm font-bold">
          <span id="preview-code" class="font-mono font-black text-[var(--foreground)]/75 text-base">#025</span>
          <span class="px-3 py-1 rounded-xl bg-[var(--secondary)] border-2 border-[var(--border)] text-xs sm:text-sm font-extrabold text-[var(--primary)]">
            🔊 預習聽發音・考試隱藏語音鈕
          </span>
        </div>

        <div class="flex items-center justify-center py-1">
          <img id="preview-img" src="" alt="" class="poke-img anim-float w-36 h-36 sm:w-44 sm:h-44 object-contain" />
        </div>

        <div id="preview-word" class="flex items-center justify-center flex-wrap py-1"></div>

        <button id="btn-preview-speak" type="button"
          class="min-h-[64px] min-w-[180px] px-6 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-base sm:text-lg font-black transition cursor-pointer flex items-center justify-center gap-2.5 shadow-sm">
          <span class="text-2xl leading-none">🔊</span>
          <span>再聽一次</span>
        </button>
      </div>
    </div>

    <!-- 底部對稱大按鈕（>=64px，左右手都好按） -->
    <div class="max-w-xl w-full mx-auto grid grid-cols-2 gap-4 shrink-0 pb-1">
      <button id="btn-preview-prev" type="button"
        class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] disabled:opacity-40 disabled:cursor-not-allowed text-base sm:text-lg font-black transition cursor-pointer flex items-center justify-center gap-2 shadow-sm">
        <span class="text-2xl leading-none">⬅️</span>
        <span>上一張</span>
      </button>
      <button id="btn-preview-next" type="button"
        class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base sm:text-lg font-black transition cursor-pointer flex items-center justify-center gap-2 shadow-md">
        <span>下一張 ➡️</span>
      </button>
    </div>
  </section>

  <!-- ===================================================================== -->
  <!-- 畫面二：真・全螢幕沈浸式答題舞台（100vw × 100dvh 零雜訊覆蓋層）            -->
  <!-- ===================================================================== -->
  <main id="view-game" class="hidden flex flex-col justify-between px-3 sm:px-8 py-3 sm:py-5">
    <!-- 懸浮高對比大圖示頂部 HUD -->
    <div class="max-w-4xl w-full mx-auto flex items-center gap-3 shrink-0">
      <!-- 左：離開 + 難度徽章 -->
      <div class="flex items-center gap-2 shrink-0">
        <button id="btn-back-setup" type="button" title="離開答題" aria-label="離開答題"
          class="w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] flex items-center justify-center text-lg font-black text-[var(--foreground)] transition cursor-pointer shadow-sm">
          ✕
        </button>
        <span id="game-tier-badge" class="hidden sm:inline-flex items-center gap-1 px-3.5 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] text-sm font-black shadow-sm"></span>
      </div>

      <!-- 中：挑戰寬進度條 或 自由練習題號 -->
      <div class="flex-1 min-w-0 flex items-center gap-3">
        <div id="challenge-progress-wrap" class="hidden flex-1 flex items-center gap-2.5 min-w-0">
          <span id="challenge-mode-tag" class="hidden px-2.5 py-1 rounded-xl bg-[var(--error)] text-white text-xs sm:text-sm font-black shrink-0">重考</span>
          <div class="flex-1 h-4 rounded-full bg-[var(--card)] overflow-hidden border-2 border-[var(--border)] shadow-inner">
            <div id="challenge-progress-bar" class="h-full bg-[var(--primary)] transition-all duration-300 rounded-full" style="width: 0%"></div>
          </div>
          <span id="challenge-counter" class="text-sm sm:text-base font-black tabular-nums shrink-0">1 / 10</span>
        </div>

        <div id="free-hud-wrap" class="flex-1 flex items-center justify-center gap-2 min-w-0">
          <span id="round-badge" class="text-sm sm:text-base font-black tabular-nums">第 1 題</span>
          <span class="text-[var(--foreground)]/50">·</span>
          <span id="rule-pill" class="text-sm sm:text-base font-extrabold text-[var(--primary)] truncate">本題皆為 3 個字</span>
        </div>
      </div>

      <!-- 右：大圖示控制（注音／聲音／全螢幕／星星） -->
      <div class="flex items-center gap-2 shrink-0">
        <button id="btn-game-zhuyin" type="button" title="切換注音" aria-label="切換注音"
          class="w-12 h-12 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 flex items-center justify-center text-base font-black transition cursor-pointer shadow-sm">
          注
        </button>
        <button id="btn-game-sound" type="button" title="切換聲音" aria-label="切換聲音"
          class="w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] flex items-center justify-center text-xl transition cursor-pointer shadow-sm">
          🔊
        </button>
        <button id="btn-game-fullscreen" type="button" title="切換瀏覽器全螢幕" aria-label="切換瀏覽器全螢幕"
          class="hidden sm:flex w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] items-center justify-center text-lg font-black transition cursor-pointer shadow-sm">
          ⛶
        </button>
        <div class="hidden md:flex items-center gap-1.5 px-3.5 h-12 rounded-2xl bg-[var(--card)] border-2 border-[var(--border)] text-sm font-black tabular-nums shadow-sm" title="已收集精靈球數">
          <svg viewBox="0 0 40 40" class="w-5 h-5 shrink-0" aria-hidden="true">
            <circle cx="20" cy="20" r="17" fill="#ef4444" stroke="#1f2937" stroke-width="2.6"/>
            <path d="M3 20 A17 17 0 0 0 37 20 Z" fill="#ffffff" stroke="#1f2937" stroke-width="2.6"/>
            <line x1="3" y1="20" x2="37" y2="20" stroke="#1f2937" stroke-width="3.2"/>
            <circle cx="20" cy="20" r="5.6" fill="#ffffff" stroke="#1f2937" stroke-width="2.6"/>
            <circle cx="20" cy="20" r="2.2" fill="#e5e7eb"/>
          </svg>
          <span id="game-star-count">0</span>
        </div>
      </div>
    </div>

    <!-- 中央全螢幕置中配對舞台 -->
    <div id="game-stage" class="relative max-w-4xl w-full mx-auto flex-1 flex flex-col justify-center py-4 sm:py-6">
      <svg id="lines-svg" class="absolute inset-0 w-full h-full pointer-events-none z-10 overflow-visible"></svg>
      <div class="grid grid-cols-2 gap-6 sm:gap-16 md:gap-28 items-center relative z-20">
        <div id="left-column" class="flex flex-col gap-4 sm:gap-5 justify-center"></div>
        <div id="right-column" class="flex flex-col gap-4 sm:gap-5 justify-center"></div>
      </div>
    </div>

    <!-- 底部預留高度的懸浮過關鼓勵條（不擠壓配對卡片位置） -->
    <div class="max-w-4xl w-full mx-auto min-h-[92px] flex items-end justify-center shrink-0 pb-1">
      <div id="round-clear-bar" class="hidden w-full rounded-2xl bg-[var(--card)] border-2 border-[var(--success)] p-4 shadow-lg space-y-2.5 animate-pop">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="flex items-center gap-3">
            <span class="text-3xl" aria-hidden="true">🎉</span>
            <div>
              <div id="clear-title" class="text-base sm:text-lg font-black">太棒了！全部連對了！</div>
              <div id="clear-subtitle" class="text-sm font-semibold text-[var(--foreground)]/80"></div>
            </div>
          </div>
          <div class="flex items-center gap-2">
            <button id="btn-pause-auto" type="button"
              class="hidden min-h-[48px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm font-black transition cursor-pointer flex items-center gap-1.5">
              <span class="text-lg leading-none">⏸️</span>
              <span>暫停</span>
            </button>
            <button id="btn-next-round" type="button"
              class="min-h-[48px] px-5 py-2.5 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base font-black transition cursor-pointer shadow-sm">
              下一題 ➡️
            </button>
          </div>
        </div>
        <div id="auto-countdown-wrap" class="hidden space-y-1">
          <div class="text-sm font-bold text-[var(--foreground)]/80" id="auto-countdown-text">2 秒後自動跳下一題...</div>
          <div class="w-full h-2 rounded-full bg-[var(--secondary)] overflow-hidden">
            <div id="auto-countdown-fill" class="h-full bg-[var(--primary)]" style="width: 100%"></div>
          </div>
        </div>
      </div>
    </div>
  </main>

  <!-- 寶可夢國字圖鑑複習彈窗（關都＋城都＋豐緣＋帕底亞 506） -->
  <div id="dex-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-2 sm:p-5 bg-black/60" role="dialog" aria-modal="true" aria-label="寶可夢國字圖鑑">
    <div class="bg-[var(--card)] border-2 border-[var(--border)] rounded-2xl w-full max-w-5xl h-[92dvh] max-h-[92dvh] flex flex-col shadow-xl overflow-hidden">
      <!-- 單行精簡頂部標題列（不佔版面、不遮擋寶可夢） -->
      <div class="shrink-0 px-4 py-3 border-b-2 border-[var(--border)] flex items-center justify-between gap-2 bg-[var(--card)]">
        <div class="min-w-0">
          <h2 class="text-base sm:text-lg font-black truncate">📖 寶可夢國字圖鑑</h2>
          <p id="dex-summary" class="text-xs sm:text-sm font-semibold text-[var(--foreground)]/75 truncate">已收服 0 / 506 隻</p>
        </div>
        <button id="btn-close-dex" type="button"
          class="shrink-0 min-h-[48px] px-4 py-2 rounded-xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black cursor-pointer">
          ✕ 關閉
        </button>
      </div>

      <!-- 單一可捲動主區域：篩選列隨捲動收起，最大化寶可夢瀏覽空間 -->
      <div id="dex-scroll-body" class="flex-1 min-h-0 overflow-y-auto overscroll-contain p-3 sm:p-4 space-y-3 bg-[var(--background)]">
        <!-- 地區切換（單行橫向滑動，不折行佔高） -->
        <div id="dex-region-tabs" class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-0.5">
          <button type="button" data-dex-region="all" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] cursor-pointer">🌏 全部 (506)</button>
          <button type="button" data-dex-region="kanto" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🌿 關都 (151)</button>
          <button type="button" data-dex-region="johto" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🌙 城都 (100)</button>
          <button type="button" data-dex-region="hoenn" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🌊 豐緣 (135)</button>
          <button type="button" data-dex-region="paldea" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🍇 帕底亞 (120)</button>
        </div>

        <!-- 搜尋與字數篩選 -->
        <div class="flex flex-wrap items-center gap-2">
          <input id="dex-search" type="search" placeholder="搜尋編號或國字（例：025、175、龍）"
            class="flex-1 min-w-[160px] px-3.5 py-2 rounded-xl border-2 border-[var(--border)] bg-[var(--card)] text-sm font-bold text-[var(--foreground)] placeholder:text-[var(--placeholder)] focus:outline-none focus:border-[var(--primary)]" />
          <div id="dex-filters" class="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
            <button type="button" data-dex-len="all" class="dex-filter-btn px-3 py-1.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] cursor-pointer shrink-0">全部</button>
            <button type="button" data-dex-len="2" class="dex-filter-btn px-3 py-1.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">2字</button>
            <button type="button" data-dex-len="3" class="dex-filter-btn px-3 py-1.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">3字</button>
            <button type="button" data-dex-len="4" class="dex-filter-btn px-3 py-1.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">4字</button>
            <button type="button" data-dex-len="5" class="dex-filter-btn px-3 py-1.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">5字</button>
          </div>
        </div>

        <!-- 三種圖鑑狀態篩選（沒看過 / 看過未捕獲 / 已捕獲） -->
        <div id="dex-status-filters" class="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
          <button type="button" data-dex-status-filter="all" class="dex-status-btn shrink-0 px-3 py-1.5 rounded-xl text-xs sm:text-sm font-black border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] cursor-pointer">📋 全部狀態</button>
          <button type="button" data-dex-status-filter="caught" class="dex-status-btn shrink-0 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs sm:text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer"><svg viewBox="0 0 24 24" class="w-4 h-4 shrink-0" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#ffffff" stroke="#1f2937" stroke-width="2"/><path d="M2 12 A10 10 0 0 1 22 12 Z" fill="#ef4444" stroke="#1f2937" stroke-width="2"/><line x1="2" y1="12" x2="22" y2="12" stroke="#1f2937" stroke-width="2.2"/><circle cx="12" cy="12" r="3.2" fill="#ffffff" stroke="#1f2937" stroke-width="2"/></svg><span>已捕獲</span></button>
          <button type="button" data-dex-status-filter="seen" class="dex-status-btn shrink-0 px-3 py-1.5 rounded-xl text-xs sm:text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">👀 看過未捕獲</button>
          <button type="button" data-dex-status-filter="unseen" class="dex-status-btn shrink-0 px-3 py-1.5 rounded-xl text-xs sm:text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🔒 從沒看過</button>
        </div>

        <!-- 寶可夢卡片網格（分批渲染，避免一次載入 506 張大圖造成行動裝置異常） -->
        <div id="dex-grid" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3 pt-1"></div>

        <!-- 分批載入更多按鈕 -->
        <div id="dex-load-more-wrap" class="hidden pt-2 pb-4 flex justify-center">
          <button id="btn-dex-load-more" type="button"
            class="min-h-[64px] px-6 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base font-black cursor-pointer shadow-sm">
            ⬇️ 載入更多寶可夢
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- 家長鎖（Parental Gate）：防止小朋友誤關聲音或進入進階設定 -->
  <div id="parental-gate-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-4 bg-black/65">
    <div class="bg-[var(--card)] border-2 border-[var(--border)] rounded-3xl w-full max-w-md p-6 shadow-2xl space-y-5 animate-pop text-center">
      <div class="space-y-1.5">
        <div class="text-4xl" aria-hidden="true">🔒</div>
        <h2 class="text-xl font-black">家長驗證</h2>
        <p id="parental-gate-reason" class="text-sm font-semibold text-[var(--foreground)]/80">請大人回答以下算數題以繼續</p>
      </div>
      <div id="parental-gate-question" class="text-3xl font-black py-3 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)] tabular-nums">
        4 + 5 = ?
      </div>
      <div id="parental-gate-choices" class="grid grid-cols-3 gap-3"></div>
      <p id="parental-gate-feedback" class="text-sm font-bold text-[var(--error)] min-h-[20px]"></p>
      <div class="flex justify-center">
        <button id="btn-parental-cancel" type="button"
          class="min-h-[52px] px-6 py-2.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-base font-black cursor-pointer">
          ✕ 取消
        </button>
      </div>
    </div>
  </div>

  <!-- 答錯時的錯誤選項寶可夢介紹卡（閃卡教學風格；提示句僅語音不顯示正解） -->
  <div id="wrong-card-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-4 bg-black/65" role="dialog" aria-modal="true" aria-label="寶可夢介紹卡">
    <div id="wrong-card-box"
      class="hc-surface bg-[var(--card)] border-2 border-[var(--border)] rounded-3xl w-full max-w-lg p-5 sm:p-7 shadow-2xl flex flex-col items-center gap-4 animate-pop text-center">
      <div class="w-full flex items-center justify-between gap-2 text-sm font-bold">
        <span id="wrong-card-code" class="font-mono font-black text-[var(--foreground)]/75 text-base">#025・關都</span>
        <span class="px-3 py-1 rounded-xl bg-[var(--secondary)] border-2 border-[var(--border)] text-xs sm:text-sm font-extrabold text-[var(--primary)]">
          💡 認識一下我！
        </span>
      </div>

      <button id="btn-wrong-card-art" type="button" title="點擊聽發音"
        class="min-h-[64px] min-w-[64px] p-2 rounded-3xl hover:scale-[1.03] transition cursor-pointer flex items-center justify-center">
        <img id="wrong-card-img" src="" alt="" class="poke-img anim-float w-36 h-36 sm:w-44 sm:h-44 object-contain" />
      </button>

      <div id="wrong-card-word" class="flex items-center justify-center flex-wrap py-1"></div>

      <div class="w-full grid grid-cols-2 gap-3 pt-1">
        <button id="btn-wrong-card-speak" type="button"
          class="min-h-[64px] px-4 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-base sm:text-lg font-black transition cursor-pointer flex items-center justify-center gap-2 shadow-sm">
          <span class="text-2xl leading-none">🔊</span>
          <span>再聽一次</span>
        </button>
        <button id="btn-wrong-card-close" type="button"
          class="min-h-[64px] px-4 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base sm:text-lg font-black transition cursor-pointer flex items-center justify-center gap-2 shadow-md">
          <span class="text-2xl leading-none">👌</span>
          <span>我知道了</span>
        </button>
      </div>
    </div>
  </div>

  <!-- 訓練家個人檔案彈窗（精靈球統計、答題情況、最常搞錯的字、切換訓練家） -->
  <div id="trainer-profile-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-2 sm:p-5 bg-black/65" role="dialog" aria-modal="true" aria-label="訓練家個人檔案">
    <div class="bg-[var(--card)] border-2 border-[var(--border)] rounded-3xl w-full max-w-3xl max-h-[92dvh] flex flex-col shadow-2xl overflow-hidden">
      <!-- 頂部訓練家身份列 -->
      <div class="shrink-0 px-4 sm:px-6 py-4 border-b-2 border-[var(--border)] flex flex-wrap items-center justify-between gap-3 bg-[var(--card)]">
        <div class="flex items-center gap-3 min-w-0">
          <div id="profile-avatar" class="w-14 h-14 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)] overflow-hidden flex items-center justify-center shrink-0"></div>
          <div class="min-w-0">
            <h2 id="profile-name" class="text-xl sm:text-2xl font-black truncate">訓練家</h2>
            <p id="profile-subtitle" class="text-xs sm:text-sm font-bold text-[var(--foreground)]/70">訓練家 ID：#0001</p>
          </div>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button id="btn-switch-trainer" type="button"
            class="min-h-[48px] px-4 py-2 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm sm:text-base font-black cursor-pointer transition flex items-center gap-1.5">
            <span>🔄</span>
            <span>切換訓練家</span>
          </button>
          <button id="btn-close-profile" type="button"
            class="min-h-[48px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black cursor-pointer transition">
            ✕ 關閉
          </button>
        </div>
      </div>

      <!-- 個人檔案內容（可捲動） -->
      <div id="profile-body" class="flex-1 min-h-0 overflow-y-auto overscroll-contain p-4 sm:p-6 space-y-5 bg-[var(--background)]"></div>
    </div>
  </div>

  <!-- ===================================================================== -->
  <!-- 畫面四：🧪 實驗功能・全螢幕寶可夢回合制戰鬥認字舞台                        -->
  <!-- ===================================================================== -->
  <section id="view-battle-lab" aria-label="寶可夢回合制戰鬥認字舞台" class="hidden flex flex-col justify-between px-3 sm:px-6 py-3 sm:py-4">
    <!-- 頂部極簡戰鬥 HUD -->
    <div class="max-w-4xl w-full mx-auto flex items-center gap-2.5 shrink-0">
      <button id="btn-lab-exit" type="button" title="離開戰鬥" aria-label="離開戰鬥"
        class="w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] flex items-center justify-center text-lg font-black transition cursor-pointer shadow-sm shrink-0">
        ✕
      </button>
      <div class="flex-1 min-w-0 flex items-center gap-2.5">
        <span id="lab-mode-badge" class="px-3 py-1.5 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] text-xs sm:text-sm font-black shrink-0 shadow-xs">⚡ 招式四選一</span>
        <div class="flex-1 h-4 rounded-full bg-[var(--card)] overflow-hidden border-2 border-[var(--border)] shadow-inner">
          <div id="lab-progress-bar" class="h-full bg-[var(--primary)] transition-all duration-300 rounded-full" style="width: 0%"></div>
        </div>
        <span id="lab-counter" class="text-sm sm:text-base font-black tabular-nums shrink-0">1 / 6</span>
      </div>
      <div class="flex items-center gap-1.5 shrink-0">
        <button id="btn-lab-zhuyin" type="button" title="切換注音" aria-label="切換注音"
          class="w-12 h-12 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 flex items-center justify-center text-base font-black transition cursor-pointer shadow-sm">
          注
        </button>
        <button id="btn-lab-sound" type="button" title="切換聲音" aria-label="切換聲音"
          class="w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] flex items-center justify-center text-xl transition cursor-pointer shadow-sm">
          🔊
        </button>
      </div>
    </div>

    <!-- 中央對戰舞台（上：對戰場景與血條，下：互動指令區） -->
    <div class="max-w-4xl w-full mx-auto flex-1 flex flex-col justify-between gap-3 py-2.5 min-h-0">
      <!-- 道館徽章列（僅道館模式顯示） -->
      <div id="lab-gym-badges" class="hidden flex items-center justify-center gap-2 shrink-0"></div>

      <!-- 經典寶可夢對戰場景框 -->
      <div id="lab-arena-box" class="hc-surface flex-1 min-h-[210px] rounded-3xl border-2 border-[var(--border)] bg-[var(--card)] p-4 sm:p-5 flex flex-col justify-between relative overflow-hidden">
        <!-- 敵方區塊（右上） -->
        <div id="lab-enemy-zone" class="flex items-center justify-between gap-3"></div>

        <!-- 中央戰鬥訊息條 -->
        <div id="lab-banner" class="my-1.5 px-4 py-2 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)] text-center text-sm sm:text-base font-black transition-all">
          準備出招！
        </div>

        <!-- 我方區塊（左下） -->
        <div id="lab-player-zone" class="flex items-center justify-between gap-3"></div>
      </div>

      <!-- 下方指令互動區（依 10 種模式動態渲染 >=64px 大按鈕） -->
      <div id="lab-controls" class="shrink-0 space-y-2.5"></div>
    </div>
  </section>

  <script>
    const APP_FLAVOR = "__APP_FLAVOR__"; // 'prod'（正式版） | 'dev'（實驗版）
    const IS_DEV_FLAVOR = (APP_FLAVOR === 'dev');

    // =========================================================================
    // 1. 初代 001-151 寶可夢資料
    // =========================================================================
    const RAW_POKEMON = __POKEMON_JSON__;

    const COLOR_TINTS = {
      red: 'rgba(239, 68, 68, 0.14)',
      blue: 'rgba(56, 189, 248, 0.15)',
      yellow: 'rgba(250, 204, 21, 0.16)',
      green: 'rgba(34, 197, 94, 0.14)',
      purple: 'rgba(168, 85, 247, 0.15)',
      pink: 'rgba(244, 114, 182, 0.15)',
      brown: 'rgba(180, 83, 9, 0.14)',
      white: 'rgba(148, 163, 184, 0.14)',
      gray: 'rgba(100, 116, 139, 0.14)',
      black: 'rgba(71, 85, 105, 0.15)'
    };

    const TONE_SET = new Set(['ˊ', 'ˇ', 'ˋ', '˙']);

    const POKEMON_LIST = RAW_POKEMON.map(([num, name, zyStr, color, img]) => {
      const syllables = zyStr.split(' ');
      const chars = Array.from(name).map((ch, idx) => {
        const syl = syllables[idx] || '';
        let tone = '';
        const syms = [];
        for (const c of syl) {
          if (TONE_SET.has(c)) tone = c;
          else syms.push(c);
        }
        return { ch, syms, tone };
      });
      return {
        id: String(num),
        num,
        region: num <= 151 ? 'kanto' : (num <= 251 ? 'johto' : (num <= 386 ? 'hoenn' : 'paldea')),
        code: '#' + String(num).padStart(3, '0'),
        name,
        len: name.length,
        chars,
        color: color || 'gray',
        bgTint: COLOR_TINTS[color] || COLOR_TINTS.gray,
        img
      };
    });

    const POKEMON_BY_ID = new Map(POKEMON_LIST.map(p => [p.id, p]));

    const REGIONS = [
      { id: 'kanto',  icon: '🌿', mascotIds: ['25'],           name: '關都地區', shortName: '關都', count: 151, range: '#001–#151' },
      { id: 'johto',  icon: '🌙', mascotIds: ['250', '249'],   name: '城都地區', shortName: '城都', count: 100, range: '#152–#251' },
      { id: 'hoenn',  icon: '🌊', mascotIds: ['384'],          name: '豐緣地區', shortName: '豐緣', count: 135, range: '#252–#386' },
      { id: 'paldea', icon: '🍇', mascotIds: ['1007', '1008'], name: '帕底亞地區', shortName: '帕底亞', count: 120, range: '#906–#1025' },
      { id: 'all',    icon: '🌏', mascotIds: [],               name: '全部地區', shortName: '全地區', count: 506, range: '#001–#1025' }
    ];

    function buildRegionIndex(regionId) {
      const pool = regionId === 'all' ? POKEMON_LIST : POKEMON_LIST.filter(p => p.region === regionId);
      const byLen = new Map();
      for (const p of pool) {
        if (!byLen.has(p.len)) byLen.set(p.len, []);
        byLen.get(p.len).push(p);
      }
      const similar = [];
      for (const len of [2, 3, 4]) {
        const list = byLen.get(len) || [];
        const charMap = new Map();
        for (const p of list) {
          for (const ch of new Set(Array.from(p.name))) {
            if (!charMap.has(ch)) charMap.set(ch, []);
            charMap.get(ch).push(p);
          }
        }
        for (const [ch, members] of charMap.entries()) {
          if (members.length >= 2) similar.push({ len, sharedChar: ch, members });
        }
      }
      return { pool, byLen, similar };
    }

    const REGION_INDEX = {
      kanto: buildRegionIndex('kanto'),
      johto: buildRegionIndex('johto'),
      hoenn: buildRegionIndex('hoenn'),
      paldea: buildRegionIndex('paldea'),
      all: buildRegionIndex('all')
    };

    // =========================================================================
    // 2. 各地區四大寶可夢快速開玩難度
    // =========================================================================
    const BASE_TIER_SPECS = [
      {
        difficultyIndex: 1, // 1對2
        lengthModeId: 'mix',
        questionCount: 10,
        autoAdvanceMs: 2000,
        stars: '★☆☆☆',
        badgeStyle: 'background:#16a34a;color:#ffffff;',
        cardBg: 'radial-gradient(circle at 85% 25%, rgba(34, 197, 94, 0.22), transparent 65%)',
        arenaBg: 'radial-gradient(ellipse at 50% 0%, rgba(34, 197, 94, 0.14), transparent 62%)',
        spec: '1對2 ・ 10 題 ・ 輕鬆入門',
        desc: '1 隻寶可夢二選一，適合初學認字的小朋友輕鬆上手！'
      },
      {
        difficultyIndex: 2, // 1對3
        lengthModeId: 'same',
        questionCount: 10,
        autoAdvanceMs: 2000,
        stars: '★★☆☆',
        badgeStyle: 'background:#0284c7;color:#ffffff;',
        cardBg: 'radial-gradient(circle at 85% 25%, rgba(14, 165, 233, 0.22), transparent 65%)',
        arenaBg: 'radial-gradient(ellipse at 50% 0%, rgba(14, 165, 233, 0.14), transparent 62%)',
        spec: '1對3 ・ 10 題 ・ 同字數選項',
        desc: '三個選項字數完全相同，不能用數的猜答案，穩紮穩打！'
      },
      {
        difficultyIndex: 4, // 2對3
        lengthModeId: 'same',
        questionCount: 10,
        autoAdvanceMs: 2000,
        stars: '★★★☆',
        badgeStyle: 'background:#ea580c;color:#ffffff;',
        cardBg: 'radial-gradient(circle at 85% 25%, rgba(249, 115, 22, 0.24), transparent 65%)',
        arenaBg: 'radial-gradient(ellipse at 50% 0%, rgba(249, 115, 22, 0.15), transparent 62%)',
        spec: '2對3 ・ 10 題 ・ 同字數含干擾',
        desc: '一次連 2 隻寶可夢，再加 1 個同字數干擾項，熱血升級！'
      },
      {
        difficultyIndex: 5, // 3對3
        lengthModeId: 'similar',
        questionCount: 10,
        autoAdvanceMs: 2000,
        stars: '★★★★',
        badgeStyle: 'background:#7c3aed;color:#ffffff;',
        cardBg: 'radial-gradient(circle at 85% 25%, rgba(168, 85, 247, 0.25), transparent 65%)',
        arenaBg: 'radial-gradient(ellipse at 50% 0%, rgba(168, 85, 247, 0.16), transparent 62%)',
        spec: '3對3 ・ 10 題 ・ 同字又撞字',
        desc: '3 組同字數又含相同國字的終極考驗，挑戰傳說大師球！'
      }
    ];

    const TIER_THEMES = {
      kanto: [
        { id: 'kanto-1', name: '綠毛蟲級', subtitle: '關都・新手森林', pokemonIds: ['10'] },
        { id: 'kanto-2', name: '大比鳥級', subtitle: '關都・進階飛行', pokemonIds: ['18'] },
        { id: 'kanto-3', name: '噴火龍級', subtitle: '關都・烈焰雙配對', pokemonIds: ['6'] },
        { id: 'kanto-4', name: '超夢／夢幻級', subtitle: '關都・傳說撞字魔王', pokemonIds: ['150', '151'] }
      ],
      johto: [
        { id: 'johto-1', name: '波克比級', subtitle: '城都・新手冒險', pokemonIds: ['175'] },
        { id: 'johto-2', name: '叉字蝠級', subtitle: '城都・進階疾風', pokemonIds: ['169'] },
        { id: 'johto-3', name: '火爆獸級', subtitle: '城都・烈焰雙配對', pokemonIds: ['157'] },
        { id: 'johto-4', name: '洛奇亞／鳳王級', subtitle: '城都・傳說撞字魔王', pokemonIds: ['249', '250'] }
      ],
      hoenn: [
        { id: 'hoenn-1', name: '木守宮級', subtitle: '豐緣・新手冒險', pokemonIds: ['252'] },
        { id: 'hoenn-2', name: '大王燕級', subtitle: '豐緣・進階疾風', pokemonIds: ['277'] },
        { id: 'hoenn-3', name: '火焰雞級', subtitle: '豐緣・烈焰雙配對', pokemonIds: ['257'] },
        { id: 'hoenn-4', name: '烈空坐／固拉多級', subtitle: '豐緣・傳說撞字魔王', pokemonIds: ['384', '383'] }
      ],
      paldea: [
        { id: 'paldea-1', name: '布撥級', subtitle: '帕底亞・新手冒險', pokemonIds: ['921'] },
        { id: 'paldea-2', name: '土王級', subtitle: '帕底亞・進階挑戰', pokemonIds: ['980'] },
        { id: 'paldea-3', name: '蒼炎刃鬼級', subtitle: '帕底亞・烈焰雙配對', pokemonIds: ['937'] },
        { id: 'paldea-4', name: '故勒頓／密勒頓級', subtitle: '帕底亞・傳說撞字魔王', pokemonIds: ['1007', '1008'] }
      ],
      all: [
        { id: 'all-1', name: '綠毛蟲／新葉喵級', subtitle: '全地區・新手冒險', pokemonIds: ['10', '906'] },
        { id: 'all-2', name: '大比鳥／大王燕級', subtitle: '全地區・進階飛行', pokemonIds: ['18', '277'] },
        { id: 'all-3', name: '噴火龍／紅蓮鎧騎級', subtitle: '全地區・烈焰雙配對', pokemonIds: ['6', '936'] },
        { id: 'all-4', name: '超夢／密勒頓級', subtitle: '全地區・雙傳說魔王', pokemonIds: ['150', '1008'] }
      ]
    };

    function getQuickTiers(regionId) {
      const themes = TIER_THEMES[regionId] || TIER_THEMES.kanto;
      return themes.map((t, idx) => ({ ...BASE_TIER_SPECS[idx], ...t }));
    }

    // =========================================================================
    // 3. 四級精靈球評等
    // =========================================================================
    const BALL_RANKS = [
      {
        id: 'masterball',
        tierElId: 'tier-masterball',
        minScore: 95,
        name: '大師球',
        badgeStyle: 'background:#7c3aed;color:#ffffff;',
        message: '太神啦！你已經是真正的「寶可夢國字大師」了！',
        svg: `
          <svg viewBox="0 0 100 100" class="w-full h-full drop-shadow-md">
            <circle cx="50" cy="50" r="44" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <path d="M6 50 A44 44 0 0 1 94 50 Z" fill="#7c3aed" stroke="#1f2937" stroke-width="5"/>
            <ellipse cx="24" cy="30" rx="11" ry="8" transform="rotate(-32 24 30)" fill="#ec4899" stroke="#1f2937" stroke-width="3"/>
            <ellipse cx="76" cy="30" rx="11" ry="8" transform="rotate(32 76 30)" fill="#ec4899" stroke="#1f2937" stroke-width="3"/>
            <path d="M39 38 L42 20 L50 30 L58 20 L61 38" fill="none" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
            <line x1="6" y1="50" x2="94" y2="50" stroke="#1f2937" stroke-width="7"/>
            <circle cx="50" cy="50" r="13" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <circle cx="50" cy="50" r="5.5" fill="#e9d5ff" stroke="#7c3aed" stroke-width="2"/>
          </svg>`
      },
      {
        id: 'ultraball',
        tierElId: 'tier-ultraball',
        minScore: 80,
        name: '高級球',
        badgeStyle: 'background:#eab308;color:#111827;',
        message: '超厲害的！答對率很高，再練習一下就能拿到大師球喔！',
        svg: `
          <svg viewBox="0 0 100 100" class="w-full h-full drop-shadow-md">
            <circle cx="50" cy="50" r="44" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <path d="M6 50 A44 44 0 0 1 94 50 Z" fill="#374151" stroke="#1f2937" stroke-width="5"/>
            <path d="M22 17 L22 46 L33 46 L33 27 L67 27 L67 46 L78 46 L78 17 A44 44 0 0 0 22 17 Z" fill="#facc15"/>
            <circle cx="50" cy="50" r="44" fill="none" stroke="#1f2937" stroke-width="5"/>
            <line x1="6" y1="50" x2="94" y2="50" stroke="#1f2937" stroke-width="7"/>
            <circle cx="50" cy="50" r="13" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <circle cx="50" cy="50" r="5.5" fill="#fef08a"/>
          </svg>`
      },
      {
        id: 'greatball',
        tierElId: 'tier-greatball',
        minScore: 60,
        name: '超級球',
        badgeStyle: 'background:#2563eb;color:#ffffff;',
        message: '表現很棒喔！把答錯的字卡複習一下再重考，馬上就能升級！',
        svg: `
          <svg viewBox="0 0 100 100" class="w-full h-full drop-shadow-md">
            <circle cx="50" cy="50" r="44" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <path d="M6 50 A44 44 0 0 1 94 50 Z" fill="#2563eb" stroke="#1f2937" stroke-width="5"/>
            <polygon points="16,32 34,20 39,29 22,40" fill="#ef4444" stroke="#1f2937" stroke-width="2.5" stroke-linejoin="round"/>
            <polygon points="84,32 66,20 61,29 78,40" fill="#ef4444" stroke="#1f2937" stroke-width="2.5" stroke-linejoin="round"/>
            <line x1="6" y1="50" x2="94" y2="50" stroke="#1f2937" stroke-width="7"/>
            <circle cx="50" cy="50" r="13" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <circle cx="50" cy="50" r="5.5" fill="#dbeafe"/>
          </svg>`
      },
      {
        id: 'pokeball',
        tierElId: 'tier-pokeball',
        minScore: 0,
        name: '精靈球',
        badgeStyle: 'background:#ef4444;color:#ffffff;',
        message: '很棒的開始！點下方答錯字卡聽發音，再按「錯誤重考」挑戰一次吧！',
        svg: `
          <svg viewBox="0 0 100 100" class="w-full h-full drop-shadow-md">
            <circle cx="50" cy="50" r="44" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <path d="M6 50 A44 44 0 0 1 94 50 Z" fill="#ef4444" stroke="#1f2937" stroke-width="5"/>
            <line x1="6" y1="50" x2="94" y2="50" stroke="#1f2937" stroke-width="7"/>
            <circle cx="50" cy="50" r="13" fill="#ffffff" stroke="#1f2937" stroke-width="5"/>
            <circle cx="50" cy="50" r="5.5" fill="#f3f4f6"/>
          </svg>`
      }
    ];

    const getRankForScore = score => BALL_RANKS.find(r => score >= r.minScore) || BALL_RANKS[BALL_RANKS.length - 1];

    // 紀念球（Premier Ball）：完成全部答錯重來複習時的專屬鼓勵獎勵
    const PREMIER_BALL_META = {
      id: 'premierball',
      name: '紀念球',
      badgeStyle: 'background: linear-gradient(135deg, #f8fafc, #e2e8f0); color: #dc2626; border: 2px solid #ef4444;',
      message: '太棒了！你把所有答錯的寶可夢都重新認出來了！努力複習最值得拍拍手，送你 1 顆特別的「紀念球」喔！',
      svg: `
        <svg viewBox="0 0 120 120" class="w-full h-full drop-shadow-md">
          <circle cx="60" cy="60" r="52" fill="#ffffff" stroke="#334155" stroke-width="5"/>
          <path d="M8 60 A52 52 0 0 0 112 60 Z" fill="#f1f5f9" stroke="#334155" stroke-width="5"/>
          <line x1="8" y1="60" x2="112" y2="60" stroke="#ef4444" stroke-width="8"/>
          <circle cx="60" cy="60" r="15" fill="#ffffff" stroke="#ef4444" stroke-width="5"/>
          <circle cx="60" cy="60" r="6" fill="#fecaca"/>
          <ellipse cx="40" cy="36" rx="11" ry="6" transform="rotate(-25 40 36)" fill="#ffffff" opacity="0.9"/>
        </svg>`
    };

    // 精簡寶貝球小圖示（用於圖鑑「已捕獲」標記與統計，避免用紅點）
    const POKEBALL_BADGE_SVG = `<svg viewBox="0 0 24 24" class="w-3.5 h-3.5 inline-block align-[-2px] mr-0.5 shrink-0" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#ffffff" stroke="#1f2937" stroke-width="2"/><path d="M2 12 A10 10 0 0 1 22 12 Z" fill="#ef4444" stroke="#1f2937" stroke-width="2"/><line x1="2" y1="12" x2="22" y2="12" stroke="#1f2937" stroke-width="2.2"/><circle cx="12" cy="12" r="3.2" fill="#ffffff" stroke="#1f2937" stroke-width="2"/></svg>`;

    // 依難度關卡計算獎勵球數：第 1 關 1 顆、第 2 關 2 顆、第 3 關 3 顆、第 4 關 4 顆（避免球數通膨）
    function getChallengeRewardBallCount() {
      if (state.activeTier) {
        const tierIdx = typeof state.activeTierIndex === 'number' ? state.activeTierIndex : 0;
        return Math.max(1, Math.min(4, tierIdx + 1));
      }
      return Math.max(1, Math.min(4, Math.floor((state.difficultyIndex || 0) / 2) + 1));
    }

    // 依最終分數等級回傳「該等級與其以下所有球種」的獎勵清單（每種皆套用難度球數 1～4）
    function getChallengeRewardBreakdown(rank, countPerRank) {
      const rankIdx = BALL_RANKS.findIndex(r => r.id === rank.id);
      const eligible = rankIdx >= 0 ? BALL_RANKS.slice(rankIdx).reverse() : [BALL_RANKS[BALL_RANKS.length - 1]];
      const cnt = Math.max(1, Math.min(4, Number(countPerRank) || 1));
      return eligible.map(r => ({ id: r.id, name: r.name, count: cnt }));
    }

    // =========================================================================
    // 4. 進階自訂選項
    // =========================================================================
    const DIFFICULTIES = [
      { id: '1v1', label: '1對1', tag: '基礎', left: 1, right: 1, desc: '1 隻配 1 個名字' },
      { id: '1v2', label: '1對2', tag: '二選一', left: 1, right: 2, desc: '1 隻從 2 個名字選' },
      { id: '1v3', label: '1對3', tag: '三選一', left: 1, right: 3, desc: '1 隻從 3 個名字選' },
      { id: '2v2', label: '2對2', tag: '雙配對', left: 2, right: 2, desc: '2 隻對 2 個名字' },
      { id: '2v3', label: '2對3', tag: '含干擾', left: 2, right: 3, desc: '2 隻對 3 個名字' },
      { id: '3v3', label: '3對3', tag: '高手', left: 3, right: 3, desc: '3 隻對 3 個名字' },
      { id: '4v4', label: '4對4', tag: '大師', left: 4, right: 4, desc: '4 隻對 4 個名字' }
    ];

    const LENGTH_MODES = [
      { id: 'same', icon: '🎯', label: '同字數選項', tag: '推薦', desc: '每題所有選項字數完全相同，不能用數的猜答案' },
      { id: 'len3', icon: '3️⃣', label: '專攻三字', tag: '101隻', desc: '全出 3 個字的寶可夢（皮卡丘、傑尼龜等）' },
      { id: 'len2', icon: '2️⃣', label: '專攻二字', tag: '27隻', desc: '全出 2 個字的寶可夢（伊布、胖丁、超夢等）' },
      { id: 'len4', icon: '4️⃣', label: '專攻四字', tag: '21隻', desc: '全出 4 個字的寶可夢（妙蛙種子、拉普拉斯等）' },
      { id: 'similar', icon: '🔥', label: '同字又撞字', tag: '魔王', desc: '同字數且含相同國字（小火龍／火恐龍／噴火龍）' },
      { id: 'mix', icon: '🎲', label: '混合字數', tag: '輕鬆', desc: '所選地區全部寶可夢隨機出題，不限制字數' }
    ];

    const AUTO_DELAY_OPTIONS = [
      { ms: 1500, label: '1.5 秒' },
      { ms: 2000, label: '2 秒（推薦）' },
      { ms: 3000, label: '3 秒' },
      { ms: 0, label: '手動下一題' }
    ];

    const LINE_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6'];

    // =========================================================================
    // 5. 應用程式狀態
    // =========================================================================
    const state = {
      screen: 'home', // 'home' | 'setup' | 'preview' | 'game' | 'result'
      entrySource: 'home', // 'home' | 'setup'（離開遊戲時回到哪一頁）
      activeRegion: 'kanto', // 'kanto' | 'johto' | 'all'
      activeTier: null, // 若從四大寶可夢難度開玩，存對應 tier 物件
      previewEnabled: true, // 預設開啟：考前閃卡預習（預習聽發音 ➔ 考試關語音鈕）
      previewList: [],
      previewIndex: 0,
      setupStep: 1,
      appMode: 'challenge',
      challengeCountSetting: 10,
      difficultyIndex: 2,
      lengthModeId: 'same',
      autoAdvanceMs: 2000,
      roundNumber: 1,
      stars: 0,
      showZhuyin: true,
      soundEnabled: true,
      caughtIds: new Set(),
      recentIds: [],
      leftItems: [],
      rightItems: [],
      roundRuleLabel: '',
      matches: new Map(),
      roundErroredLeftIds: new Set(),
      selectedSide: null,
      selectedId: null,
      isDragging: false,
      dragStartSide: null,
      dragStartId: null,
      dragPointer: { x: 0, y: 0 },
      hoverTarget: null,
      roundCleared: false,
      seenIds: new Set(),
      dexRegion: 'all',
      dexFilterLen: 'all',
      dexStatus: 'all',
      dexQuery: '',
      challenge: {
        active: false,
        finished: false,
        isRetry: false,
        totalQuestions: 10,
        currentQuestion: 1,
        totalPairs: 0,
        perfectPairs: 0,
        mistakeCount: 0,
        wrongMap: new Map(),
        retryQueue: [],
        roundQueue: [],
        startTime: 0
      }
    };

    // 自動跳題計時器管理
    let autoTimerId = null;
    let autoRafId = null;

    function cancelAutoAdvance() {
      if (autoTimerId) { clearTimeout(autoTimerId); autoTimerId = null; }
      if (autoRafId) { cancelAnimationFrame(autoRafId); autoRafId = null; }
      els.autoCountdownWrap.classList.add('hidden');
      els.btnPauseAuto.classList.add('hidden');
    }

    function startAutoAdvance(isLastChallengeQuestion) {
      cancelAutoAdvance();
      if (!state.autoAdvanceMs || state.autoAdvanceMs <= 0) return;

      const duration = state.autoAdvanceMs;
      const startTs = performance.now();
      const targetText = isLastChallengeQuestion ? '前往成績單' : '跳下一題';

      els.autoCountdownWrap.classList.remove('hidden');
      els.btnPauseAuto.classList.remove('hidden');

      function tick(now) {
        const elapsed = now - startTs;
        const remain = Math.max(0, duration - elapsed);
        const pct = (remain / duration) * 100;
        const sec = Math.ceil(remain / 1000);
        els.autoCountdownFill.style.width = `${pct}%`;
        els.autoCountdownText.textContent = `${sec} 秒後自動${targetText}...`;
        if (remain > 0) autoRafId = requestAnimationFrame(tick);
      }
      autoRafId = requestAnimationFrame(tick);

      autoTimerId = setTimeout(() => {
        cancelAutoAdvance();
        proceedToNext();
      }, duration);
    }

    // =========================================================================
    // 6. 音效與語音朗讀
    // =========================================================================
    // =========================================================================
    // 音訊引擎：HTML5 <audio> 預渲染 WAV 池（相容 iOS Safari 靜音鍵與非同步播放）＋ Web Audio 備援
    // =========================================================================
    let audioCtx = null;
    function getAudioCtx() {
      if (!audioCtx) {
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (AudioContextClass) audioCtx = new AudioContextClass();
      }
      if (audioCtx && audioCtx.state === 'suspended') {
        audioCtx.resume().catch(() => {});
      }
      return audioCtx;
    }

    // 將 float32 [-1, 1] 取樣陣列編碼為 16-bit PCM WAV data URI（iOS Safari 走媒體聲道，不受側邊靜音開關影響）
    function encodeWavDataUri(samples, sampleRate = 22050) {
      const len = samples.length;
      const buf = new ArrayBuffer(44 + len * 2);
      const view = new DataView(buf);
      const writeStr = (off, s) => { for (let i = 0; i < s.length; i++) view.setUint8(off + i, s.charCodeAt(i)); };
      writeStr(0, 'RIFF');
      view.setUint32(4, 36 + len * 2, true);
      writeStr(8, 'WAVE');
      writeStr(12, 'fmt ');
      view.setUint32(16, 16, true);
      view.setUint16(20, 1, true);
      view.setUint16(22, 1, true);
      view.setUint32(24, sampleRate, true);
      view.setUint32(28, sampleRate * 2, true);
      view.setUint16(32, 2, true);
      view.setUint16(34, 16, true);
      writeStr(36, 'data');
      view.setUint32(40, len * 2, true);
      for (let i = 0; i < len; i++) {
        const s = Math.max(-1, Math.min(1, samples[i]));
        view.setInt16(44 + i * 2, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
      }
      const bytes = new Uint8Array(buf);
      let bin = '';
      for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
      return 'data:audio/wav;base64,' + btoa(bin);
    }

    // 合成清脆、圓潤的音效波形（只使用 sine / triangle，絕無刺耳蜂鳴）
    function synthWavUri(durationSec, renderFn, sampleRate = 22050) {
      const n = Math.max(1, Math.floor(durationSec * sampleRate));
      const out = new Float32Array(n);
      let phase = 0;
      for (let i = 0; i < n; i++) {
        const t = i / sampleRate;
        const { freq, amp, wave } = renderFn(t, durationSec);
        phase += (2 * Math.PI * freq) / sampleRate;
        const val = wave === 'triangle'
          ? (2 / Math.PI) * Math.asin(Math.sin(phase))
          : Math.sin(phase);
        out[i] = val * amp;
      }
      return encodeWavDataUri(out, sampleRate);
    }

    function synthMelodyWavUri(notes, sampleRate = 22050) {
      const totalSec = notes.reduce((m, n) => Math.max(m, n.off + n.dur), 0.1) + 0.04;
      const out = new Float32Array(Math.floor(totalSec * sampleRate));
      notes.forEach(({ freq, dur, off, amp = 0.55, wave = 'triangle' }) => {
        const startIdx = Math.floor(off * sampleRate);
        const len = Math.floor(dur * sampleRate);
        let phase = 0;
        for (let i = 0; i < len && startIdx + i < out.length; i++) {
          const p = i / len;
          const env = p < 0.06 ? (p / 0.06) : Math.pow(1 - p, 1.5);
          phase += (2 * Math.PI * freq) / sampleRate;
          const v = wave === 'triangle' ? (2 / Math.PI) * Math.asin(Math.sin(phase)) : Math.sin(phase);
          out[startIdx + i] += v * amp * env;
        }
      });
      return encodeWavDataUri(out, sampleRate);
    }

    // 預先建立並快取所有常用與捕獲音效的 <audio playsinline> 元素
    const SFX_BANK = {};
    let sfxBankUnlocked = false;
    function initSfxBank() {
      if (Object.keys(SFX_BANK).length > 0) return;
      const uris = {
        select: synthMelodyWavUri([{ freq: 580, dur: 0.08, off: 0, amp: 0.45 }]),
        start: synthMelodyWavUri([
          { freq: 440, dur: 0.10, off: 0, amp: 0.5 },
          { freq: 554.37, dur: 0.10, off: 0.08, amp: 0.5 },
          { freq: 659.25, dur: 0.22, off: 0.16, amp: 0.55 }
        ]),
        correct: synthMelodyWavUri([
          { freq: 523.25, dur: 0.13, off: 0, amp: 0.52 },
          { freq: 659.25, dur: 0.15, off: 0.09, amp: 0.52 },
          { freq: 783.99, dur: 0.22, off: 0.18, amp: 0.56 }
        ]),
        wrong: synthMelodyWavUri([
          { freq: 340, dur: 0.14, off: 0, amp: 0.45, wave: 'sine' },
          { freq: 260, dur: 0.19, off: 0.11, amp: 0.45, wave: 'sine' }
        ]),
        fanfare: synthMelodyWavUri([
          { freq: 523.25, dur: 0.18, off: 0, amp: 0.52 },
          { freq: 659.25, dur: 0.18, off: 0.10, amp: 0.52 },
          { freq: 783.99, dur: 0.18, off: 0.20, amp: 0.54 },
          { freq: 1046.5, dur: 0.34, off: 0.30, amp: 0.58 }
        ]),
        throwNorm: synthWavUri(0.26, (t, d) => ({
          freq: 280 + (t / d) * 560,
          amp: 0.62 * Math.sin((t / d) * Math.PI),
          wave: 'triangle'
        })),
        throwCurve: synthWavUri(0.30, (t, d) => ({
          freq: 380 + (t / d) * 840 + Math.sin(t * 55) * 70,
          amp: 0.62 * Math.sin((t / d) * Math.PI),
          wave: 'triangle'
        })),
        impact: synthWavUri(0.20, (t, d) => ({
          freq: 520 + (t / d) * 620,
          amp: 0.68 * Math.pow(1 - t / d, 1.3),
          wave: 'triangle'
        })),
        wobble1: synthWavUri(0.26, (t, d) => {
          const p = t / d;
          return { freq: 360 + Math.sin(p * Math.PI * 2) * 80, amp: 0.64 * Math.sin(p * Math.PI), wave: 'triangle' };
        }),
        wobble2: synthWavUri(0.26, (t, d) => {
          const p = t / d;
          return { freq: 415 + Math.sin(p * Math.PI * 2) * 85, amp: 0.66 * Math.sin(p * Math.PI), wave: 'triangle' };
        }),
        wobble3: synthWavUri(0.26, (t, d) => {
          const p = t / d;
          return { freq: 475 + Math.sin(p * Math.PI * 2) * 90, amp: 0.68 * Math.sin(p * Math.PI), wave: 'triangle' };
        }),
        catchFanfare: synthMelodyWavUri([
          { freq: 987.77, dur: 0.08, off: 0.00, amp: 0.68 },
          { freq: 1318.5, dur: 0.13, off: 0.07, amp: 0.66 },
          { freq: 523.25, dur: 0.15, off: 0.24, amp: 0.58 },
          { freq: 659.25, dur: 0.15, off: 0.38, amp: 0.58 },
          { freq: 783.99, dur: 0.15, off: 0.52, amp: 0.60 },
          { freq: 1046.5, dur: 0.42, off: 0.68, amp: 0.65 }
        ]),
        dexFill: synthMelodyWavUri([
          { freq: 587.33, dur: 0.16, off: 0.00, amp: 0.54 },
          { freq: 739.99, dur: 0.16, off: 0.08, amp: 0.54 },
          { freq: 880.00, dur: 0.16, off: 0.16, amp: 0.56 },
          { freq: 1174.66, dur: 0.20, off: 0.24, amp: 0.58 },
          { freq: 1479.98, dur: 0.32, off: 0.32, amp: 0.60 }
        ])
      };
      Object.entries(uris).forEach(([k, uri]) => {
        const a = new Audio(uri);
        a.preload = 'auto';
        a.setAttribute('playsinline', '');
        SFX_BANK[k] = a;
      });
    }

    // 在使用者第一次觸控／點擊時，靜音預解鎖所有 <audio> 元素與 AudioContext（iOS Safari 必備！）
    function unlockAudioOnGesture() {
      initSfxBank();
      const ctx = getAudioCtx();
      if (ctx && ctx.state === 'suspended') ctx.resume().catch(() => {});
      if (sfxBankUnlocked) return;
      sfxBankUnlocked = true;
      Object.values(SFX_BANK).forEach(a => {
        try {
          a.muted = true;
          const p = a.play();
          if (p && typeof p.then === 'function') {
            p.then(() => {
              a.pause();
              a.currentTime = 0;
              a.muted = false;
            }).catch(() => {
              a.muted = false;
            });
          } else {
            a.pause();
            a.currentTime = 0;
            a.muted = false;
          }
        } catch (e) {
          a.muted = false;
        }
      });
    }
    ['touchstart', 'pointerdown', 'click', 'keydown'].forEach(evt => {
      document.addEventListener(evt, unlockAudioOnGesture, { passive: true });
    });

    function playSfxKey(key) {
      if (!state.soundEnabled) return;
      initSfxBank();
      const a = SFX_BANK[key];
      if (!a) return;
      try {
        a.muted = false;
        a.currentTime = 0;
        const p = a.play();
        if (p && typeof p.catch === 'function') p.catch(() => {});
      } catch (e) {}
    }

    function playTone(freq, duration = 0.12, type = 'sine', offset = 0, vol = 0.24) {
      if (!state.soundEnabled) return;
      const ctx = getAudioCtx();
      if (!ctx) return;
      const run = () => {
        try {
          const now = ctx.currentTime + offset;
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = type;
          osc.frequency.setValueAtTime(freq, now);
          gain.gain.setValueAtTime(Math.max(0.001, vol), now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + duration);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(now);
          osc.stop(now + duration + 0.01);
        } catch (e) {}
      };
      if (ctx.state === 'suspended') ctx.resume().then(run).catch(() => {});
      else run();
    }

    // 防止小朋友連續誤觸（防抖鎖）
    let uiLocked = false;
    function withTransitionLock(fn, lockMs = 320) {
      if (uiLocked) return;
      uiLocked = true;
      try { fn(); } finally {
        setTimeout(() => { uiLocked = false; }, lockMs);
      }
    }

    const playSelectSound = () => playSfxKey('select');
    const playStartSound = () => playSfxKey('start');
    const playCorrectSound = () => playSfxKey('correct');
    const playWrongSound = () => playSfxKey('wrong');
    const playFanfareSound = () => playSfxKey('fanfare');
    const playThrowWhooshSound = (isCurve = false) => playSfxKey(isCurve ? 'throwCurve' : 'throwNorm');
    const playBallImpactSound = () => playSfxKey('impact');
    const playBallWobbleSound = (shakeIdx = 1) => playSfxKey(shakeIdx >= 3 ? 'wobble3' : (shakeIdx === 2 ? 'wobble2' : 'wobble1'));
    const playCatchClickFanfareSound = () => playSfxKey('catchFanfare');
    const playDexFillSound = () => playSfxKey('dexFill');

    // 確保瀏覽器中文語音與台灣標準注音完全一致（修正破音字，如「彈」讀 ㄉㄢˋ 飛彈的彈）
    const SPEECH_OVERRIDE = {
      '瓦斯彈': '瓦斯蛋',
      '雙彈瓦斯': '雙蛋瓦斯',
      '頑皮雷彈': '頑皮雷蛋',
      '阿柏蛇': '阿伯蛇',
      '阿柏怪': '阿伯怪',
      '狃拉': '扭拉',
      '多邊獸Ⅱ': '多邊獸二',
      '吼爆彈': '吼爆蛋'
    };

    function applySpeechOverrides(text) {
      let spoken = String(text || '');
      for (const [k, v] of Object.entries(SPEECH_OVERRIDE)) {
        if (spoken.includes(k)) spoken = spoken.split(k).join(v);
      }
      return spoken;
    }

    function speakText(text) {
      if (!state.soundEnabled || !('speechSynthesis' in window)) return;
      try {
        window.speechSynthesis.cancel();
        const spoken = applySpeechOverrides(text);
        const utter = new SpeechSynthesisUtterance(spoken);
        utter.lang = 'zh-TW';
        utter.rate = 0.9;
        utter.pitch = 1.08;
        window.speechSynthesis.speak(utter);
      } catch (e) {}
    }

    // =========================================================================
    // 7. 工具函式
    // =========================================================================
    function shuffle(arr) {
      const copy = [...arr];
      for (let i = copy.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [copy[i], copy[j]] = [copy[j], copy[i]];
      }
      return copy;
    }

    function pickFromPool(pool, count, excludeIds = new Set()) {
      const recentSet = new Set(state.recentIds);
      const valid = pool.filter(p => !excludeIds.has(p.id));
      const fresh = shuffle(valid.filter(p => !recentSet.has(p.id)));
      const stale = shuffle(valid.filter(p => recentSet.has(p.id)));
      return [...fresh, ...stale].slice(0, count);
    }

    function getActiveRegionMeta() {
      return REGIONS.find(r => r.id === state.activeRegion) || REGIONS[0];
    }

    function generateRoundItems(leftCount, rightCount, modeId, sessionUsedIds = new Set()) {
      const regIdx = REGION_INDEX[state.activeRegion] || REGION_INDEX.kanto;
      const regMeta = getActiveRegionMeta();

      if (state.appMode === 'challenge' && state.challenge.isRetry && state.challenge.retryQueue.length > 0) {
        const qIdx = state.challenge.currentQuestion - 1;
        const target = state.challenge.retryQueue[qIdx % state.challenge.retryQueue.length];
        const neededDistractors = Math.max(0, rightCount - 1);
        const sameLenPool = (regIdx.byLen.get(target.len) || regIdx.pool);
        const exclude = new Set([target.id]);
        let distractors = pickFromPool(sameLenPool, neededDistractors, exclude);
        if (distractors.length < neededDistractors) {
          distractors.forEach(d => exclude.add(d.id));
          distractors = [...distractors, ...pickFromPool(regIdx.pool, neededDistractors - distractors.length, exclude)];
        }
        return {
          leftPicked: [target],
          rightPicked: shuffle([target, ...distractors]),
          label: `錯誤重考（${target.len} 個字）`
        };
      }

      const needed = rightCount;
      // 嚴格優先從本場未使用過的寶可夢挑選，避免整場測驗出現重複題目
      const unusedPool = regIdx.pool.filter(p => !sessionUsedIds.has(p.id));
      const activePool = unusedPool.length >= needed ? unusedPool : regIdx.pool;

      if (modeId === 'mix') {
        const picked = pickFromPool(activePool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・混合字數` };
      }

      if (modeId === 'len2' || modeId === 'len3' || modeId === 'len4') {
        const targetLen = Number(modeId.slice(3));
        const lenUnused = (regIdx.byLen.get(targetLen) || []).filter(p => !sessionUsedIds.has(p.id));
        const sourcePool = lenUnused.length >= needed ? lenUnused : (regIdx.byLen.get(targetLen) || activePool);
        const picked = pickFromPool(sourcePool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・同為 ${targetLen} 個字` };
      }

      if (modeId === 'similar') {
        // 方案 A（主規則）：同字數＋共享同一個國字（全為本場未使用）
        const tierAMap = new Map();
        for (const p of activePool) {
          for (const ch of new Set(Array.from(p.name))) {
            const key = `${p.len}|${ch}`;
            if (!tierAMap.has(key)) tierAMap.set(key, { len: p.len, ch, members: [] });
            tierAMap.get(key).members.push(p);
          }
        }
        const tierA = Array.from(tierAMap.values()).filter(g => g.members.length >= needed);
        if (tierA.length > 0) {
          const grp = tierA[Math.floor(Math.random() * tierA.length)];
          const picked = pickFromPool(grp.members, needed);
          return {
            leftPicked: picked.slice(0, leftCount),
            rightPicked: shuffle(picked),
            label: `撞字挑戰：${grp.len} 個字・都有「${grp.ch}」`
          };
        }

        // 替代方案 1：跨字數撞字（字數不同但共享同一個國字，全未使用）
        const tierBMap = new Map();
        for (const p of activePool) {
          for (const ch of new Set(Array.from(p.name))) {
            if (!tierBMap.has(ch)) tierBMap.set(ch, { ch, members: [] });
            tierBMap.get(ch).members.push(p);
          }
        }
        const tierB = Array.from(tierBMap.values()).filter(g => g.members.length >= needed);
        if (tierB.length > 0) {
          const grp = tierB[Math.floor(Math.random() * tierB.length)];
          const picked = pickFromPool(grp.members, needed);
          return {
            leftPicked: picked.slice(0, leftCount),
            rightPicked: shuffle(picked),
            label: `跨字數撞字：都有「${grp.ch}」`
          };
        }

        // 替代方案 2：同字數＋同音／近音注音干擾（忽略聲調共享相同注音音節，考驗字形而非只靠猜音）
        const tierCMap = new Map();
        for (const p of activePool) {
          const baseSyls = new Set(p.chars.map(c => c.syms.join('')).filter(Boolean));
          for (const syl of baseSyls) {
            const key = `${p.len}|${syl}`;
            if (!tierCMap.has(key)) tierCMap.set(key, { len: p.len, syl, members: [] });
            tierCMap.get(key).members.push(p);
          }
        }
        const tierC = Array.from(tierCMap.values()).filter(g => g.members.length >= needed);
        if (tierC.length > 0) {
          const grp = tierC[Math.floor(Math.random() * tierC.length)];
          const picked = pickFromPool(grp.members, needed);
          return {
            leftPicked: picked.slice(0, leftCount),
            rightPicked: shuffle(picked),
            label: `同音近音挑戰：${grp.len} 個字・都有「${grp.syl}」音`
          };
        }

        // 替代方案 3：同字數＋同色系視覺混淆（外型配色相近且字數相同，考驗精準認字）
        const tierDMap = new Map();
        for (const p of activePool) {
          const key = `${p.len}|${p.color}`;
          if (!tierDMap.has(key)) tierDMap.set(key, { len: p.len, color: p.color, members: [] });
          tierDMap.get(key).members.push(p);
        }
        const tierD = Array.from(tierDMap.values()).filter(g => g.members.length >= needed);
        if (tierD.length > 0) {
          const grp = tierD[Math.floor(Math.random() * tierD.length)];
          const picked = pickFromPool(grp.members, needed);
          return {
            leftPicked: picked.slice(0, leftCount),
            rightPicked: shuffle(picked),
            label: `同色系挑戰：${grp.len} 個字・相似色干擾`
          };
        }

        // 終極保底：從未使用池挑選
        const picked = pickFromPool(activePool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・進階魔王混合` };
      }

      const lenBuckets = [2, 3, 4].map(l => ({
        len: l,
        members: activePool.filter(p => p.len === l)
      })).filter(b => b.members.length >= needed);

      if (lenBuckets.length > 0) {
        const weighted = [];
        for (const b of lenBuckets) {
          for (let i = 0; i < b.members.length; i++) weighted.push(b);
        }
        const chosen = weighted[Math.floor(Math.random() * weighted.length)];
        const picked = pickFromPool(chosen.members, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・皆為 ${chosen.len} 個字` };
      }

      const picked = pickFromPool(activePool, needed);
      return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・不重複進階挑戰` };
    }

    function renderWordWithZhuyin(pokemon, mode = false) {
      let glyphCls = (mode === true || pokemon.len >= 4) ? 'char-glyph-sm' : 'char-glyph';
      if (mode === 'xl') glyphCls = 'char-glyph-xl';
      return pokemon.chars.map(c => {
        const isNeutral = c.tone === '˙';
        const toneSpan = (!isNeutral && c.tone) ? `<span class="zhuyin-tone">${c.tone}</span>` : '';
        const neutralSpan = isNeutral ? `<span class="zhuyin-neutral">˙</span>` : '';
        const symsHtml = c.syms.map(s => `<span>${s}</span>`).join('');
        return `
          <span class="char-unit">
            <span class="${glyphCls}">${c.ch}</span>
            <span class="zhuyin-col" aria-hidden="true">
              ${neutralSpan}
              <span class="zhuyin-phonetic">${symsHtml}${toneSpan}</span>
            </span>
          </span>`;
      }).join('');
    }

    function formatDuration(ms) {
      const sec = Math.max(0, Math.round(ms / 1000));
      return `${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}`;
    }

    // =========================================================================
    // 8. DOM 參照與全螢幕畫面切換
    // =========================================================================
    const els = {
      appContainer: document.getElementById('app-container'),
      appHeader: document.getElementById('app-header'),
      battleSplash: document.getElementById('battle-splash'),
      battleSplashInner: document.getElementById('battle-splash-inner'),
      splashArt: document.getElementById('splash-art'),
      splashBadge: document.getElementById('splash-badge'),
      splashTitle: document.getElementById('splash-title'),
      splashSub: document.getElementById('splash-sub'),
      viewHome: document.getElementById('view-home'),
      regionTabs: document.getElementById('region-tabs'),
      quickTierGrid: document.getElementById('quick-tier-grid'),
      dexRegionTabs: document.getElementById('dex-region-tabs'),
      btnOpenCustom: document.getElementById('btn-open-custom'),
      btnSetupHome: document.getElementById('btn-setup-home'),
      viewSetup: document.getElementById('view-setup'),
      viewGame: document.getElementById('view-game'),
      viewResult: document.getElementById('view-result'),
      setupStep1: document.getElementById('setup-step-1'),
      setupStep2: document.getElementById('setup-step-2'),
      setupStep3: document.getElementById('setup-step-3'),
      cardModeFree: document.getElementById('card-mode-free'),
      cardModeChallenge: document.getElementById('card-mode-challenge'),
      step1ChallengeOptions: document.getElementById('step1-challenge-options'),
      challengeCountInput: document.getElementById('challenge-count-input'),
      difficultyCards: document.getElementById('difficulty-cards'),
      lengthCards: document.getElementById('length-cards'),
      autoDelayBtns: document.getElementById('auto-delay-btns'),
      setupSummaryText: document.getElementById('setup-summary-text'),
      btnStep1Next: document.getElementById('btn-step1-next'),
      btnStep2Prev: document.getElementById('btn-step2-prev'),
      btnStep2Next: document.getElementById('btn-step2-next'),
      btnStep3Prev: document.getElementById('btn-step3-prev'),
      btnStartGame: document.getElementById('btn-start-game'),
      btnBackSetup: document.getElementById('btn-back-setup'),
      gameTierBadge: document.getElementById('game-tier-badge'),
      challengeProgressWrap: document.getElementById('challenge-progress-wrap'),
      challengeModeTag: document.getElementById('challenge-mode-tag'),
      challengeCounter: document.getElementById('challenge-counter'),
      challengeProgressBar: document.getElementById('challenge-progress-bar'),
      freeHudWrap: document.getElementById('free-hud-wrap'),
      roundBadge: document.getElementById('round-badge'),
      rulePill: document.getElementById('rule-pill'),
      btnGameZhuyin: document.getElementById('btn-game-zhuyin'),
      btnGameSound: document.getElementById('btn-game-sound'),
      btnGameFullscreen: document.getElementById('btn-game-fullscreen'),
      gameStarCount: document.getElementById('game-star-count'),
      starCount: document.getElementById('star-count'),
      caughtBadge: document.getElementById('caught-badge'),
      leftColumn: document.getElementById('left-column'),
      rightColumn: document.getElementById('right-column'),
      linesSvg: document.getElementById('lines-svg'),
      gameStage: document.getElementById('game-stage'),
      roundClearBar: document.getElementById('round-clear-bar'),
      clearTitle: document.getElementById('clear-title'),
      clearSubtitle: document.getElementById('clear-subtitle'),
      btnNextRound: document.getElementById('btn-next-round'),
      btnPauseAuto: document.getElementById('btn-pause-auto'),
      autoCountdownWrap: document.getElementById('auto-countdown-wrap'),
      autoCountdownText: document.getElementById('auto-countdown-text'),
      autoCountdownFill: document.getElementById('auto-countdown-fill'),
      resultBallSvg: document.getElementById('result-ball-svg'),
      resultRankBadge: document.getElementById('result-rank-badge'),
      resultModeBadge: document.getElementById('result-mode-badge'),
      resultScoreWrap: document.getElementById('result-score-wrap'),
      resultScore: document.getElementById('result-score'),
      resultRetryHeadline: document.getElementById('result-retry-headline'),
      resultRewardPill: document.getElementById('result-reward-pill'),
      resultTiersGrid: document.getElementById('result-tiers-grid'),
      resultMessage: document.getElementById('result-message'),
      statPerfect: document.getElementById('stat-perfect'),
      statMistakes: document.getElementById('stat-mistakes'),
      statTime: document.getElementById('stat-time'),
      btnRetryWrong: document.getElementById('btn-retry-wrong'),
      btnRetryWrongLabel: document.getElementById('btn-retry-wrong-label'),
      btnPlayAgain: document.getElementById('btn-play-again'),
      btnResultHome: document.getElementById('btn-result-home'),
      btnResultSetup: document.getElementById('btn-result-setup'),
      wrongReviewSection: document.getElementById('wrong-review-section'),
      wrongCountPill: document.getElementById('wrong-count-pill'),
      wrongReviewGrid: document.getElementById('wrong-review-grid'),
      tierUnlockBanner: document.getElementById('tier-unlock-banner'),
      perfectBanner: document.getElementById('perfect-banner'),
      btnToggleZhuyin: document.getElementById('btn-toggle-zhuyin'),
      zhuyinState: document.getElementById('zhuyin-state'),
      btnToggleSound: document.getElementById('btn-toggle-sound'),
      soundIcon: document.getElementById('sound-icon'),
      soundState: document.getElementById('sound-state'),
      btnOpenDex: document.getElementById('btn-open-dex'),
      btnCloseDex: document.getElementById('btn-close-dex'),
      btnTogglePreview: document.getElementById('btn-toggle-preview'),
      previewToggleBadge: document.getElementById('preview-toggle-badge'),
      viewPreview: document.getElementById('view-preview'),
      btnPreviewExit: document.getElementById('btn-preview-exit'),
      btnPreviewSkip: document.getElementById('btn-preview-skip'),
      previewProgressBar: document.getElementById('preview-progress-bar'),
      previewCounter: document.getElementById('preview-counter'),
      previewCard: document.getElementById('preview-card'),
      previewCode: document.getElementById('preview-code'),
      previewImg: document.getElementById('preview-img'),
      previewWord: document.getElementById('preview-word'),
      btnPreviewSpeak: document.getElementById('btn-preview-speak'),
      btnPreviewPrev: document.getElementById('btn-preview-prev'),
      btnPreviewNext: document.getElementById('btn-preview-next'),
      dexModal: document.getElementById('dex-modal'),
      dexScrollBody: document.getElementById('dex-scroll-body'),
      dexGrid: document.getElementById('dex-grid'),
      dexLoadMoreWrap: document.getElementById('dex-load-more-wrap'),
      btnDexLoadMore: document.getElementById('btn-dex-load-more'),
      dexSummary: document.getElementById('dex-summary'),
      dexSearch: document.getElementById('dex-search'),
      dexFilters: document.getElementById('dex-filters'),
      dexStatusFilters: document.getElementById('dex-status-filters'),
      parentalGateModal: document.getElementById('parental-gate-modal'),
      parentalGateReason: document.getElementById('parental-gate-reason'),
      parentalGateQuestion: document.getElementById('parental-gate-question'),
      parentalGateChoices: document.getElementById('parental-gate-choices'),
      parentalGateFeedback: document.getElementById('parental-gate-feedback'),
      btnParentalCancel: document.getElementById('btn-parental-cancel'),
      wrongCardModal: document.getElementById('wrong-card-modal'),
      wrongCardBox: document.getElementById('wrong-card-box'),
      wrongCardCode: document.getElementById('wrong-card-code'),
      btnWrongCardArt: document.getElementById('btn-wrong-card-art'),
      wrongCardImg: document.getElementById('wrong-card-img'),
      wrongCardWord: document.getElementById('wrong-card-word'),
      btnWrongCardSpeak: document.getElementById('btn-wrong-card-speak'),
      btnWrongCardClose: document.getElementById('btn-wrong-card-close'),
      viewTrainer: document.getElementById('view-trainer'),
      btnOpenProfile: document.getElementById('btn-open-profile'),
      btnBallCounter: document.getElementById('btn-ball-counter'),
      headerTrainerAvatar: document.getElementById('header-trainer-avatar'),
      headerTrainerName: document.getElementById('header-trainer-name'),
      trainerListPanel: document.getElementById('trainer-list-panel'),
      trainerCardsGrid: document.getElementById('trainer-cards-grid'),
      btnShowCreateTrainer: document.getElementById('btn-show-create-trainer'),
      trainerCreatePanel: document.getElementById('trainer-create-panel'),
      trainerNameInput: document.getElementById('trainer-name-input'),
      trainerNameError: document.getElementById('trainer-name-error'),
      btnAvatarTabPokemon: document.getElementById('btn-avatar-tab-pokemon'),
      btnAvatarTabTrainer: document.getElementById('btn-avatar-tab-trainer'),
      trainerAvatarGrid: document.getElementById('trainer-avatar-grid'),
      btnCancelCreateTrainer: document.getElementById('btn-cancel-create-trainer'),
      btnConfirmCreateTrainer: document.getElementById('btn-confirm-create-trainer'),
      trainerProfileModal: document.getElementById('trainer-profile-modal'),
      profileAvatar: document.getElementById('profile-avatar'),
      profileName: document.getElementById('profile-name'),
      profileSubtitle: document.getElementById('profile-subtitle'),
      btnSwitchTrainer: document.getElementById('btn-switch-trainer'),
      btnCloseProfile: document.getElementById('btn-close-profile'),
      profileBody: document.getElementById('profile-body'),
      labModesGrid: document.getElementById('lab-modes-grid'),
      viewBattleLab: document.getElementById('view-battle-lab'),
      btnLabExit: document.getElementById('btn-lab-exit'),
      labModeBadge: document.getElementById('lab-mode-badge'),
      labProgressBar: document.getElementById('lab-progress-bar'),
      labCounter: document.getElementById('lab-counter'),
      btnLabZhuyin: document.getElementById('btn-lab-zhuyin'),
      btnLabSound: document.getElementById('btn-lab-sound'),
      labGymBadges: document.getElementById('lab-gym-badges'),
      labArenaBox: document.getElementById('lab-arena-box'),
      labEnemyZone: document.getElementById('lab-enemy-zone'),
      labBanner: document.getElementById('lab-banner'),
      labPlayerZone: document.getElementById('lab-player-zone'),
      labControls: document.getElementById('lab-controls')
    };

    function exitBrowserFullscreenIfActive() {
      if (document.fullscreenElement && document.exitFullscreen) {
        document.exitFullscreen().catch(() => {});
      }
    }

    function toggleBrowserFullscreen() {
      try {
        if (!document.fullscreenElement) {
          document.documentElement.requestFullscreen?.().catch(() => {});
        } else {
          document.exitFullscreen?.().catch(() => {});
        }
      } catch (e) {}
    }

    function setZhuyin(enabled) {
      state.showZhuyin = Boolean(enabled);
      els.zhuyinState.textContent = state.showZhuyin ? '開' : '關';
      const hudCls = `w-12 h-12 rounded-2xl border-2 hover:opacity-90 flex items-center justify-center text-base font-black transition cursor-pointer shadow-sm ${state.showZhuyin ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--card)] text-[var(--foreground)]/65'}`;
      els.btnGameZhuyin.className = hudCls;
      if (els.btnLabZhuyin) els.btnLabZhuyin.className = hudCls;
      if (state.screen === 'game') {
        renderBoard();
        requestAnimationFrame(drawAllLines);
      }
      if (state.screen === 'lab') {
        els.viewBattleLab.classList.toggle('hide-zhuyin', !state.showZhuyin);
      }
      if (els.wrongCardModal) {
        els.wrongCardModal.classList.toggle('hide-zhuyin', !state.showZhuyin);
      }
      if (els.dexGrid) {
        els.dexGrid.querySelectorAll('button').forEach(b => {
          b.classList.toggle('hide-zhuyin', !state.showZhuyin);
        });
      }
      els.wrongReviewGrid.querySelectorAll('button').forEach(b => {
        b.classList.toggle('hide-zhuyin', !state.showZhuyin);
      });
    }

    function showScreen(screenName, direction = 'right') {
      cancelAutoAdvance();
      if (typeof closeWrongIntroModal === 'function') closeWrongIntroModal(false);
      if (typeof closeDexModal === 'function') closeDexModal(false);
      if (typeof closeProfileModal === 'function') closeProfileModal(false);
      if (typeof closeParentalGate === 'function') closeParentalGate();
      state.screen = screenName;
      const isFullscreenOverlay = (screenName === 'game' || screenName === 'preview' || screenName === 'lab');

      // 全螢幕預習、答題與戰鬥道館時隱藏底層容器與頁面捲軸；訓練家選擇頁隱藏頂部工具列
      els.appContainer.classList.toggle('hidden', isFullscreenOverlay);
      if (els.appHeader) els.appHeader.classList.toggle('hidden', screenName === 'trainer');
      document.body.style.overflow = isFullscreenOverlay ? 'hidden' : '';
      if (!isFullscreenOverlay) exitBrowserFullscreenIfActive();

      const map = {
        trainer: els.viewTrainer,
        home: els.viewHome,
        setup: els.viewSetup,
        preview: els.viewPreview,
        game: els.viewGame,
        lab: els.viewBattleLab,
        result: els.viewResult
      };
      Object.entries(map).forEach(([name, el]) => {
        if (name === screenName) {
          el.classList.remove('hidden', 'anim-slide-right', 'anim-slide-left');
          void el.offsetWidth;
          el.classList.add(direction === 'left' ? 'anim-slide-left' : 'anim-slide-right');
        } else {
          el.classList.add('hidden');
        }
      });

      const bg = state.activeTier ? state.activeTier.arenaBg : 'none';
      if (screenName === 'preview') {
        els.viewPreview.style.backgroundImage = bg;
      }
      if (screenName === 'game') {
        els.viewGame.style.backgroundImage = bg;
        if (state.activeTier) {
          els.gameTierBadge.textContent = state.activeTier.name;
          els.gameTierBadge.classList.remove('hidden');
          els.gameTierBadge.classList.add('sm:inline-flex');
        } else {
          els.gameTierBadge.classList.add('hidden');
          els.gameTierBadge.classList.remove('sm:inline-flex');
        }
      }
    }

    function renderPreviewCard(direction = 'right') {
      const list = state.previewList;
      if (!list.length) {
        beginExamFromPreview();
        return;
      }
      const idx = state.previewIndex;
      const p = list[idx];
      const total = list.length;
      if (p && typeof markPokemonSeen === 'function') markPokemonSeen([p.id]);

      els.previewCounter.textContent = `${idx + 1} / ${total}`;
      els.previewProgressBar.style.width = `${Math.round(((idx + 1) / total) * 100)}%`;
      els.previewCode.textContent = p.code;
      els.previewImg.src = p.img;
      els.previewImg.alt = p.name;
      els.previewWord.innerHTML = renderWordWithZhuyin(p, 'xl');
      els.previewCard.style.backgroundImage = `linear-gradient(165deg, ${p.bgTint}, transparent 68%)`;

      els.btnPreviewPrev.disabled = (idx === 0);
      els.btnPreviewNext.textContent = (idx >= total - 1) ? '🚀 記住了！開始考試！' : '下一張 ➡️';

      els.previewCard.classList.remove('anim-slide-right', 'anim-slide-left');
      void els.previewCard.offsetWidth;
      els.previewCard.classList.add(direction === 'left' ? 'anim-slide-left' : 'anim-slide-right');

      // 自動朗讀幫助記憶音形結合
      setTimeout(() => {
        if (state.screen === 'preview' && state.previewIndex === idx) {
          speakText(p.name);
        }
      }, 150);
    }

    function beginExamFromPreview() {
      // 保留注音開啟，但考試中會自動隱藏選項語音按鈕
      state.challenge.startTime = Date.now();
      const enterArena = () => {
        showScreen('game', 'right');
        startNewRound(false);
      };
      if (state.activeTier) {
        playBattleSplash(state.activeTier, enterArena);
      } else {
        playStartSound();
        enterArena();
      }
    }

    function playBattleSplash(tier, onDone) {
      const artsHtml = tier.pokemonIds.map(pid => {
        const p = POKEMON_BY_ID.get(pid);
        if (!p) return '';
        return `<img src="${p.img}" alt="${p.name}" class="poke-img w-28 h-28 sm:w-36 sm:h-36 object-contain" />`;
      }).join('');

      els.splashArt.innerHTML = artsHtml;
      els.splashBadge.textContent = `${tier.stars}  ${tier.spec}`;
      els.splashBadge.setAttribute('style', tier.badgeStyle);
      els.splashTitle.textContent = `${tier.name}・${tier.subtitle}`;
      els.splashSub.textContent = '準備好了嗎？GO！';

      els.battleSplash.style.backgroundImage = tier.arenaBg;
      els.battleSplash.classList.remove('hidden');
      els.battleSplash.classList.add('flex');
      els.battleSplashInner.classList.remove('anim-splash');
      void els.battleSplashInner.offsetWidth;
      els.battleSplashInner.classList.add('anim-splash');

      playStartSound();
      setTimeout(() => {
        els.battleSplash.classList.add('hidden');
        els.battleSplash.classList.remove('flex');
        onDone();
      }, 900);
    }

    // =========================================================================
    // 9. 首頁地區選擇與四大寶可夢難度渲染
    // =========================================================================
    function renderRegionMascotHtml(region, size = 'lg') {
      const ids = region && region.mascotIds ? region.mascotIds : [];
      if (!ids.length) {
        return `<span class="${size === 'sm' ? 'text-base' : 'text-2xl'} leading-none">${region ? region.icon : '🌏'}</span>`;
      }
      const isPair = ids.length > 1;
      const imgCls = size === 'sm'
        ? (isPair ? 'w-6 h-6 object-contain poke-img' : 'w-7 h-7 object-contain poke-img')
        : (isPair ? 'w-10 h-10 sm:w-11 sm:h-11 object-contain poke-img' : 'w-11 h-11 sm:w-12 sm:h-12 object-contain poke-img');
      const wrapCls = isPair ? (size === 'sm' ? 'inline-flex items-center -space-x-2 shrink-0' : 'inline-flex items-center -space-x-3 shrink-0') : 'inline-flex items-center shrink-0';
      return `<span class="${wrapCls}">${ids.map(pid => {
        const p = POKEMON_BY_ID.get(pid);
        return p ? `<img src="${p.img}" alt="${p.name}" class="${imgCls}" />` : '';
      }).join('')}</span>`;
    }

    function renderRegionTabs() {
      els.regionTabs.innerHTML = REGIONS.map(r => {
        const active = r.id === state.activeRegion;
        const cls = active
          ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] shadow-md'
          : 'border-[var(--border)] bg-[var(--secondary)] text-[var(--foreground)] hover:border-[var(--primary)]';
        return `
          <button type="button" role="tab" aria-selected="${active}" data-region-id="${r.id}"
            class="min-h-[64px] px-3.5 py-2 rounded-2xl border-2 text-sm sm:text-base font-black transition cursor-pointer flex items-center gap-2 ${cls}">
            ${renderRegionMascotHtml(r, 'lg')}
            <span class="flex flex-col items-start leading-tight">
              <span>${r.name}</span>
              <span class="mt-0.5 px-1.5 py-0.5 rounded-md text-[11px] font-black ${active ? 'bg-black/25' : 'bg-[var(--card)] border border-[var(--border)]'}">${r.count}隻</span>
            </span>
          </button>`;
      }).join('');

      els.regionTabs.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          const rid = btn.dataset.regionId;
          if (rid !== state.activeRegion) {
            state.activeRegion = rid;
            playSelectSound();
            renderRegionTabs();
            renderQuickTiers();
          }
        });
      });

      // 同步把圖鑑地區分頁換成寶可夢代表縮圖
      if (els.dexRegionTabs && !els.dexRegionTabs.dataset.coversHydrated) {
        els.dexRegionTabs.dataset.coversHydrated = '1';
        els.dexRegionTabs.querySelectorAll('.dex-region-btn').forEach(btn => {
          const rid = btn.dataset.dexRegion;
          const meta = REGIONS.find(x => x.id === rid);
          if (meta && meta.mascotIds && meta.mascotIds.length) {
            btn.classList.add('inline-flex', 'items-center', 'gap-1.5');
            btn.innerHTML = `${renderRegionMascotHtml(meta, 'sm')}<span>${meta.shortName} (${meta.count})</span>`;
          }
        });
      }
    }

    function renderQuickTiers() {
      const tiers = getQuickTiers(state.activeRegion);
      const unlockedIdx = typeof getTrainerUnlockedTier === 'function'
        ? getTrainerUnlockedTier(state.activeRegion)
        : 0;

      els.quickTierGrid.innerHTML = tiers.map((tier, idx) => {
        const locked = idx > unlockedIdx;
        const cleared = idx < unlockedIdx;
        const prevTier = idx > 0 ? tiers[idx - 1] : null;
        const imgs = tier.pokemonIds.map((pid, i) => {
          const p = POKEMON_BY_ID.get(pid);
          if (!p) return '';
          const sizeCls = tier.pokemonIds.length > 1
            ? (i === 0 ? 'w-20 h-20 sm:w-24 sm:h-24 -mr-3' : 'w-16 h-16 sm:w-20 sm:h-20 mt-4')
            : 'w-24 h-24 sm:w-28 sm:h-28';
          const filterStyle = locked ? 'style="filter: grayscale(0.65) opacity(0.75);"' : '';
          return `<img src="${p.img}" alt="${p.name}" ${filterStyle} class="poke-img ${locked ? '' : 'anim-float'} ${sizeCls} object-contain" />`;
        }).join('');

        return `
          <button type="button" data-quick-tier="${tier.id}" data-tier-index="${idx}" data-tier-locked="${locked ? '1' : '0'}"
            aria-disabled="${locked ? 'true' : 'false'}"
            class="tier-card group text-left p-4 sm:p-5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] cursor-pointer flex items-center justify-between gap-3 relative overflow-hidden ${locked ? 'opacity-75' : ''}"
            style="background-image: ${tier.cardBg};">
            <div class="space-y-2 min-w-0 flex-1 z-10">
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2.5 py-0.5 rounded-full text-xs sm:text-sm font-black tracking-wide" style="${tier.badgeStyle}">${tier.stars}</span>
                <span class="text-sm font-extrabold text-[var(--foreground)]/80">${tier.subtitle}</span>
                ${cleared ? '<span class="px-2 py-0.5 rounded-full text-xs font-black bg-[var(--success)] text-white">✅ 已通關</span>' : ''}
              </div>
              <div class="text-2xl font-black tracking-tight flex items-center gap-1.5">
                ${locked ? '<span aria-hidden="true">🔒</span>' : ''}
                <span>${tier.name}</span>
              </div>
              <div class="text-sm font-black text-[var(--primary)]">${tier.spec}</div>
              <p class="text-sm font-semibold text-[var(--foreground)]/80 leading-relaxed">${locked && prevTier ? `請先通關「${prevTier.name}」（80分以上・高級球）即可解鎖！` : tier.desc}</p>
              <div class="pt-1.5">
                ${locked ? `
                  <span class="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[var(--secondary)] border-2 border-[var(--border)] text-sm font-black text-[var(--foreground)]/70">
                    <span class="text-base leading-none">🔒</span>
                    <span>尚未解鎖</span>
                  </span>
                ` : `
                  <span class="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[var(--card)] border-2 border-[var(--border)] text-sm font-black group-hover:bg-[var(--primary)] group-hover:text-[var(--primary-foreground)] group-hover:border-[var(--primary)] transition shadow-xs">
                    <span class="text-base leading-none">▶</span>
                    <span>直接開玩</span>
                  </span>
                `}
              </div>
            </div>
            <div class="flex items-center justify-center shrink-0 z-10">${imgs}</div>
          </button>`;
      }).join('');

      els.quickTierGrid.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          const idx = Number(btn.dataset.tierIndex);
          const tier = tiers[idx];
          if (!tier) return;
          if (btn.dataset.tierLocked === '1') {
            const prevTier = idx > 0 ? tiers[idx - 1] : null;
            playWrongSound();
            btn.classList.remove('is-wrong');
            void btn.offsetWidth;
            btn.classList.add('is-wrong');
            setTimeout(() => btn.classList.remove('is-wrong'), 450);
            if (prevTier) {
              speakText(`要先通關${prevTier.name}，才能挑戰${tier.name}喔`);
            }
            return;
          }
          launchQuickTier(tier, idx);
        });
      });
    }

    function launchQuickTier(tier, tierIdx = null) {
      const tiers = getQuickTiers(state.activeRegion);
      const resolvedIdx = tierIdx !== null ? tierIdx : tiers.findIndex(t => t.id === tier.id);
      const unlockedIdx = typeof getTrainerUnlockedTier === 'function'
        ? getTrainerUnlockedTier(state.activeRegion)
        : 0;
      if (resolvedIdx > unlockedIdx) return;

      state.entrySource = 'home';
      state.activeTier = tier;
      state.activeTierIndex = resolvedIdx;
      state.appMode = 'challenge';
      state.difficultyIndex = tier.difficultyIndex;
      state.lengthModeId = tier.lengthModeId;
      state.challengeCountSetting = tier.questionCount;
      state.autoAdvanceMs = tier.autoAdvanceMs;

      startChallenge(tier.questionCount, false);
    }

    // =========================================================================
    // 10. 進階自訂設定精靈（完整保留）
    // =========================================================================
    function showSetupStep(stepNum, direction = 'right') {
      state.setupStep = stepNum;
      const steps = [els.setupStep1, els.setupStep2, els.setupStep3];
      steps.forEach((el, idx) => {
        const active = (idx + 1) === stepNum;
        if (active) {
          el.classList.remove('hidden', 'anim-slide-right', 'anim-slide-left');
          void el.offsetWidth;
          el.classList.add(direction === 'left' ? 'anim-slide-left' : 'anim-slide-right');
        } else {
          el.classList.add('hidden');
        }
      });

      document.querySelectorAll('.step-pill').forEach(pill => {
        const s = Number(pill.dataset.gotoStep);
        const numEl = pill.querySelector('.step-num');
        if (s === stepNum) {
          pill.className = 'step-pill flex-1 flex items-center justify-center gap-2 py-2 px-2 rounded-xl text-xs sm:text-sm font-extrabold transition cursor-pointer bg-[var(--primary)] text-[var(--primary-foreground)] shadow-sm';
          numEl.className = 'step-num w-6 h-6 rounded-full flex items-center justify-center text-xs font-black bg-black/20';
        } else if (s < stepNum) {
          pill.className = 'step-pill flex-1 flex items-center justify-center gap-2 py-2 px-2 rounded-xl text-xs sm:text-sm font-extrabold transition cursor-pointer bg-[var(--secondary)] text-[var(--foreground)] border border-[var(--border)]';
          numEl.className = 'step-num w-6 h-6 rounded-full flex items-center justify-center text-xs font-black bg-[var(--success)] text-white';
        } else {
          pill.className = 'step-pill flex-1 flex items-center justify-center gap-2 py-2 px-2 rounded-xl text-xs sm:text-sm font-bold transition cursor-pointer bg-[var(--background)] text-[var(--muted-foreground)] border border-[var(--border)]';
          numEl.className = 'step-num w-6 h-6 rounded-full flex items-center justify-center text-xs font-black bg-[var(--secondary)]';
        }
      });

      if (stepNum === 3) updateSetupSummary();
    }

    function renderStep1UI() {
      const isCh = state.appMode === 'challenge';
      els.cardModeFree.classList.toggle('is-active', !isCh);
      els.cardModeChallenge.classList.toggle('is-active', isCh);
      els.step1ChallengeOptions.classList.toggle('hidden', !isCh);

      const curCnt = Number(els.challengeCountInput.value) || 10;
      document.querySelectorAll('.preset-count-btn').forEach(btn => {
        const active = Number(btn.dataset.presetCount) === curCnt;
        btn.className = `preset-count-btn px-3 py-1.5 rounded-xl border text-xs font-extrabold cursor-pointer transition ${active ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]' : 'border-[var(--border)] bg-[var(--card)] hover:opacity-90'}`;
      });
    }

    function renderDifficultyCards() {
      els.difficultyCards.innerHTML = DIFFICULTIES.map((d, idx) => {
        const active = idx === state.difficultyIndex;
        return `
          <button type="button" data-diff-idx="${idx}"
            class="option-card text-left p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] cursor-pointer space-y-1.5 ${active ? 'is-active' : ''}">
            <div class="flex items-center justify-between gap-1">
              <span class="text-lg font-black">${d.label}</span>
              <span class="px-2 py-0.5 rounded-md text-xs font-bold bg-[var(--card)] border border-[var(--border)]">${d.tag}</span>
            </div>
            <div class="text-xs font-mono text-[var(--primary)] tracking-widest">${'●'.repeat(d.left)} ➔ ${'◆'.repeat(d.right)}</div>
            <div class="text-xs text-[var(--muted-foreground)]">${d.desc}</div>
          </button>`;
      }).join('');

      els.difficultyCards.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          state.difficultyIndex = Number(btn.dataset.diffIdx);
          playSelectSound();
          renderDifficultyCards();
        });
      });
    }

    function renderLengthCards() {
      els.lengthCards.innerHTML = LENGTH_MODES.map(m => {
        const active = m.id === state.lengthModeId;
        return `
          <button type="button" data-len-mode="${m.id}"
            class="option-card text-left p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] cursor-pointer space-y-1.5 ${active ? 'is-active' : ''}">
            <div class="flex items-center justify-between gap-2">
              <span class="text-base font-black">${m.icon} ${m.label}</span>
              <span class="px-2 py-0.5 rounded-md text-xs font-bold bg-[var(--card)] border border-[var(--border)]">${m.tag}</span>
            </div>
            <div class="text-xs text-[var(--muted-foreground)] leading-relaxed">${m.desc}</div>
          </button>`;
      }).join('');

      els.lengthCards.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          state.lengthModeId = btn.dataset.lenMode;
          playSelectSound();
          renderLengthCards();
          updateSetupSummary();
        });
      });
    }

    function renderAutoDelayBtns() {
      els.autoDelayBtns.innerHTML = AUTO_DELAY_OPTIONS.map(opt => {
        const active = opt.ms === state.autoAdvanceMs;
        return `
          <button type="button" data-delay-ms="${opt.ms}"
            class="px-3 py-1.5 rounded-xl border text-xs font-extrabold transition cursor-pointer ${active ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]' : 'bg-[var(--card)] border-[var(--border)] hover:opacity-90'}">
            ${opt.label}
          </button>`;
      }).join('');

      els.autoDelayBtns.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          state.autoAdvanceMs = Number(btn.dataset.delayMs);
          playSelectSound();
          renderAutoDelayBtns();
          updateSetupSummary();
        });
      });
    }

    function updateSetupSummary() {
      const diff = DIFFICULTIES[state.difficultyIndex];
      const lenMode = LENGTH_MODES.find(m => m.id === state.lengthModeId);
      const modeStr = state.appMode === 'challenge'
        ? `🏆 題數挑戰（${Math.max(1, Math.min(50, Number(els.challengeCountInput.value) || 10))} 題）`
        : '🎮 自由練習';
      const delayStr = state.autoAdvanceMs > 0 ? `${state.autoAdvanceMs / 1000}秒自動跳題` : '手動下一題';
      els.setupSummaryText.textContent = `${modeStr} ・ ${diff.label} ・ ${lenMode ? lenMode.label : ''} ・ ${delayStr}`;
    }

    // =========================================================================
    // 11. 開始遊戲 / 題數挑戰 / 結算成績單
    // =========================================================================
    function launchConfiguredGame() {
      state.entrySource = 'setup';
      state.activeTier = null;
      const cnt = Math.max(1, Math.min(50, Number(els.challengeCountInput.value) || 10));
      state.challengeCountSetting = cnt;
      els.challengeCountInput.value = String(cnt);

      if (state.appMode === 'challenge') {
        startChallenge(cnt, false);
      } else {
        state.challenge.active = false;
        state.challenge.finished = false;
        state.roundNumber = 1;
        showScreen('game', 'right');
        startNewRound(false);
      }
    }

    function startChallenge(questionCount, isRetry = false, retryList = []) {
      const clamped = Math.max(1, Math.min(50, Number(questionCount) || 10));
      state.appMode = 'challenge';
      if (!isRetry) {
        state.challengeCountSetting = clamped;
        els.challengeCountInput.value = String(clamped);
      }

      const totalQ = isRetry ? retryList.length : clamped;
      state.challenge = {
        active: true,
        finished: false,
        isRetry,
        totalQuestions: totalQ,
        currentQuestion: 1,
        totalPairs: 0,
        perfectPairs: 0,
        mistakeCount: 0,
        wrongMap: new Map(),
        retryQueue: isRetry ? shuffle(retryList) : [],
        roundQueue: [],
        startTime: Date.now()
      };

      // 預先抽出本場全部題目，確保閃卡預習與實際考試 100% 一致
      const diff = DIFFICULTIES[state.difficultyIndex];
      const effectiveRight = isRetry ? Math.max(2, Math.min(3, diff.right)) : diff.right;
      const effectiveLeft = isRetry ? 1 : diff.left;
      const roundQueue = [];
      const sessionUsedIds = new Set();
      for (let i = 0; i < totalQ; i++) {
        state.challenge.currentQuestion = i + 1;
        const round = generateRoundItems(effectiveLeft, effectiveRight, state.lengthModeId, sessionUsedIds);
        for (const p of round.rightPicked) sessionUsedIds.add(p.id);
        for (const p of round.leftPicked) state.recentIds.push(p.id);
        if (state.recentIds.length > 40) state.recentIds = state.recentIds.slice(-40);
        roundQueue.push(round);
      }
      state.challenge.currentQuestion = 1;
      state.challenge.roundQueue = roundQueue;

      // 若開啟考前閃卡預習且非錯誤重考：開注音進入全螢幕閃卡預習
      if (!isRetry && state.previewEnabled) {
        const seen = new Set();
        const uniqueTargets = [];
        for (const r of roundQueue) {
          for (const p of r.leftPicked) {
            if (!seen.has(p.id)) {
              seen.add(p.id);
              uniqueTargets.push(p);
            }
          }
        }
        state.previewList = uniqueTargets;
        state.previewIndex = 0;
        setZhuyin(true); // 預習開注音
        playSelectSound();
        showScreen('preview', 'right');
        renderPreviewCard('right');
        return;
      }

      // 跳過預習或錯誤重考：直接進入考試（注音維持開啟，選項語音鈕自動隱藏）
      const enterArena = () => {
        showScreen('game', 'right');
        startNewRound(false);
      };
      if (!isRetry && state.activeTier) {
        playBattleSplash(state.activeTier, enterArena);
      } else {
        enterArena();
      }
    }

    function finishChallenge() {
      cancelAutoAdvance();
      const ch = state.challenge;
      ch.active = false;
      ch.finished = true;

      // 結算成績單恢復開啟注音，方便小朋友看答錯字卡複習
      setZhuyin(true);

      const isRetry = Boolean(ch.isRetry);
      const score = ch.totalPairs > 0 ? Math.round((ch.perfectPairs / ch.totalPairs) * 100) : 0;
      const rank = getRankForScore(score);
      const elapsed = Date.now() - ch.startTime;

      const tierPrefix = state.activeTier ? `${state.activeTier.name}・` : `${DIFFICULTIES[state.difficultyIndex].label}・`;
      const rewardCount = isRetry ? 1 : getChallengeRewardBallCount();
      const rewardBreakdown = isRetry
        ? [{ id: PREMIER_BALL_META.id, name: PREMIER_BALL_META.name, count: 1 }]
        : getChallengeRewardBreakdown(rank, rewardCount);
      const rewardSummary = rewardBreakdown.map(item => `${item.name}×${item.count}`).join('、');
      const rewardTotal = rewardBreakdown.reduce((sum, item) => sum + item.count, 0);
      if (typeof recordTrainerChallengeFinish === 'function') {
        recordTrainerChallengeFinish({
          rankId: isRetry ? PREMIER_BALL_META.id : rank.id,
          rankName: isRetry ? PREMIER_BALL_META.name : rank.name,
          score: isRetry ? null : score,
          label: `${tierPrefix}${ch.totalQuestions} 題`,
          region: state.activeRegion,
          isRetry,
          rewardCount,
          rewardBreakdown,
          rewardSummary,
          rewardTotal
        });
      }

      let unlockOutcome = { unlockedNow: false, nextTierName: '', needsHigherScore: false };
      if (!isRetry && state.activeTier && typeof evaluateTierUnlock === 'function') {
        const tierIdx = typeof state.activeTierIndex === 'number' ? state.activeTierIndex : 0;
        unlockOutcome = evaluateTierUnlock(state.activeRegion, tierIdx, score);
      }

      showScreen('result', 'right');

      if (els.tierUnlockBanner) {
        if (!isRetry && unlockOutcome.unlockedNow) {
          els.tierUnlockBanner.textContent = `🔓 恭喜通關！已解鎖下一關「${unlockOutcome.nextTierName}」挑戰！`;
          els.tierUnlockBanner.classList.remove('hidden');
        } else if (!isRetry && unlockOutcome.needsHigherScore) {
          els.tierUnlockBanner.textContent = `💪 拿到 80 分以上（高級球）就能解鎖下一關喔，再試一次吧！`;
          els.tierUnlockBanner.classList.remove('hidden');
        } else {
          els.tierUnlockBanner.classList.add('hidden');
        }
      }

      if (isRetry) {
        // 答錯重來完成：不評分、給予鼓勵，完成全部重考贈送 1 顆紀念球
        els.resultBallSvg.innerHTML = PREMIER_BALL_META.svg;
        els.resultRankBadge.textContent = `✨ ${PREMIER_BALL_META.name}`;
        els.resultRankBadge.setAttribute('style', PREMIER_BALL_META.badgeStyle);
        els.resultModeBadge.textContent = `${tierPrefix}錯題複習完成（${ch.totalQuestions} 題）`;
        els.resultScoreWrap.classList.add('hidden');
        els.resultRetryHeadline.classList.remove('hidden');
        els.resultTiersGrid.classList.add('hidden');
        els.resultRewardPill.textContent = IS_DEV_FLAVOR
          ? '🎁 全部答錯重來都完成了！你超棒的！'
          : '🎁 努力獎勵：獲得 1 顆紀念球！';
        els.resultMessage.textContent = PREMIER_BALL_META.message;
        els.statPerfect.textContent = `完成複習：${ch.totalQuestions} / ${ch.totalQuestions} 題`;
        els.statMistakes.textContent = '🌟 不計分・鼓勵複習';
        els.statTime.textContent = `花費時間：${formatDuration(elapsed)}`;
      } else {
        // 正式闖關完成：顯示評分，贈送「分數等級與其以下所有球種」各 1～4 顆（套用難度獎勵）
        els.resultBallSvg.innerHTML = rank.svg;
        els.resultRankBadge.textContent = rank.name;
        els.resultRankBadge.setAttribute('style', rank.badgeStyle);
        els.resultModeBadge.textContent = `${tierPrefix}${ch.totalQuestions} 題挑戰`;
        els.resultScoreWrap.classList.remove('hidden');
        els.resultRetryHeadline.classList.add('hidden');
        els.resultTiersGrid.classList.remove('hidden');
        els.resultScore.textContent = String(score);
        els.resultRewardPill.textContent = IS_DEV_FLAVOR
          ? `🎉 獲得評級：${rank.name}！`
          : `🎉 闖關獎勵：${rewardSummary}（共 ${rewardTotal} 顆）！`;
        els.resultMessage.textContent = rank.message;
        els.statPerfect.textContent = `一次連對：${ch.perfectPairs} / ${ch.totalPairs}`;
        els.statMistakes.textContent = `失誤次數：${ch.mistakeCount}`;
        els.statTime.textContent = `花費時間：${formatDuration(elapsed)}`;

        BALL_RANKS.forEach(r => {
          const el = document.getElementById(r.tierElId);
          if (!el) return;
          if (r.id === rank.id) {
            el.classList.add('ring-2', 'ring-[var(--primary)]', 'bg-[var(--secondary)]');
            el.classList.remove('bg-[var(--background)]');
          } else {
            el.classList.remove('ring-2', 'ring-[var(--primary)]', 'bg-[var(--secondary)]');
            el.classList.add('bg-[var(--background)]');
          }
        });
      }

      const wrongEntries = Array.from(ch.wrongMap.entries())
        .map(([id, count]) => ({ pokemon: POKEMON_BY_ID.get(id), count }))
        .filter(e => e.pokemon);

      if (!isRetry && wrongEntries.length > 0) {
        els.perfectBanner.classList.add('hidden');
        els.wrongReviewSection.classList.remove('hidden');
        els.btnRetryWrong.classList.remove('hidden');
        els.btnRetryWrongLabel.textContent = `錯誤重考（${wrongEntries.length} 隻）`;
        els.wrongCountPill.textContent = `共 ${wrongEntries.length} 隻答錯`;

        els.wrongReviewGrid.innerHTML = wrongEntries.map(({ pokemon: p, count }) => `
          <button type="button" data-review-speak="${p.name}"
            class="relative flex flex-col items-center gap-1.5 p-3 rounded-2xl border border-[var(--border)] bg-[var(--card)] hover:scale-[1.02] transition cursor-pointer ${state.showZhuyin ? '' : 'hide-zhuyin'}"
            style="background-image: linear-gradient(180deg, ${p.bgTint}, transparent 65%);">
            <div class="w-full flex items-center justify-between text-xs font-bold">
              <span class="font-mono text-[var(--muted-foreground)]">${p.code}</span>
              <span class="px-1.5 py-0.5 rounded-md bg-[var(--secondary)] text-[var(--error)]">錯 ${count} 次</span>
            </div>
            <img src="${p.img}" alt="${p.name}" class="poke-img w-20 h-20 object-contain" />
            <div class="flex items-center justify-center flex-wrap">${renderWordWithZhuyin(p, true)}</div>
            <span class="text-xs text-[var(--muted-foreground)]">🔊 點擊聽發音</span>
          </button>
        `).join('');

        els.wrongReviewGrid.querySelectorAll('button').forEach(btn => {
          btn.addEventListener('click', () => {
            playSelectSound();
            speakText(btn.dataset.reviewSpeak);
          });
        });

        els.btnRetryWrong.onclick = () => {
          playSelectSound();
          startChallenge(wrongEntries.length, true, wrongEntries.map(e => e.pokemon));
        };
      } else {
        els.wrongReviewSection.classList.add('hidden');
        els.btnRetryWrong.classList.add('hidden');
        els.perfectBanner.textContent = isRetry
          ? '🏅 全部答錯的寶可夢都複習完畢！永不放棄的你最棒了，收下這顆紀念球吧！'
          : '🌟 零失誤完美通關！沒有任何答錯的寶可夢，太佩服你了！';
        els.perfectBanner.classList.remove('hidden');
      }

      playFanfareSound();
      if (isRetry || score >= 60) launchConfetti();
    }

    // =========================================================================
    // 12. 單題轉場與配對板渲染
    // =========================================================================
    function proceedToNext() {
      cancelAutoAdvance();
      if (state.appMode === 'challenge' && state.challenge.active) {
        if (state.challenge.currentQuestion >= state.challenge.totalQuestions) {
          finishChallenge();
        } else {
          state.challenge.currentQuestion += 1;
          startNewRound(true);
        }
      } else {
        state.roundNumber += 1;
        startNewRound(true);
      }
    }

    function startNewRound(withTransition = true) {
      cancelAutoAdvance();
      const applyRound = () => {
        let roundData = null;
        if (state.appMode === 'challenge' && state.challenge.active && state.challenge.roundQueue.length >= state.challenge.currentQuestion) {
          roundData = state.challenge.roundQueue[state.challenge.currentQuestion - 1];
        } else {
          const diff = DIFFICULTIES[state.difficultyIndex];
          const effectiveRight = (state.appMode === 'challenge' && state.challenge.isRetry)
            ? Math.max(2, Math.min(3, diff.right))
            : diff.right;
          const effectiveLeft = (state.appMode === 'challenge' && state.challenge.isRetry) ? 1 : diff.left;
          roundData = generateRoundItems(effectiveLeft, effectiveRight, state.lengthModeId);
          for (const p of roundData.leftPicked) state.recentIds.push(p.id);
          if (state.recentIds.length > 40) state.recentIds = state.recentIds.slice(-40);
        }

        const { leftPicked, rightPicked, label } = roundData;

        state.leftItems = leftPicked;
        state.rightItems = rightPicked;
        if (typeof markPokemonSeen === 'function') markPokemonSeen(leftPicked.map(p => p.id));
        state.roundRuleLabel = label;
        state.matches = new Map();
        state.roundErroredLeftIds = new Set();
        state.selectedSide = null;
        state.selectedId = null;
        state.isDragging = false;
        state.hoverTarget = null;
        state.roundCleared = false;

        els.roundClearBar.classList.add('hidden');
        updateStatusUI();
        renderBoard();

        els.gameStage.classList.remove('anim-stage-out', 'anim-stage-in');
        void els.gameStage.offsetWidth;
        els.gameStage.classList.add('anim-stage-in');
        requestAnimationFrame(drawAllLines);
      };

      if (withTransition && state.leftItems.length > 0) {
        els.roundClearBar.classList.add('hidden');
        els.gameStage.classList.remove('anim-stage-in');
        els.gameStage.classList.add('anim-stage-out');
        setTimeout(applyRound, 180);
      } else {
        applyRound();
      }
    }

    function updateStatusUI() {
      const isCh = state.appMode === 'challenge' && state.challenge.active;
      if (isCh) {
        const ch = state.challenge;
        els.challengeProgressWrap.classList.remove('hidden');
        els.freeHudWrap.classList.add('hidden');
        els.challengeModeTag.classList.toggle('hidden', !ch.isRetry);
        els.challengeCounter.textContent = `${ch.currentQuestion} / ${ch.totalQuestions}`;
        const pct = Math.round(((ch.currentQuestion - 1 + (state.roundCleared ? 1 : 0)) / ch.totalQuestions) * 100);
        els.challengeProgressBar.style.width = `${pct}%`;
      } else {
        els.challengeProgressWrap.classList.add('hidden');
        els.freeHudWrap.classList.remove('hidden');
        els.roundBadge.textContent = `第 ${state.roundNumber} 題`;
        els.rulePill.textContent = state.roundRuleLabel;
      }

      const totalBalls = typeof getTrainerTotalBalls === 'function' ? getTrainerTotalBalls() : state.stars;
      els.starCount.textContent = String(totalBalls);
      els.gameStarCount.textContent = String(totalBalls);
      els.caughtBadge.textContent = IS_DEV_FLAVOR ? '506/506' : `${state.caughtIds.size}/506`;
    }

    function renderBoard() {
      const compactImg = state.leftItems.length >= 4 ? 'w-16 h-16 sm:w-20 sm:h-20' : 'w-24 h-24 sm:w-28 sm:h-28';
      els.leftColumn.innerHTML = state.leftItems.map(p => {
        const isMatched = state.matches.has(p.id);
        const isSelected = state.selectedSide === 'left' && state.selectedId === p.id;
        return `
          <div id="left-card-${p.id}" data-side="left" data-id="${p.id}"
            class="match-card relative flex items-center justify-between gap-2 sm:gap-3 p-3 sm:p-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] cursor-pointer select-none shadow-xs ${isMatched ? 'is-matched' : ''} ${isSelected ? 'is-selected' : ''}"
            style="background-image: linear-gradient(135deg, ${p.bgTint}, transparent 72%);">
            <span class="absolute top-1.5 left-2.5 text-xs font-mono font-bold text-[var(--muted-foreground)] opacity-65">${p.code}</span>
            <div class="flex items-center justify-center flex-1 py-1">
              <img src="${p.img}" alt="寶可夢 ${p.code}" class="poke-img ${compactImg} object-contain" draggable="false" />
            </div>
            <div class="flex items-center gap-1.5 shrink-0">
              ${isMatched ? '<span class="text-base sm:text-lg" aria-label="配對成功">✅</span>' : ''}
              <div class="anchor-dot" data-anchor="left-${p.id}"></div>
            </div>
          </div>`;
      }).join('');

      const isExamMode = (state.appMode === 'challenge' && state.challenge.active);

      els.rightColumn.innerHTML = state.rightItems.map(p => {
        const isMatched = Array.from(state.matches.values()).some(m => m.rightId === p.id);
        const isSelected = state.selectedSide === 'right' && state.selectedId === p.id;
        const speakBtnHtml = isExamMode ? '' : `
            <button type="button" data-speak="${p.name}" title="聽發音"
              class="speak-btn w-9 h-9 rounded-full bg-[var(--secondary)] border border-[var(--border)] hover:opacity-85 flex items-center justify-center text-sm shrink-0 cursor-pointer"
              aria-label="朗讀 ${p.name}">
              🔊
            </button>`;
        return `
          <div id="right-card-${p.id}" data-side="right" data-id="${p.id}"
            class="match-card relative flex items-center justify-between gap-1.5 sm:gap-3 p-3 sm:p-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] cursor-pointer select-none min-h-[92px] sm:min-h-[118px] shadow-xs ${isMatched ? 'is-matched' : ''} ${isSelected ? 'is-selected' : ''} ${state.showZhuyin ? '' : 'hide-zhuyin'}">
            <div class="anchor-dot" data-anchor="right-${p.id}"></div>
            <div class="flex-1 flex items-center justify-center flex-wrap py-1">
              ${renderWordWithZhuyin(p)}
            </div>
            ${speakBtnHtml}
          </div>`;
      }).join('');

      bindCardEvents();
    }

    // =========================================================================
    // 13. 拖曳連線 & 點擊連線
    // =========================================================================
    function bindCardEvents() {
      document.querySelectorAll('.speak-btn').forEach(btn => {
        btn.addEventListener('pointerdown', e => e.stopPropagation());
        btn.addEventListener('click', e => {
          e.stopPropagation();
          speakText(btn.dataset.speak);
        });
      });

      document.querySelectorAll('.match-card').forEach(card => {
        card.addEventListener('pointerdown', onCardPointerDown);
      });
    }

    let pointerDownInfo = null;

    function onCardPointerDown(e) {
      if (state.roundCleared) return;
      const card = e.currentTarget;
      const side = card.dataset.side;
      const id = card.dataset.id;

      if (isCardMatched(side, id)) {
        const p = POKEMON_BY_ID.get(id);
        if (p) speakText(p.name);
        return;
      }

      e.preventDefault();
      pointerDownInfo = { side, id, startX: e.clientX, startY: e.clientY, moved: false };
      window.addEventListener('pointermove', onWindowPointerMove);
      window.addEventListener('pointerup', onWindowPointerUp);
    }

    function onWindowPointerMove(e) {
      if (!pointerDownInfo) return;
      const dx = e.clientX - pointerDownInfo.startX;
      const dy = e.clientY - pointerDownInfo.startY;
      if (!pointerDownInfo.moved && Math.hypot(dx, dy) > 8) {
        pointerDownInfo.moved = true;
        state.isDragging = true;
        state.dragStartSide = pointerDownInfo.side;
        state.dragStartId = pointerDownInfo.id;
        state.selectedSide = pointerDownInfo.side;
        state.selectedId = pointerDownInfo.id;
        highlightSelectionUI();
        playSelectSound();
      }

      if (state.isDragging) {
        const stageRect = els.gameStage.getBoundingClientRect();
        state.dragPointer = { x: e.clientX - stageRect.left, y: e.clientY - stageRect.top };
        const targetSide = state.dragStartSide === 'left' ? 'right' : 'left';
        const elUnder = document.elementFromPoint(e.clientX, e.clientY);
        const targetCard = elUnder ? elUnder.closest(`.match-card[data-side="${targetSide}"]`) : null;

        clearHoverTargets();
        if (targetCard && !isCardMatched(targetSide, targetCard.dataset.id)) {
          state.hoverTarget = { side: targetSide, id: targetCard.dataset.id };
          targetCard.classList.add('is-hover-target');
        } else {
          state.hoverTarget = null;
        }
        drawAllLines();
      }
    }

    function onWindowPointerUp() {
      window.removeEventListener('pointermove', onWindowPointerMove);
      window.removeEventListener('pointerup', onWindowPointerUp);
      if (!pointerDownInfo) return;
      const info = pointerDownInfo;
      pointerDownInfo = null;

      if (state.isDragging) {
        const startSide = state.dragStartSide;
        const startId = state.dragStartId;
        const target = state.hoverTarget;

        state.isDragging = false;
        state.dragStartSide = null;
        state.dragStartId = null;
        state.hoverTarget = null;
        clearHoverTargets();

        if (target) {
          const leftId = startSide === 'left' ? startId : target.id;
          const rightId = startSide === 'right' ? startId : target.id;
          attemptMatch(leftId, rightId);
        } else {
          state.selectedSide = null;
          state.selectedId = null;
          highlightSelectionUI();
          drawAllLines();
        }
      } else {
        handleTapCard(info.side, info.id);
      }
    }

    function handleTapCard(side, id) {
      const allowWordSpeak = !(state.appMode === 'challenge' && state.challenge.active);
      if (!state.selectedSide) {
        state.selectedSide = side;
        state.selectedId = id;
        playSelectSound();
        if (side === 'right' && allowWordSpeak) {
          const p = POKEMON_BY_ID.get(id);
          if (p) speakText(p.name);
        }
        highlightSelectionUI();
        return;
      }

      if (state.selectedSide === side && state.selectedId === id) {
        state.selectedSide = null;
        state.selectedId = null;
        highlightSelectionUI();
        return;
      }

      if (state.selectedSide === side) {
        state.selectedId = id;
        playSelectSound();
        if (side === 'right' && allowWordSpeak) {
          const p = POKEMON_BY_ID.get(id);
          if (p) speakText(p.name);
        }
        highlightSelectionUI();
        return;
      }

      const leftId = side === 'left' ? id : state.selectedId;
      const rightId = side === 'right' ? id : state.selectedId;
      attemptMatch(leftId, rightId);
    }

    function isCardMatched(side, id) {
      if (side === 'left') return state.matches.has(id);
      return Array.from(state.matches.values()).some(m => m.rightId === id);
    }

    function clearHoverTargets() {
      document.querySelectorAll('.match-card.is-hover-target').forEach(el => el.classList.remove('is-hover-target'));
    }

    function highlightSelectionUI() {
      document.querySelectorAll('.match-card').forEach(card => {
        const isSel = card.dataset.side === state.selectedSide && card.dataset.id === state.selectedId;
        card.classList.toggle('is-selected', isSel);
      });
    }

    // =========================================================================
    // 14. 配對判定與自動跳題
    // =========================================================================
    function attemptMatch(leftId, rightId) {
      state.selectedSide = null;
      state.selectedId = null;

      if (leftId === rightId) {
        const color = LINE_COLORS[state.matches.size % LINE_COLORS.length];
        state.matches.set(leftId, { rightId, color });
        // 目前尚未實作捕獲機制，答對僅標記為「看過未捕獲」，不加入 caughtIds
        state.seenIds.add(leftId);
        const firstTry = !state.roundErroredLeftIds.has(leftId);

        if (state.appMode === 'challenge' && state.challenge.active) {
          state.challenge.totalPairs += 1;
          if (firstTry) {
            state.challenge.perfectPairs += 1;
          }
        }
        if (typeof recordTrainerMatchResult === 'function') {
          recordTrainerMatchResult(leftId, true, firstTry);
        }

        playCorrectSound();
        const pokemon = POKEMON_BY_ID.get(leftId);
        if (pokemon) setTimeout(() => speakText(pokemon.name), 160);

        updateStatusUI();
        renderBoard();
        requestAnimationFrame(drawAllLines);

        if (state.matches.size === state.leftItems.length) {
          onRoundCleared();
        }
      } else {
        state.roundErroredLeftIds.add(leftId);
        if (typeof sessionLabWrongIds !== 'undefined') sessionLabWrongIds.add(leftId);
        if (typeof recordTrainerMatchResult === 'function') {
          recordTrainerMatchResult(leftId, false, false);
        }
        if (state.appMode === 'challenge' && state.challenge.active) {
          state.challenge.mistakeCount += 1;
          state.challenge.wrongMap.set(leftId, (state.challenge.wrongMap.get(leftId) || 0) + 1);
          updateStatusUI();
        }

        playWrongSound();
        highlightSelectionUI();
        drawAllLines();

        [document.getElementById(`left-card-${leftId}`), document.getElementById(`right-card-${rightId}`)].forEach(c => {
          if (!c) return;
          c.classList.remove('is-wrong');
          void c.offsetWidth;
          c.classList.add('is-wrong');
          setTimeout(() => c.classList.remove('is-wrong'), 450);
        });

        if (wrongIntroTimer) clearTimeout(wrongIntroTimer);
        wrongIntroTimer = setTimeout(() => {
          wrongIntroTimer = null;
          if (state.screen === 'game' && !state.roundCleared) {
            openWrongIntroModal(leftId, rightId);
          }
        }, 380);
      }
    }

    let wrongIntroTimer = null;
    let lastWrongSpeechText = '';

    function openWrongIntroModal(leftId, rightId) {
      const leftP = POKEMON_BY_ID.get(leftId);
      const rightP = POKEMON_BY_ID.get(rightId);
      if (!leftP || !rightP || !els.wrongCardModal) return;

      const regTag = rightP.region === 'kanto' ? '關都'
        : (rightP.region === 'johto' ? '城都'
        : (rightP.region === 'hoenn' ? '豐緣' : '帕底亞'));

      els.wrongCardCode.textContent = `${rightP.code}・${regTag}`;
      els.wrongCardImg.src = rightP.img;
      els.wrongCardImg.alt = rightP.name;
      els.wrongCardWord.innerHTML = renderWordWithZhuyin(rightP, 'xl');
      els.wrongCardBox.style.backgroundImage = `linear-gradient(180deg, ${rightP.bgTint}, transparent 60%)`;
      els.wrongCardModal.classList.toggle('hide-zhuyin', !state.showZhuyin);
      els.wrongCardModal.classList.remove('hidden');
      els.wrongCardModal.classList.add('flex');

      lastWrongSpeechText = `真可惜，我不是${leftP.name}，我是${rightP.name}`;
      speakText(lastWrongSpeechText);
    }

    function closeWrongIntroModal(playSound = true) {
      if (wrongIntroTimer) {
        clearTimeout(wrongIntroTimer);
        wrongIntroTimer = null;
      }
      if (!els.wrongCardModal) return;
      const wasOpen = !els.wrongCardModal.classList.contains('hidden');
      els.wrongCardModal.classList.add('hidden');
      els.wrongCardModal.classList.remove('flex');
      if (wasOpen) {
        try { window.speechSynthesis?.cancel(); } catch (e) {}
        if (playSound) playSelectSound();
      }
    }

    function onRoundCleared() {
      state.roundCleared = true;
      state.stars += 1;
      updateStatusUI();

      const isChallenge = state.appMode === 'challenge' && state.challenge.active;
      const isLastChallenge = isChallenge && (state.challenge.currentQuestion >= state.challenge.totalQuestions);

      if (isChallenge) {
        const ch = state.challenge;
        els.btnNextRound.textContent = isLastChallenge ? '🏆 看成績單' : '下一題 ➡️';
        els.clearTitle.textContent = isLastChallenge ? '挑戰完成！準備揭曉精靈球等級！' : '答對了！表現超棒！';
        els.clearSubtitle.textContent = `進度 ${ch.currentQuestion} / ${ch.totalQuestions} 題・一次連對 ${ch.perfectPairs} / ${ch.totalPairs}`;
        if (!isLastChallenge) setTimeout(playFanfareSound, 220);
      } else {
        setTimeout(() => {
          playFanfareSound();
          launchConfetti();
        }, 240);
        const praises = ['太棒了！全部連對了！', '好厲害喔！寶可夢大師！', '答對了！你好會認國字！', '超強的！又收服寶可夢囉！'];
        els.clearTitle.textContent = praises[(state.roundNumber - 1) % praises.length];
        els.clearSubtitle.textContent = `圖鑑已見過 ${state.seenIds.size} / 506 隻`;
        els.btnNextRound.textContent = '下一題 ➡️';
      }

      els.roundClearBar.classList.remove('hidden');
      startAutoAdvance(isLastChallenge);
    }

    // =========================================================================
    // 15. SVG 曲線與彩帶
    // =========================================================================
    function getAnchorCenter(side, id) {
      const dot = els.gameStage.querySelector(`[data-anchor="${side}-${id}"]`);
      if (!dot) return null;
      const stageRect = els.gameStage.getBoundingClientRect();
      const dotRect = dot.getBoundingClientRect();
      return {
        x: dotRect.left + dotRect.width / 2 - stageRect.left,
        y: dotRect.top + dotRect.height / 2 - stageRect.top
      };
    }

    function makeCurvePath(p1, p2) {
      const dx = Math.abs(p2.x - p1.x);
      const cpOffset = Math.max(32, dx * 0.45);
      const c1x = p1.x < p2.x ? p1.x + cpOffset : p1.x - cpOffset;
      const c2x = p1.x < p2.x ? p2.x - cpOffset : p2.x + cpOffset;
      return `M ${p1.x} ${p1.y} C ${c1x} ${p1.y}, ${c2x} ${p2.y}, ${p2.x} ${p2.y}`;
    }

    function drawAllLines() {
      const parts = [];
      const bgHalo = getComputedStyle(document.documentElement).getPropertyValue('--background').trim() || '#ffffff';
      state.matches.forEach((info, leftId) => {
        const p1 = getAnchorCenter('left', leftId);
        const p2 = getAnchorCenter('right', info.rightId);
        if (!p1 || !p2) return;
        const d = makeCurvePath(p1, p2);
        parts.push(`<path d="${d}" stroke="${bgHalo}" stroke-width="10" class="connection-line" opacity="0.75"/>`);
        parts.push(`<path d="${d}" stroke="${info.color}" stroke-width="6" class="connection-line" opacity="1"/>`);
        parts.push(`<circle cx="${p1.x}" cy="${p1.y}" r="6.5" fill="${info.color}" stroke="${bgHalo}" stroke-width="2"/>`);
        parts.push(`<circle cx="${p2.x}" cy="${p2.y}" r="6.5" fill="${info.color}" stroke="${bgHalo}" stroke-width="2"/>`);
      });

      if (state.isDragging && state.dragStartSide && state.dragStartId) {
        const startPt = getAnchorCenter(state.dragStartSide, state.dragStartId);
        if (startPt) {
          let endPt = state.dragPointer;
          if (state.hoverTarget) {
            const snap = getAnchorCenter(state.hoverTarget.side, state.hoverTarget.id);
            if (snap) endPt = snap;
          }
          const d = makeCurvePath(startPt, endPt);
          const primaryColor = getComputedStyle(document.documentElement).getPropertyValue('--primary').trim() || '#3b82f6';
          parts.push(`<path d="${d}" stroke="${bgHalo}" stroke-width="9" class="connection-line" opacity="0.7"/>`);
          parts.push(`<path d="${d}" stroke="${primaryColor}" stroke-width="5.5" class="drag-line"/>`);
        }
      }

      els.linesSvg.innerHTML = parts.join('');
    }

    window.addEventListener('resize', () => requestAnimationFrame(drawAllLines));
    window.addEventListener('themechange', () => requestAnimationFrame(drawAllLines));

    const confettiCanvas = document.getElementById('confetti-canvas');
    const confettiCtx = confettiCanvas.getContext('2d');
    let confettiParticles = [];
    let confettiRaf = null;

    function launchConfetti() {
      confettiCanvas.width = window.innerWidth;
      confettiCanvas.height = window.innerHeight;
      const colors = ['#facc15', '#38bdf8', '#fb923c', '#22c55e', '#f472b6', '#a855f7'];
      confettiParticles = Array.from({ length: 80 }, () => ({
        x: window.innerWidth * (0.2 + Math.random() * 0.6),
        y: window.innerHeight * 0.35,
        vx: (Math.random() - 0.5) * 12,
        vy: -Math.random() * 11 - 4,
        size: 6 + Math.random() * 6,
        color: colors[Math.floor(Math.random() * colors.length)],
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 0.25,
        life: 1
      }));
      if (confettiRaf) cancelAnimationFrame(confettiRaf);
      animateConfetti();
    }

    function animateConfetti() {
      confettiCtx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
      let alive = false;
      for (const p of confettiParticles) {
        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.32;
        p.rot += p.vrot;
        p.life -= 0.014;
        if (p.life > 0) {
          alive = true;
          confettiCtx.save();
          confettiCtx.globalAlpha = Math.max(0, p.life);
          confettiCtx.translate(p.x, p.y);
          confettiCtx.rotate(p.rot);
          confettiCtx.fillStyle = p.color;
          confettiCtx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
          confettiCtx.restore();
        }
      }
      if (alive) confettiRaf = requestAnimationFrame(animateConfetti);
      else confettiCtx.clearRect(0, 0, confettiCanvas.width, confettiCanvas.height);
    }

    // =========================================================================
    // 16. 關都＋城都＋豐緣＋帕底亞 506 寶可夢圖鑑彈窗（分批渲染防卡頓與記憶體異常）
    // =========================================================================
    const DEX_PAGE_SIZE = 40;
    let dexFilteredCache = [];
    let dexRenderedCount = 0;

    function getDexStatus(pokemonId) {
      if (IS_DEV_FLAVOR || state.caughtIds.has(pokemonId)) return 'caught';
      if (state.seenIds.has(pokemonId)) return 'seen';
      return 'unseen';
    }

    function createDexCardHtml(p) {
      const status = getDexStatus(p.id);
      const regTag = p.region === 'kanto' ? '關都' : (p.region === 'johto' ? '城都' : (p.region === 'hoenn' ? '豐緣' : '帕底亞'));
      if (status === 'unseen') {
        return `
          <button type="button" data-dex-status="unseen" data-dex-locked="1"
            class="relative flex flex-col items-center gap-1.5 p-2.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)]/65 opacity-90 hover:border-[var(--primary)] transition cursor-pointer">
            <div class="w-full flex items-center justify-between text-xs font-mono font-bold text-[var(--foreground)]/55">
              <span>${p.code}</span>
              <span class="font-sans text-[11px] px-1.5 py-0.5 rounded-md bg-[var(--card)]/70">🔒 ${regTag}</span>
            </div>
            <img src="${p.img}" alt="尚未遇見的寶可夢" loading="lazy" decoding="async"
              class="poke-img w-20 h-20 object-contain pointer-events-none"
              style="filter: brightness(0) opacity(0.72);" />
            <div class="flex items-center justify-center py-1.5 text-lg sm:text-xl font-black tracking-widest text-[var(--foreground)]/45">？？？</div>
          </button>`;
      }
      if (status === 'seen') {
        return `
          <button type="button" data-dex-status="seen" data-dex-seen="1"
            class="relative flex flex-col items-center gap-1.5 p-2.5 rounded-2xl border-2 border-dashed border-[var(--primary)]/60 bg-[var(--card)]/90 hover:border-[var(--primary)] transition cursor-pointer">
            <div class="w-full flex items-center justify-between text-xs font-mono font-bold text-[var(--foreground)]/70">
              <span>${p.code}</span>
              <span class="font-sans text-[11px] px-1.5 py-0.5 rounded-md bg-[var(--secondary)] text-[var(--primary)] font-extrabold">👀 看過・${regTag}</span>
            </div>
            <img src="${p.img}" alt="看過但尚未捕獲的寶可夢" loading="lazy" decoding="async"
              class="poke-img w-20 h-20 object-contain pointer-events-none"
              style="opacity: 0.85; filter: saturate(0.75);" />
            <div class="flex items-center justify-center py-1.5 text-lg sm:text-xl font-black tracking-widest text-[var(--primary)]/70">？？？</div>
          </button>`;
      }
      return `
        <button type="button" data-dex-status="caught" data-dex-speak="${p.name}"
          class="relative flex flex-col items-center gap-1.5 p-2.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] hover:scale-[1.02] transition cursor-pointer ${state.showZhuyin ? '' : 'hide-zhuyin'}"
          style="background-image: linear-gradient(180deg, ${p.bgTint}, transparent 65%);">
          <div class="w-full flex items-center justify-between text-xs font-mono font-bold text-[var(--foreground)]/70">
            <span>${p.code}</span>
            <span class="font-sans text-[11px] px-1.5 py-0.5 rounded-md bg-[var(--secondary)] inline-flex items-center gap-0.5">${IS_DEV_FLAVOR ? '' : POKEBALL_BADGE_SVG}${regTag}</span>
          </div>
          <img src="${p.img}" alt="${p.name}" loading="lazy" decoding="async" class="poke-img w-20 h-20 object-contain" />
          <div class="flex items-center justify-center flex-wrap">${renderWordWithZhuyin(p, true)}</div>
        </button>`;
    }

    function updateDexLoadMoreUI() {
      if (!els.dexLoadMoreWrap || !els.btnDexLoadMore) return;
      const remaining = dexFilteredCache.length - dexRenderedCount;
      if (remaining > 0) {
        els.dexLoadMoreWrap.classList.remove('hidden');
        els.btnDexLoadMore.textContent = `⬇️ 載入更多寶可夢（還有 ${remaining} 隻）`;
      } else {
        els.dexLoadMoreWrap.classList.add('hidden');
      }
    }

    function appendDexBatch() {
      if (dexRenderedCount >= dexFilteredCache.length) {
        updateDexLoadMoreUI();
        return;
      }
      const nextSlice = dexFilteredCache.slice(dexRenderedCount, dexRenderedCount + DEX_PAGE_SIZE);
      const html = nextSlice.map(createDexCardHtml).join('');
      els.dexGrid.insertAdjacentHTML('beforeend', html);
      dexRenderedCount += nextSlice.length;
      updateDexLoadMoreUI();
    }

    function renderDexGrid() {
      if (IS_DEV_FLAVOR) {
        els.dexSummary.textContent = '🧪 DEV 實驗版：全部 506 隻寶可夢圖鑑已解鎖，點擊卡片可聽發音！（不寫入個人紀錄）';
      } else {
        const caughtCnt = state.caughtIds.size;
        const seenOnlyCnt = Array.from(state.seenIds).filter(id => !state.caughtIds.has(id)).length;
        const unseenCnt = Math.max(0, 506 - caughtCnt - seenOnlyCnt);
        els.dexSummary.innerHTML = `${POKEBALL_BADGE_SVG} 已捕獲 ${caughtCnt}・👀 看過未捕獲 ${seenOnlyCnt}・🔒 從沒看過 ${unseenCnt}（共 506 隻）`;
      }

      const q = state.dexQuery.trim();
      dexFilteredCache = POKEMON_LIST.filter(p => {
        const st = getDexStatus(p.id);
        if (state.dexRegion !== 'all' && p.region !== state.dexRegion) return false;
        if (state.dexFilterLen !== 'all' && p.len !== Number(state.dexFilterLen)) return false;
        if (state.dexStatus !== 'all' && st !== state.dexStatus) return false;
        if (q) {
          const codeMatch = p.code.includes(q) || String(p.num).includes(q);
          const nameMatch = (st === 'caught') && p.name.includes(q);
          if (!codeMatch && !nameMatch) return false;
        }
        return true;
      });
      dexRenderedCount = 0;
      els.dexGrid.innerHTML = '';
      if (els.dexScrollBody) els.dexScrollBody.scrollTop = 0;

      if (dexFilteredCache.length === 0) {
        const emptyDiv = document.createElement('div');
        emptyDiv.className = 'col-span-full py-10 text-center text-sm font-bold text-[var(--foreground)]/70';
        emptyDiv.textContent = q ? `找不到符合「${q}」的寶可夢` : '目前這個分類還沒有寶可夢喔！';
        els.dexGrid.appendChild(emptyDiv);
        updateDexLoadMoreUI();
        return;
      }

      appendDexBatch();
    }

    function openDexModal() {
      cancelAutoAdvance();
      if (typeof closeParentalGate === 'function') closeParentalGate();
      if (typeof closeWrongIntroModal === 'function') closeWrongIntroModal(false);
      if (typeof closeProfileModal === 'function') closeProfileModal(false);
      playSelectSound();
      renderDexGrid();
      els.dexModal.classList.remove('hidden');
      els.dexModal.classList.add('flex');
      document.body.style.overflow = 'hidden';
    }

    function closeDexModal(playSound = false) {
      if (!els.dexModal) return;
      const wasOpen = !els.dexModal.classList.contains('hidden');
      els.dexModal.classList.add('hidden');
      els.dexModal.classList.remove('flex');
      const isFullscreenOverlay = (state.screen === 'game' || state.screen === 'preview' || state.screen === 'lab');
      document.body.style.overflow = isFullscreenOverlay ? 'hidden' : '';
      if (wasOpen) {
        try { window.speechSynthesis?.cancel(); } catch (e) {}
        if (playSound) playSelectSound();
      }
    }

    // =========================================================================
    // 16.5 家長鎖（Parental Gate：保護進階設定與靜音操作）
    // =========================================================================
    function closeParentalGate() {
      els.parentalGateModal.classList.add('hidden');
      els.parentalGateModal.classList.remove('flex');
    }

    function openParentalGate(reasonText, onUnlock) {
      if (typeof closeDexModal === 'function') closeDexModal(false);
      if (typeof closeWrongIntroModal === 'function') closeWrongIntroModal(false);
      if (typeof closeProfileModal === 'function') closeProfileModal(false);
      const a = 3 + Math.floor(Math.random() * 6); // 3..8
      const b = 2 + Math.floor(Math.random() * 5); // 2..6
      const answer = a + b;
      const distractors = new Set([answer]);
      while (distractors.size < 3) {
        const cand = Math.max(1, answer + (Math.floor(Math.random() * 5) - 2));
        distractors.add(cand);
      }
      const choices = shuffle(Array.from(distractors));

      els.parentalGateReason.textContent = reasonText;
      els.parentalGateQuestion.textContent = `${a} + ${b} = ?`;
      els.parentalGateFeedback.textContent = '';
      els.parentalGateChoices.innerHTML = choices.map(num => `
        <button type="button" data-gate-val="${num}"
          class="min-h-[64px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-2xl font-black tabular-nums cursor-pointer transition shadow-sm">
          ${num}
        </button>
      `).join('');

      els.parentalGateChoices.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          if (Number(btn.dataset.gateVal) === answer) {
            playCorrectSound();
            closeParentalGate();
            onUnlock();
          } else {
            playWrongSound();
            els.parentalGateFeedback.textContent = '再算算看喔！請大人協助解答';
          }
        });
      });

      els.parentalGateModal.classList.remove('hidden');
      els.parentalGateModal.classList.add('flex');
    }

    els.btnParentalCancel.addEventListener('click', () => { playSelectSound(); closeParentalGate(); });
    els.parentalGateModal.addEventListener('click', e => {
      if (e.target === els.parentalGateModal) closeParentalGate();
    });

    els.btnWrongCardSpeak.addEventListener('click', () => {
      playSelectSound();
      if (lastWrongSpeechText) speakText(lastWrongSpeechText);
    });
    els.btnWrongCardArt.addEventListener('click', () => {
      playSelectSound();
      if (lastWrongSpeechText) speakText(lastWrongSpeechText);
    });
    els.btnWrongCardClose.addEventListener('click', () => {
      closeWrongIntroModal(true);
    });
    els.wrongCardModal.addEventListener('click', e => {
      if (e.target === els.wrongCardModal) closeWrongIntroModal(true);
    });

    // =========================================================================
    // 17. 事件綁定與啟動
    // =========================================================================
    function openCustomSetupWizard() {
      renderStep1UI();
      renderDifficultyCards();
      renderLengthCards();
      renderAutoDelayBtns();
      showScreen('setup', 'right');
      showSetupStep(1, 'right');
    }

    els.btnOpenCustom.addEventListener('click', () => {
      playSelectSound();
      openParentalGate('進入「進階自訂設定」前，請大人完成驗證：', openCustomSetupWizard);
    });

    els.btnSetupHome.addEventListener('click', () => {
      playSelectSound();
      showScreen('home', 'left');
    });

    els.cardModeFree.addEventListener('click', () => { state.appMode = 'free'; playSelectSound(); renderStep1UI(); });
    els.cardModeChallenge.addEventListener('click', () => { state.appMode = 'challenge'; playSelectSound(); renderStep1UI(); });
    els.challengeCountInput.addEventListener('input', renderStep1UI);

    document.querySelectorAll('.preset-count-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        els.challengeCountInput.value = btn.dataset.presetCount;
        playSelectSound();
        renderStep1UI();
      });
    });

    document.querySelectorAll('.step-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        const target = Number(pill.dataset.gotoStep);
        if (target === state.setupStep) return;
        playSelectSound();
        showSetupStep(target, target > state.setupStep ? 'right' : 'left');
      });
    });

    els.btnStep1Next.addEventListener('click', () => { playSelectSound(); showSetupStep(2, 'right'); });
    els.btnStep2Prev.addEventListener('click', () => { playSelectSound(); showSetupStep(1, 'left'); });
    els.btnStep2Next.addEventListener('click', () => { playSelectSound(); showSetupStep(3, 'right'); });
    els.btnStep3Prev.addEventListener('click', () => { playSelectSound(); showSetupStep(2, 'left'); });
    els.btnStartGame.addEventListener('click', () => { playStartSound(); launchConfiguredGame(); });

    els.btnBackSetup.addEventListener('click', () => {
      playSelectSound();
      state.challenge.active = false;
      if (state.entrySource === 'setup') {
        showScreen('setup', 'left');
      } else {
        showScreen('home', 'left');
      }
    });

    els.btnResultHome.addEventListener('click', () => {
      playSelectSound();
      showScreen('home', 'left');
    });

    els.btnResultSetup.addEventListener('click', () => {
      playSelectSound();
      openParentalGate('進入「進階自訂設定」前，請大人完成驗證：', openCustomSetupWizard);
    });

    els.btnPlayAgain.addEventListener('click', () => {
      withTransitionLock(() => {
        playSelectSound();
        if (state.activeTier) {
          launchQuickTier(state.activeTier);
        } else {
          startChallenge(state.challengeCountSetting, false);
        }
      });
    });

    els.btnNextRound.addEventListener('click', () => {
      withTransitionLock(() => { playSelectSound(); proceedToNext(); });
    });
    els.btnPauseAuto.addEventListener('click', () => { playSelectSound(); cancelAutoAdvance(); });
    els.btnGameFullscreen.addEventListener('click', () => { playSelectSound(); toggleBrowserFullscreen(); });

    function toggleZhuyin() {
      playSelectSound();
      setZhuyin(!state.showZhuyin);
    }

    function applySoundState(enabled) {
      state.soundEnabled = Boolean(enabled);
      const icon = state.soundEnabled ? '🔊' : '🔇';
      els.soundIcon.textContent = icon;
      els.btnGameSound.textContent = icon;
      if (els.btnLabSound) els.btnLabSound.textContent = icon;
      els.soundState.textContent = state.soundEnabled ? '聲音開' : '靜音';
      if (state.soundEnabled) playSelectSound();
    }

    function toggleSound() {
      if (state.soundEnabled) {
        // 靜音操作需通過家長鎖，避免小朋友誤關語音
        openParentalGate('關閉全部語音與音效前，請大人完成驗證：', () => applySoundState(false));
      } else {
        applySoundState(true);
      }
    }

    els.btnToggleZhuyin.addEventListener('click', toggleZhuyin);
    els.btnGameZhuyin.addEventListener('click', toggleZhuyin);
    els.btnToggleSound.addEventListener('click', toggleSound);
    els.btnGameSound.addEventListener('click', toggleSound);

    // 考前閃卡預習開關與互動控制
    els.btnTogglePreview.addEventListener('click', () => {
      state.previewEnabled = !state.previewEnabled;
      els.previewToggleBadge.textContent = state.previewEnabled ? '開' : '關';
      els.previewToggleBadge.className = `px-2.5 py-0.5 rounded-lg text-sm font-black ${state.previewEnabled ? 'bg-[var(--primary)] text-[var(--primary-foreground)]' : 'bg-[var(--card)] text-[var(--foreground)]/60 border border-[var(--border)]'}`;
      playSelectSound();
    });

    els.btnPreviewExit.addEventListener('click', () => {
      playSelectSound();
      state.challenge.active = false;
      setZhuyin(true);
      showScreen(state.entrySource === 'setup' ? 'setup' : 'home', 'left');
    });

    els.btnPreviewSkip.addEventListener('click', () => {
      withTransitionLock(() => {
        playSelectSound();
        beginExamFromPreview();
      });
    });

    els.btnPreviewPrev.addEventListener('click', () => {
      withTransitionLock(() => {
        if (state.previewIndex > 0) {
          state.previewIndex -= 1;
          playSelectSound();
          renderPreviewCard('left');
        }
      }, 260);
    });

    els.btnPreviewNext.addEventListener('click', () => {
      withTransitionLock(() => {
        playSelectSound();
        if (state.previewIndex >= state.previewList.length - 1) {
          beginExamFromPreview();
        } else {
          state.previewIndex += 1;
          renderPreviewCard('right');
        }
      }, 260);
    });

    const speakCurrentPreview = () => {
      const p = state.previewList[state.previewIndex];
      if (p) {
        playSelectSound();
        speakText(p.name);
      }
    };
    els.previewCard.addEventListener('click', speakCurrentPreview);
    els.btnPreviewSpeak.addEventListener('click', e => {
      e.stopPropagation();
      speakCurrentPreview();
    });

    els.btnOpenDex.addEventListener('click', openDexModal);
    els.btnCloseDex.addEventListener('click', () => closeDexModal(true));
    els.dexModal.addEventListener('click', e => {
      if (e.target === els.dexModal) closeDexModal(true);
    });
    els.dexGrid.addEventListener('click', e => {
      const speakBtn = e.target.closest('button[data-dex-speak]');
      if (speakBtn) {
        playSelectSound();
        speakText(speakBtn.dataset.dexSpeak);
        return;
      }
      const seenBtn = e.target.closest('button[data-dex-seen]');
      if (seenBtn) {
        playSelectSound();
        speakText('你看過這隻寶可夢了，答對牠的名字就能捕獲喔');
        return;
      }
      const lockedBtn = e.target.closest('button[data-dex-locked]');
      if (lockedBtn) {
        playSelectSound();
        speakText('這隻寶可夢還沒遇見過喔，快去冒險吧');
      }
    });
    if (els.btnDexLoadMore) {
      els.btnDexLoadMore.addEventListener('click', () => {
        playSelectSound();
        appendDexBatch();
      });
    }
    if (els.dexScrollBody) {
      els.dexScrollBody.addEventListener('scroll', () => {
        if (dexRenderedCount >= dexFilteredCache.length) return;
        const el = els.dexScrollBody;
        if (el.scrollTop + el.clientHeight >= el.scrollHeight - 240) {
          appendDexBatch();
        }
      }, { passive: true });
    }

    els.dexSearch.addEventListener('input', e => { state.dexQuery = e.target.value; renderDexGrid(); });

    els.dexRegionTabs.querySelectorAll('.dex-region-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        state.dexRegion = btn.dataset.dexRegion;
        playSelectSound();
        els.dexRegionTabs.querySelectorAll('.dex-region-btn').forEach(b => {
          const active = b.dataset.dexRegion === state.dexRegion;
          b.className = `dex-region-btn inline-flex items-center gap-1.5 shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 cursor-pointer ${active ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--secondary)]'}`;
        });
        renderDexGrid();
      });
    });

    els.dexFilters.querySelectorAll('.dex-filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        state.dexFilterLen = btn.dataset.dexLen;
        els.dexFilters.querySelectorAll('.dex-filter-btn').forEach(b => {
          const active = b.dataset.dexLen === state.dexFilterLen;
          b.className = `dex-filter-btn px-3 py-1.5 rounded-xl text-xs sm:text-sm font-extrabold border-2 cursor-pointer shrink-0 ${active ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--secondary)]'}`;
        });
        renderDexGrid();
      });
    });

    if (els.dexStatusFilters) {
      els.dexStatusFilters.querySelectorAll('.dex-status-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          state.dexStatus = btn.dataset.dexStatusFilter;
          playSelectSound();
          els.dexStatusFilters.querySelectorAll('.dex-status-btn').forEach(b => {
            const active = b.dataset.dexStatusFilter === state.dexStatus;
            b.className = `dex-status-btn shrink-0 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs sm:text-sm font-black border-2 cursor-pointer ${active ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--secondary)]'}`;
          });
          renderDexGrid();
        });
      });
    }

    // =========================================================================
    // 18. 🧪 實驗功能區：10 種寶可夢回合制戰鬥認字引擎
    // =========================================================================
    const LAB_MODES = [
      { id: 'pogo_catch',   icon: '🎯', name: '寶可夢GO投球', tag: '滑動＋曲球', desc: '真實拋物線＋餵莓果' },
      { id: 'safari_catch', icon: '🌿', name: '草叢投球捕獲', tag: '方案一舊版', desc: '搖草叢＋發光圈投球' },
      { id: 'moves4',     icon: '⚡', name: '招式屬性戰',   tag: '3v3 剋制',   desc: '選屬性＋兩招對戰' },
      { id: 'mew_battle', icon: '✨', name: '夢幻屬性戰',   tag: '1v6 認屬性', desc: '預習屬性→夢幻出招' },
      { id: 'radical',    icon: '🔥', name: '部首道館戰',   tag: '部首歸類',   desc: '火水草蟲魚鳥石' },
      { id: 'spell',      icon: '🧩', name: '拼字連擊',     tag: '逐字組詞',   desc: '照順序拼出名字' },
      { id: 'catch',      icon: '🎯', name: '精靈球收服',   tag: '弱化＋捕捉', desc: '兩階段收服挑戰' },
      { id: 'evolve',     icon: '🧬', name: '連勝進化路',   tag: '進化家族',   desc: '連勝觸發進化！' },
      { id: 'silhouette', icon: '👂', name: '剪影聽音戰',   tag: '聽音辨字',   desc: '聽發音選國字盾' },
      { id: 'typo',       icon: '🔍', name: '抓出錯別字',   tag: '形近字偵探', desc: '解除混亂抓錯字' },
      { id: 'double',     icon: '🤝', name: '雙打合體技',   tag: '2v2 對戰',   desc: '兩組配對放大絕' },
      { id: 'center',     icon: '💊', name: '寶可夢中心',   tag: '補血特訓',   desc: '溫和複習補愛心' },
      { id: 'gym',        icon: '👑', name: '道館車輪戰',   tag: '4 關拿徽章', desc: '2→3→4字→撞字' }
    ];

    // 寶可夢 Switch（劍盾／朱紫）風格屬性圖示與完整屬性資料（供夢幻 1v6 屬性認字對戰）
    const SWITCH_TYPE_CATALOG = {
      fire: {
        id: 'fire', name: '火', fullName: '火屬性', color: '#E62829',
        zhPairs: [['火','ㄏㄨㄛˇ']],
        strongAgainst: ['grass', 'ice', 'bug'],
        hint: '剋 草・冰・蟲', moveName: '噴射火焰',
        kanto: ['6','38','59','78','136','146'], johto: ['157','219','229','244','250'], hoenn: ['257','323','324'], paldea: ['911','936','937','952','994','1004','1020'],
        svgPath: '<path d="M32 12c2 8 11 12 11 23a11 11 0 1 1-22 0c0-5 2.5-9.5 5.5-13-0.5 4 1.5 6.5 3.5 7-1-5.5 0-12 2-17zm0 21c-2.5 2.5-4 4.8-4 7.5a4 4 0 0 0 8 0c0-2.7-1.5-5-4-7.5z" fill="#fff"/>'
      },
      water: {
        id: 'water', name: '水', fullName: '水屬性', color: '#2980EF',
        zhPairs: [['水','ㄕㄨㄟˇ']],
        strongAgainst: ['fire', 'ground', 'rock'],
        hint: '剋 火・地面・岩石', moveName: '水砲',
        kanto: ['9','55','62','91','121','130','131','134'], johto: ['160','171','184','186','195','224','230','245'], hoenn: ['260','272','279','319','321','340','342','350','365','382'], paldea: ['914','964','977','978','991','1009'],
        svgPath: '<path d="M32 12C25 22 19 29.5 19 36.5a13 13 0 0 0 26 0C45 29.5 39 22 32 12zm-5 29c-2-1.8-3.2-4.2-3.2-6.8 0-1.5.4-3 1.1-4.3-.1 4.2 2.4 7.4 6.6 8.3-1.6 1.5-3.2 2.4-4.5 2.8z" fill="#fff"/>'
      },
      grass: {
        id: 'grass', name: '草', fullName: '草屬性', color: '#3FA129',
        zhPairs: [['草','ㄘㄠˇ']],
        strongAgainst: ['water', 'ground', 'rock'],
        hint: '剋 水・地面・岩石', moveName: '日光束',
        kanto: ['3','45','71','103'], johto: ['154','182','189','192','251'], hoenn: ['254','272','275','286','332','346','357'], paldea: ['908','930','947','949','952','986','1001','1010','1017','1019'],
        svgPath: '<path d="M46 16C31 16 18 24 18 39c0 3.5.9 6.2 2.4 8.2l14.6-14.6 2.8 2.8L23.2 50c2.2 1.2 4.9 1.8 8.3 1.8 14 0 19-12.5 19-28.5 0-2.8-.2-5.2-.5-7.3h-4z" fill="#fff"/>'
      },
      electric: {
        id: 'electric', name: '電', fullName: '電屬性', color: '#FAC000',
        zhPairs: [['電','ㄉㄧㄢˋ']],
        strongAgainst: ['water', 'flying'],
        hint: '剋 水・飛行', moveName: '十萬伏特',
        kanto: ['26','101','135','145'], johto: ['181','243'], hoenn: ['310','311','312'], paldea: ['923','939','941','989','992','995','1008','1021'],
        svgPath: '<polygon points="36,11 19,35 31,35 26,53 45,28 33,28" fill="#fff"/>'
      },
      ice: {
        id: 'ice', name: '冰', fullName: '冰屬性', color: '#3DCEF3',
        zhPairs: [['冰','ㄅㄧㄥ']],
        strongAgainst: ['grass', 'flying', 'ground', 'dragon'],
        hint: '剋 草・飛行・龍', moveName: '急凍光線',
        kanto: ['87','91','124','131','144'], johto: ['131','144','225'], hoenn: ['362','365','378'], paldea: ['975','991','998','1002'],
        svgPath: '<g fill="#fff"><polygon points="32,12 37,22 32,27 27,22"/><polygon points="32,52 37,42 32,37 27,42"/><polygon points="14,22 24,22 27,28 21,31"/><polygon points="50,42 40,42 37,36 43,33"/><polygon points="50,22 43,31 37,28 40,22"/><polygon points="14,42 21,33 27,36 24,42"/><polygon points="32,27 37,32 32,37 27,32"/></g>'
      },
      fighting: {
        id: 'fighting', name: '格鬥', fullName: '格鬥屬性', color: '#FF8000',
        zhPairs: [['格','ㄍㄜˊ'], ['鬥','ㄉㄡˋ']],
        strongAgainst: ['rock', 'ice'],
        hint: '剋 岩石・冰', moveName: '波導彈',
        kanto: ['57','68','106','107'], johto: ['214','237'], hoenn: ['257','286','297','308'], paldea: ['914','923','973','979','984','988','992','1006','1007'],
        svgPath: '<path d="M21 26a3.5 3.5 0 0 1 7 0v6h2v-8a3.5 3.5 0 0 1 7 0v8h2v-6a3.5 3.5 0 0 1 7 0v12c0 7-5 12-13 12h-4c-6.5 0-11-4.5-11-11v-7a3.5 3.5 0 0 1 3-6zm-3-5a3.5 3.5 0 0 1 6 0v3h-6v-3z" fill="#fff"/>'
      },
      flying: {
        id: 'flying', name: '飛行', fullName: '飛行屬性', color: '#81B9EF',
        zhPairs: [['飛','ㄈㄟ'], ['行','ㄒㄧㄥˊ']],
        strongAgainst: ['grass', 'bug', 'fighting'],
        hint: '剋 草・蟲・格鬥', moveName: '空氣斬',
        kanto: ['18','22','85','142','145','146'], johto: ['164','169','178','227','249'], hoenn: ['277','279','291','334','357','373','384'], paldea: ['931','941','962','973','993'],
        svgPath: '<path d="M14 42c6-16 19-24 36-24-3 7-9 11-17 13 6 1 11 0 14-2-4 7-11 11-20 11 4 2 8 2 11 1-5 6-14 8-24 1z" fill="#fff"/>'
      },
      ground: {
        id: 'ground', name: '地面', fullName: '地面屬性', color: '#915121',
        zhPairs: [['地','ㄉㄧˋ'], ['面','ㄇㄧㄢˋ']],
        strongAgainst: ['fire', 'electric', 'rock', 'poison'],
        hint: '剋 電・火・毒・岩石', moveName: '地震',
        kanto: ['28','31','34','51','76','105'], johto: ['195','208','232'], hoenn: ['260','323','330','340','344','383'], paldea: ['949','980','984','989','990','1003'],
        svgPath: '<g fill="#fff"><polygon points="12,45 21,26 27,45"/><polygon points="24,45 33,19 42,19 52,45"/></g>'
      },
      rock: {
        id: 'rock', name: '岩石', fullName: '岩石屬性', color: '#AFA981',
        zhPairs: [['岩','ㄧㄢˊ'], ['石','ㄕˊ']],
        strongAgainst: ['fire', 'flying', 'ice', 'bug'],
        hint: '剋 火・飛行・冰・蟲', moveName: '尖石攻擊',
        kanto: ['76','139','141','142'], johto: ['185','248'], hoenn: ['306','337','338','346','348','369','377'], paldea: ['934','950','970','995','1022'],
        svgPath: '<g fill="#fff"><polygon points="20,24 34,15 44,24 38,38 22,38"/><polygon points="46,27 52,36 42,46 39,40"/><polygon points="15,39 22,40 36,41 39,48 21,49"/></g>'
      },
      psychic: {
        id: 'psychic', name: '超能力', fullName: '超能力屬性', color: '#EF4179',
        zhPairs: [['超','ㄔㄠ'], ['能','ㄋㄥˊ'], ['力','ㄌㄧˋ']],
        strongAgainst: ['fighting', 'poison'],
        hint: '剋 格鬥・毒', moveName: '精神強念',
        kanto: ['65','80','97','122','150'], johto: ['196','199','202','249'], hoenn: ['282','308','344','376','380','381','385','386'], paldea: ['936','956','976','981','985','1010','1015','1023'],
        svgPath: '<g fill="none" stroke="#fff" stroke-width="4"><circle cx="32" cy="32" r="17"/><circle cx="32" cy="32" r="9"/><circle cx="32" cy="32" r="2.5" fill="#fff"/></g>'
      },
      bug: {
        id: 'bug', name: '蟲', fullName: '蟲屬性', color: '#91A119',
        zhPairs: [['蟲','ㄔㄨㄥˊ']],
        strongAgainst: ['grass', 'psychic'],
        hint: '剋 草・超能力', moveName: '訊號光束',
        kanto: ['12','15','47','49','127'], johto: ['166','168','205','212','214'], hoenn: ['267','269','284','291','348'], paldea: ['918','920','954','988'],
        svgPath: '<path d="M22 16l5 6m15-6l-5 6" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/><path d="M20 26c0-4 5-6 12-6s12 2 12 6c0 12-5 22-12 22S20 38 20 26z" fill="#fff"/><circle cx="27" cy="30" r="3" fill="#91A119"/><circle cx="37" cy="30" r="3" fill="#91A119"/>'
      },
      ghost: {
        id: 'ghost', name: '幽靈', fullName: '幽靈屬性', color: '#704170',
        zhPairs: [['幽','ㄧㄡ'], ['靈','ㄌㄧㄥˊ']],
        strongAgainst: ['psychic', 'ghost'],
        hint: '剋 超能力・幽靈', moveName: '暗影球',
        kanto: ['94'], johto: ['94'], hoenn: ['292','302','354'], paldea: ['911','937','947','972','979','987','1000','1013','1025'],
        svgPath: '<path d="M32 14c-10 0-17 7.5-17 17 0 6.5 3.5 12 9 14.8l-1 4.2 6-2.5 3 2.5 3-2.5 6 2.5-1-4.2c5.5-2.8 9-8.3 9-14.8 0-9.5-7-17-17-17zm-6 18a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zm12 0a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4z" fill="#fff"/>'
      },
      poison: {
        id: 'poison', name: '毒', fullName: '毒屬性', color: '#9141CB',
        zhPairs: [['毒','ㄉㄨˊ']],
        strongAgainst: ['grass'],
        hint: '剋 草', moveName: '污泥炸彈',
        kanto: ['24','31','34','89','110'], johto: ['168','169','211'], hoenn: ['269','317','336'], paldea: ['945','966','970','980','994','1014','1015','1016','1025'],
        svgPath: '<path d="M32 14c-9.5 0-16 6.5-16 15 0 5.5 3 10 8 12.5V48h16v-6.5c5-2.5 8-7 8-12.5 0-8.5-6.5-15-16-15zm-6 18a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zm12 0a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4z" fill="#fff"/>'
      },
      dragon: {
        id: 'dragon', name: '龍', fullName: '龍屬性', color: '#5060E1',
        zhPairs: [['龍','ㄌㄨㄥˊ']],
        strongAgainst: ['dragon'],
        hint: '剋 龍', moveName: '龍之波動',
        kanto: ['149'], johto: ['230'], hoenn: ['330','334','373','380','381','384'], paldea: ['967','978','998','1005','1007','1008','1009','1018','1019','1020','1021'],
        svgPath: '<path d="M20 46c0-14 8-28 24-30-6 6-8 12-5 17 4-2 8-1 10 2-6 3-8 8-7 13-9 2-17 0-22-2z" fill="#fff"/>'
      }
    };

    // 12 組不重複弱點配對（每次夢幻 1v6 隨機抽 6 組，確保 6 隻對手各有不同剋制屬性）
    const MEW_MATCHUP_POOL = [
      { oppType: 'grass',    counterType: 'fire' },
      { oppType: 'fire',     counterType: 'water' },
      { oppType: 'water',    counterType: 'grass' },
      { oppType: 'flying',   counterType: 'electric' },
      { oppType: 'dragon',   counterType: 'ice' },
      { oppType: 'rock',     counterType: 'fighting' },
      { oppType: 'bug',      counterType: 'flying' },
      { oppType: 'electric', counterType: 'ground' },
      { oppType: 'ice',      counterType: 'rock' },
      { oppType: 'poison',   counterType: 'psychic' },
      { oppType: 'psychic',  counterType: 'bug' },
      { oppType: 'ghost',    counterType: 'ghost' }
    ];

    function renderSwitchTypeIcon(typeId, size = 44) {
      const t = SWITCH_TYPE_CATALOG[typeId] || SWITCH_TYPE_CATALOG.psychic;
      return `
        <svg width="${size}" height="${size}" viewBox="0 0 64 64" class="shrink-0 drop-shadow-sm" aria-hidden="true">
          <circle cx="32" cy="32" r="30" fill="${t.color}" stroke="rgba(255,255,255,0.65)" stroke-width="2.5"/>
          ${t.svgPath}
        </svg>`;
    }

    // 3v3 訓練家屬性剋制對戰資料（每種屬性 2 招：一高威力一擊必殺、一低威力，每招限用一次）
    const TRAINER_ATTACK_TYPES = [
      {
        id: 'fire',
        icon: '🔥',
        name: '火屬性',
        zhPairs: [['火','ㄏㄨㄛˇ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']],
        strongAgainst: ['grass'],
        moves: [
          { id: 'fire_high', name: '噴射火焰', zhPairs: [['噴','ㄆㄣ'], ['射','ㄕㄜˋ'], ['火','ㄏㄨㄛˇ'], ['焰','ㄧㄢˋ']], power: 100, high: true },
          { id: 'fire_low',  name: '火花',     zhPairs: [['火','ㄏㄨㄛˇ'], ['花','ㄏㄨㄚ']], power: 50, high: false }
        ]
      },
      {
        id: 'water',
        icon: '💧',
        name: '水屬性',
        zhPairs: [['水','ㄕㄨㄟˇ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']],
        strongAgainst: ['fire', 'rock'],
        moves: [
          { id: 'water_high', name: '水砲', zhPairs: [['水','ㄕㄨㄟˇ'], ['砲','ㄆㄠˋ']], power: 100, high: true },
          { id: 'water_low',  name: '水槍', zhPairs: [['水','ㄕㄨㄟˇ'], ['槍','ㄑㄧㄤ']], power: 50, high: false }
        ]
      },
      {
        id: 'grass',
        icon: '🌿',
        name: '草屬性',
        zhPairs: [['草','ㄘㄠˇ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']],
        strongAgainst: ['water', 'rock'],
        moves: [
          { id: 'grass_high', name: '陽光烈焰', zhPairs: [['陽','ㄧㄤˊ'], ['光','ㄍㄨㄤ'], ['烈','ㄌㄧㄝˋ'], ['焰','ㄧㄢˋ']], power: 100, high: true },
          { id: 'grass_low',  name: '藤鞭',     zhPairs: [['藤','ㄊㄥˊ'], ['鞭','ㄅㄧㄢ']], power: 50, high: false }
        ]
      },
      {
        id: 'electric',
        icon: '⚡',
        name: '電屬性',
        zhPairs: [['電','ㄉㄧㄢˋ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']],
        strongAgainst: ['water', 'flying'],
        moves: [
          { id: 'electric_high', name: '十萬伏特', zhPairs: [['十','ㄕˊ'], ['萬','ㄨㄢˋ'], ['伏','ㄈㄨˊ'], ['特','ㄊㄜˋ']], power: 100, high: true },
          { id: 'electric_low',  name: '電擊',     zhPairs: [['電','ㄉㄧㄢˋ'], ['擊','ㄐㄧˊ']], power: 50, high: false }
        ]
      }
    ];

    const TRAINER_OPPONENT_ARCHETYPES = [
      { oppType: 'grass',  icon: '🌿', label: '草屬性',   zhPairs: [['草','ㄘㄠˇ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']], counterType: 'fire' },
      { oppType: 'fire',   icon: '🔥', label: '火屬性',   zhPairs: [['火','ㄏㄨㄛˇ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']], counterType: 'water' },
      { oppType: 'flying', icon: '🪽', label: '飛行屬性', zhPairs: [['飛','ㄈㄟ'], ['行','ㄒㄧㄥˊ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']], counterType: 'electric' },
      { oppType: 'rock',   icon: '🪨', label: '岩石屬性', zhPairs: [['岩','ㄧㄢˊ'], ['石','ㄕˊ'], ['屬','ㄕㄨˇ'], ['性','ㄒㄧㄥˋ']], counterType: 'grass' }
    ];

    const TYPE_POKEMON_POOLS = {
      fire:     { kanto: ['4','5','6','37','38','58','59','77','78','126','136','146'], johto: ['155','156','157','218','219','228','229','240','244','250'], hoenn: ['255','256','257','322','323','324'], paldea: ['909','910','911','936','937','952','1004','1020'] },
      water:    { kanto: ['7','8','9','54','55','60','61','86','90','98','116','120','131','134'], johto: ['158','159','160','170','183','184','186','194','195','223','224','245'], hoenn: ['258','259','260','272','319','321','340','342','350','365','382'], paldea: ['912','913','914','964','977','978','991','1009'] },
      grass:    { kanto: ['1','2','3','43','44','45','69','70','71','102','103','114'], johto: ['152','153','154','182','187','188','189','191','192','251'], hoenn: ['252','253','254','272','275','286','332','357'], paldea: ['906','907','908','930','947','952','986','1017','1019'] },
      electric: { kanto: ['25','26','81','82','100','101','125','135','145'], johto: ['172','179','180','181','239','243'], hoenn: ['309','310','311','312'], paldea: ['921','922','923','939','941','992','1008','1021'] },
      flying:   { kanto: ['16','17','18','21','22','83','84','85'], johto: ['163','164','176','177','178','198','227'], hoenn: ['276','277','278','279','333','334','357','373','384'], paldea: ['931','940','941','962','973','993'] },
      rock:     { kanto: ['74','75','76','95','111','112'], johto: ['185','208','246','247','248'], hoenn: ['299','304','305','306','337','338','348','377'], paldea: ['932','933','934','950','970','995','1022'] }
    };

    function renderPhraseWithZhuyin(pairs, compact = true) {
      const fake = {
        len: pairs.length,
        chars: pairs.map(([ch, zh]) => {
          const toneMatch = zh.match(/[ˊˇˋ˙]/);
          const tone = toneMatch ? toneMatch[0] : '';
          const syms = Array.from(zh.replace(/[ˊˇˋ˙]/g, ''));
          return { ch, syms, tone };
        })
      };
      return renderWordWithZhuyin(fake, compact);
    }

    // 部首／屬性歸類表（對應 506 隻關都＋城都＋豐緣＋帕底亞寶可夢）
    const RADICAL_GROUPS = [
      { id: 'fire',  icon: '🔥', label: '火部・火焰', chars: /[火焰熔炎燃]/ },
      { id: 'water', icon: '💧', label: '水部・海洋', chars: /[水海沼冰]/ },
      { id: 'grass', icon: '🌿', label: '草部・花葉', chars: /[草花葉芽樹藤葵]/ },
      { id: 'bug',   icon: '🐛', label: '蟲部・昆蟲', chars: /[蟲蛹蝶蜂蛛蛾螳螂蜓]/ },
      { id: 'fish',  icon: '🐟', label: '魚部・魚類', chars: /[魚鯉]/ },
      { id: 'bird',  icon: '🐦', label: '鳥部・飛禽', chars: /[鳥雀鴨鴉鷹鳳]/ },
      { id: 'rock',  icon: '🪨', label: '石部・岩石', chars: /[石岩鋼鐵]/ }
    ];

    // 三階段進化家族（關都＋城都＋豐緣＋帕底亞）
    const EVOLVE_CHAINS = {
      kanto: [
        ['1', '2', '3'], ['4', '5', '6'], ['7', '8', '9'], ['10', '11', '12'],
        ['16', '17', '18'], ['60', '61', '62'], ['66', '67', '68'],
        ['74', '75', '76'], ['92', '93', '94'], ['147', '148', '149']
      ],
      johto: [
        ['152', '153', '154'], ['155', '156', '157'], ['158', '159', '160'],
        ['187', '188', '189'], ['246', '247', '248']
      ],
      hoenn: [
        ['252', '253', '254'], ['255', '256', '257'], ['258', '259', '260'],
        ['280', '281', '282'], ['304', '305', '306'], ['371', '372', '373'], ['374', '375', '376']
      ],
      paldea: [
        ['906', '907', '908'], ['909', '910', '911'], ['912', '913', '914'],
        ['932', '933', '934'], ['957', '958', '959'], ['996', '997', '998']
      ]
    };

    // 形近字干擾對照表（供 Mode 7 抓出錯別字）
    const CONFUSABLE_CHAR_MAP = {
      '皮': '波', '波': '皮', '火': '大', '大': '太', '小': '少', '龍': '龐',
      '龜': '電', '電': '雷', '雷': '電', '丘': '兵', '布': '市', '王': '玉',
      '鳥': '烏', '烏': '鳥', '鴨': '鴉', '鴉': '鴨', '石': '右', '草': '早',
      '花': '化', '鼠': '鼻', '猴': '候', '狗': '拘', '貓': '描', '魚': '角',
      '角': '用', '貝': '見', '鬼': '兔', '蛋': '誕', '牛': '午', '馬': '鳥',
      '羊': '半', '豬': '賭', '鹿': '塵', '犬': '大', '力': '刀', '白': '自',
      '金': '全', '水': '冰', '土': '士', '日': '目', '月': '用', '人': '入',
      '口': '日', '子': '了', '天': '夫', '山': '出', '風': '鳳', '鳳': '風',
      '星': '早', '海': '梅', '毛': '手', '手': '毛', '頭': '頁', '尾': '毛',
      '舌': '古', '嘴': '咀', '刺': '剌', '毒': '每', '臭': '自', '怪': '性',
      '魔': '磨', '夢': '暮', '幻': '幼', '超': '起', '快': '塊', '巨': '臣',
      '鐵': '銀', '鋼': '剛', '炎': '火', '光': '先', '暗': '音', '黑': '墨',
      '綠': '緣', '藍': '籃', '葉': '業', '蟲': '虫', '蜂': '峰', '球': '求',
      '比': '北', '卡': '下', '伊': '尹', '胖': '伴', '丁': '下', '喵': '苗',
      '獸': '單', '蛙': '娃', '種': '重', '尼': '泥', '傑': '杰',
      '拉': '位', '達': '遠', '克': '兄', '斯': '期', '基': '其', '洛': '落',
      '亞': '惡', '時': '明', '熊': '能', '象': '像', '鷹': '應', '鱷': '愕'
    };

    const sessionLabWrongIds = new Set();

    const labState = {
      modeId: null,
      step: 0,
      total: 6,
      score: 0,
      mistakes: 0,
      partner: null,
      enemy: null,
      enemyHp: 100,
      playerHp: 100,
      subPhase: 0, // 用於多階段模式（收服、拼字、錯別字、雙打、寶可夢中心）
      spellProgress: 0,
      typoIndex: -1,
      typoFakeChar: '',
      doubleEnemies: [],
      doubleMatched: new Set(),
      doubleSelectedEnemyId: null,
      evolveChain: [],
      evolveStage: 0,
      gymBadgesEarned: 0,
      centerQueue: [],
      busy: false
    };

    function renderLabModesGrid() {
      if (!els.labModesGrid) return;
      els.labModesGrid.innerHTML = LAB_MODES.map(m => `
        <button type="button" data-lab-mode="${m.id}"
          class="option-card min-h-[86px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] hover:border-[var(--primary)] cursor-pointer flex flex-col items-center justify-center text-center gap-1 shadow-xs">
          <span class="text-2xl sm:text-3xl leading-none" aria-hidden="true">${m.icon}</span>
          <span class="text-sm font-black leading-tight">${m.name}</span>
          <span class="text-xs font-bold text-[var(--primary)]">${m.tag}</span>
        </button>
      `).join('');

      els.labModesGrid.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          withTransitionLock(() => {
            playStartSound();
            startBattleLab(btn.dataset.labMode);
          });
        });
      });
    }

    function labPickSameLenOptions(target, count, preferSimilar = false) {
      const regIdx = REGION_INDEX[state.activeRegion] || REGION_INDEX.kanto;
      const exclude = new Set([target.id]);
      let pool = (regIdx.byLen.get(target.len) || regIdx.pool).filter(p => !exclude.has(p.id));
      let distractors = [];
      if (preferSimilar) {
        const targetChars = new Set(Array.from(target.name));
        const shared = shuffle(pool.filter(p => Array.from(p.name).some(ch => targetChars.has(ch))));
        distractors.push(...shared.slice(0, count - 1));
        distractors.forEach(d => exclude.add(d.id));
      }
      if (distractors.length < count - 1) {
        const rest = shuffle(pool.filter(p => !exclude.has(p.id)));
        distractors.push(...rest.slice(0, count - 1 - distractors.length));
        distractors.forEach(d => exclude.add(d.id));
      }
      if (distractors.length < count - 1) {
        const anyPool = shuffle(regIdx.pool.filter(p => !exclude.has(p.id)));
        distractors.push(...anyPool.slice(0, count - 1 - distractors.length));
      }
      return shuffle([target, ...distractors]);
    }

    function hpColorFor(hp) {
      return hp > 50 ? '#22c55e' : (hp > 25 ? '#f59e0b' : '#ef4444');
    }

    function labHpBarHtml(label, hp, isEnemy = true) {
      const clamped = Math.max(0, Math.min(100, hp));
      return `
        <div class="flex-1 min-w-0 max-w-[230px] space-y-1 ${isEnemy ? 'text-left' : 'text-right'}">
          <div class="text-xs sm:text-sm font-black truncate">${label}</div>
          <div class="w-full h-4 rounded-full border-2 border-[var(--border)] overflow-hidden" style="background:rgba(100,116,139,0.28);">
            <div class="h-full transition-all duration-500 rounded-full" style="width:${clamped}%;background-color:${hpColorFor(clamped)};"></div>
          </div>
        </div>`;
    }

    function clearLabDialogueTimers() {
      if (!Array.isArray(labState.dialogueTimers)) labState.dialogueTimers = [];
      labState.dialogueTimers.forEach(t => clearTimeout(t));
      labState.dialogueTimers = [];
      if (labState.safari && labState.safari.rafId) {
        cancelAnimationFrame(labState.safari.rafId);
        labState.safari.rafId = null;
      }
      if (labState.pogo && labState.pogo.rafId) {
        cancelAnimationFrame(labState.pogo.rafId);
        labState.pogo.rafId = null;
      }
      document.getElementById('pogo-dex-reveal')?.remove();
    }

    function setLabBanner(text, tone = 'neutral') {
      els.labBanner.classList.remove('hidden');
      els.labBanner.textContent = text;
      const base = 'my-1.5 px-4 py-2 rounded-2xl border-2 text-center text-sm sm:text-base font-black transition-all ';
      if (tone === 'good') els.labBanner.className = base + 'bg-[var(--secondary)] border-[var(--success)] text-[var(--success)]';
      else if (tone === 'warn') els.labBanner.className = base + 'bg-[var(--secondary)] border-[var(--error)] text-[var(--error)]';
      else els.labBanner.className = base + 'bg-[var(--secondary)] border-[var(--border)] text-[var(--foreground)]';
    }

    function setBottomDialogueBox(text, tone = 'neutral', showCaret = false) {
      els.labBanner.classList.add('hidden');
      const borderCls = tone === 'good'
        ? 'border-[var(--success)] text-[var(--success)]'
        : (tone === 'warn' ? 'border-[var(--error)] text-[var(--error)]' : 'border-[var(--primary)] text-[var(--foreground)]');
      els.labControls.innerHTML = `
        <div class="min-h-[168px] w-full px-6 py-5 rounded-3xl border-4 ${borderCls} bg-[var(--card)] shadow-md flex items-center justify-between gap-4 animate-pop">
          <div class="flex-1 text-left sm:text-center text-xl sm:text-2xl font-black leading-relaxed">${text}</div>
          ${showCaret ? '<span class="text-xl animate-bounce shrink-0 opacity-80" aria-hidden="true">▼</span>' : ''}
        </div>`;
    }

    function playDialogueSequence(steps, onComplete) {
      clearLabDialogueTimers();
      const runStep = (idx) => {
        if (idx >= steps.length) {
          if (onComplete) onComplete();
          return;
        }
        const st = steps[idx];
        const hasMore = idx < steps.length - 1;
        setBottomDialogueBox(st.text, st.tone || 'neutral', hasMore);
        if (typeof st.onShow === 'function') st.onShow();
        const tid = setTimeout(() => runStep(idx + 1), st.durationMs || 2200);
        labState.dialogueTimers.push(tid);
      };
      runStep(0);
    }

    function updateLabHud() {
      const m = LAB_MODES.find(x => x.id === labState.modeId);
      els.labModeBadge.textContent = m ? `${m.icon} ${m.name}` : '🧪 實驗模式';
      if (labState.modeId === 'pogo_catch' && labState.pogo) {
        const cnt = labState.pogo.caughtList.length;
        els.labCounter.textContent = `已收服 ${cnt} 隻`;
        els.labProgressBar.style.width = `${Math.min(100, cnt * 20)}%`;
      } else if (labState.modeId === 'safari_catch' && labState.safari) {
        const cnt = labState.safari.caughtList.length;
        els.labCounter.textContent = `已收服 ${cnt} 隻`;
        els.labProgressBar.style.width = `${Math.min(100, cnt * 20)}%`;
      } else {
        const shownStep = Math.min(labState.step + 1, labState.total);
        els.labCounter.textContent = `${shownStep} / ${labState.total}`;
        els.labProgressBar.style.width = `${Math.round((labState.step / Math.max(1, labState.total)) * 100)}%`;
      }
      els.viewBattleLab.classList.toggle('hide-zhuyin', !state.showZhuyin);
      if (els.btnLabSound) els.btnLabSound.textContent = state.soundEnabled ? '🔊' : '🔇';
    }

    function startBattleLab(modeId) {
      clearLabDialogueTimers();
      const regIdx = REGION_INDEX[state.activeRegion] || REGION_INDEX.kanto;
      labState.modeId = modeId;
      labState.step = 0;
      labState.score = 0;
      labState.mistakes = 0;
      labState.playerHp = 100;
      labState.busy = false;
      labState.gymBadgesEarned = 0;
      const defaultPartnerId = state.activeRegion === 'johto'
        ? '172'
        : (state.activeRegion === 'hoenn' ? '258' : (state.activeRegion === 'paldea' ? '906' : '25'));
      labState.partner = POKEMON_BY_ID.get(defaultPartnerId) || regIdx.pool[0];

      // 依模式設定總回合數
      labState.trainerBattle = null;
      labState.mewBattle = null;
      labState.safari = null;
      labState.pogo = null;
      if (modeId === 'pogo_catch') {
        initPogoCatch();
        labState.total = 5;
      } else if (modeId === 'safari_catch') {
        initSafariCatch();
        labState.total = 5;
      } else if (modeId === 'moves4') {
        initTrainerBattle();
        labState.total = 3; // 擊敗對手訓練家全部 3 隻寶可夢
      } else if (modeId === 'mew_battle') {
        initMewBattle();
        labState.total = 6; // 夢幻 1 隻對戰對手 6 隻寶可夢
      } else if (modeId === 'evolve') {
        const chains = state.activeRegion === 'all'
          ? [...EVOLVE_CHAINS.kanto, ...EVOLVE_CHAINS.johto, ...EVOLVE_CHAINS.hoenn, ...EVOLVE_CHAINS.paldea]
          : (EVOLVE_CHAINS[state.activeRegion] || EVOLVE_CHAINS.kanto);
        labState.evolveChain = chains[Math.floor(Math.random() * chains.length)];
        labState.evolveStage = 0;
        labState.partner = POKEMON_BY_ID.get(labState.evolveChain[0]);
        labState.total = 6; // 每 2 題進化一次（共 3 階）
      } else if (modeId === 'gym') {
        labState.total = 8; // 4 座道館 × 2 題
      } else if (modeId === 'center') {
        const wrongList = Array.from(sessionLabWrongIds).map(id => POKEMON_BY_ID.get(id)).filter(Boolean);
        labState.centerQueue = wrongList.length > 0 ? shuffle(wrongList).slice(0, 5) : shuffle(regIdx.pool).slice(0, 4);
        labState.total = labState.centerQueue.length;
      } else {
        labState.total = 5;
      }

      els.labGymBadges.classList.toggle('hidden', modeId !== 'gym');
      showScreen('lab', 'right');
      loadNextLabTurn();
    }

    function pickPokemonForType(typeId, usedIds) {
      const poolObj = TYPE_POKEMON_POOLS[typeId] || TYPE_POKEMON_POOLS.fire;
      const rawIds = state.activeRegion === 'all'
        ? [...poolObj.kanto, ...poolObj.johto, ...poolObj.hoenn, ...poolObj.paldea]
        : (poolObj[state.activeRegion] || poolObj.kanto);
      const candidates = shuffle(rawIds.map(id => POKEMON_BY_ID.get(id)).filter(p => p && !usedIds.has(p.id)));
      const chosen = candidates[0] || POKEMON_BY_ID.get(rawIds[0]) || POKEMON_BY_ID.get('25');
      if (chosen) usedIds.add(chosen.id);
      return chosen;
    }

    function initTrainerBattle() {
      const usedIds = new Set();
      // 選出 3 個不同弱點的對手屬性，確保對手每一隻都對我方為弱屬且每招限用一次也不會卡關
      const archetypes = shuffle(TRAINER_OPPONENT_ARCHETYPES).slice(0, 3);
      const enemyTeam = archetypes.map(arch => ({
        pokemon: pickPokemonForType(arch.oppType, usedIds),
        typeId: arch.oppType,
        typeIcon: arch.icon,
        typeLabel: arch.label,
        typeZhPairs: arch.zhPairs,
        counterType: arch.counterType,
        hp: 100
      }));
      const playerTeam = archetypes.map(arch => {
        const tObj = TRAINER_ATTACK_TYPES.find(t => t.id === arch.counterType) || TRAINER_ATTACK_TYPES[0];
        return {
          pokemon: pickPokemonForType(arch.counterType, usedIds),
          typeId: tObj.id,
          typeIcon: tObj.icon,
          typeLabel: tObj.name,
          hp: 100
        };
      });
      labState.trainerBattle = {
        enemyTeam,
        playerTeam,
        enemyIndex: 0,
        playerIndex: 0,
        usedMoves: new Set(),
        selectedTypeId: null,
        moveOrders: {}
      };
      // 預先洗牌各屬性的兩招左右順序（讓小朋友要讀招式名與威力）
      TRAINER_ATTACK_TYPES.forEach(t => {
        labState.trainerBattle.moveOrders[t.id] = shuffle(t.moves);
      });
    }

    function renderTeamBallsHtml(team, activeIdx) {
      return `<div class="flex items-center gap-1" aria-label="隊伍剩餘數量">${team.map((m, i) => {
        const alive = m.hp > 0;
        const ring = i === activeIdx && alive ? 'ring-2 ring-[var(--primary)] rounded-full' : '';
        return `<span class="text-sm leading-none ${ring} ${alive ? '' : 'opacity-30 grayscale'}">${alive ? '🔴' : '⚪'}</span>`;
      }).join('')}</div>`;
    }

    function renderTrainerBattleScene() {
      const tb = labState.trainerBattle;
      if (!tb) return;
      els.labBanner.classList.add('hidden');
      const curEnemy = tb.enemyTeam[tb.enemyIndex];
      const curPlayer = tb.playerTeam[tb.playerIndex];
      labState.enemy = curEnemy.pokemon;
      labState.partner = curPlayer.pokemon;
      labState.enemyHp = curEnemy.hp;
      labState.playerHp = curPlayer.hp;

      const enemyBalls = renderTeamBallsHtml(tb.enemyTeam, tb.enemyIndex);
      const playerBalls = renderTeamBallsHtml(tb.playerTeam, tb.playerIndex);

      els.labEnemyZone.innerHTML = `
        <div class="flex-1 min-w-0 max-w-[270px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] px-3.5 py-2.5 shadow-sm space-y-1.5 text-left">
          <div class="flex items-center justify-between gap-2">
            ${enemyBalls}
            <span class="px-1.5 py-0.5 rounded-md bg-[var(--card)] border border-[var(--border)] text-[11px] font-black">${curEnemy.typeIcon} ${curEnemy.typeLabel}</span>
          </div>
          <div class="flex items-baseline justify-between gap-2">
            <span class="text-sm sm:text-base font-black truncate">${curEnemy.pokemon.name}</span>
            <span class="text-xs sm:text-sm font-black tabular-nums shrink-0 opacity-85">Lv.50</span>
          </div>
          <div class="flex items-center gap-1.5">
            <span class="text-[10px] font-black px-1.5 py-0.5 rounded bg-amber-400 text-slate-950 leading-none shrink-0">HP</span>
            <div class="flex-1 h-3.5 rounded-full border border-[var(--border)] overflow-hidden" style="background:rgba(100,116,139,0.32);">
              <div id="tb-enemy-hp-bar" class="h-full transition-all duration-700 rounded-full" style="width:${Math.max(0, Math.min(100, curEnemy.hp))}%;background-color:${hpColorFor(curEnemy.hp)};"></div>
            </div>
          </div>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button id="btn-tb-speak-enemy" type="button" aria-label="念出對手屬性"
            class="min-w-[64px] min-h-[64px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-2xl cursor-pointer flex items-center justify-center">🔊</button>
          <img id="lab-enemy-img" src="${curEnemy.pokemon.img}" alt="${curEnemy.pokemon.name}" class="poke-img w-24 h-24 sm:w-28 sm:h-28 object-contain" />
        </div>`;

      els.labPlayerZone.innerHTML = `
        <div class="flex items-center gap-2 shrink-0">
          <img id="lab-player-img" src="${curPlayer.pokemon.img}" alt="${curPlayer.pokemon.name}" class="poke-img w-20 h-20 sm:w-24 sm:h-24 object-contain" />
        </div>
        <div class="flex-1 min-w-0 max-w-[270px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] px-3.5 py-2.5 shadow-sm space-y-1.5">
          <div class="flex items-center justify-between gap-2">
            <span class="px-1.5 py-0.5 rounded-md bg-[var(--card)] border border-[var(--border)] text-[11px] font-black">${curPlayer.typeIcon} ${curPlayer.typeLabel}</span>
            ${playerBalls}
          </div>
          <div class="flex items-baseline justify-between gap-2">
            <span class="text-sm sm:text-base font-black truncate">${curPlayer.pokemon.name}</span>
            <span class="text-xs sm:text-sm font-black tabular-nums shrink-0 opacity-85">Lv.50</span>
          </div>
          <div class="flex items-center gap-1.5">
            <span class="text-[10px] font-black px-1.5 py-0.5 rounded bg-amber-400 text-slate-950 leading-none shrink-0">HP</span>
            <div class="flex-1 h-3.5 rounded-full border border-[var(--border)] overflow-hidden" style="background:rgba(100,116,139,0.32);">
              <div id="tb-player-hp-bar" class="h-full transition-all duration-700 rounded-full" style="width:${Math.max(0, Math.min(100, curPlayer.hp))}%;background-color:${hpColorFor(curPlayer.hp)};"></div>
            </div>
          </div>
          <div id="tb-player-hp-text" class="text-right text-xs font-black tabular-nums opacity-85">${Math.max(0, Math.min(100, curPlayer.hp))} / 100</div>
        </div>`;

      const speakBtn = document.getElementById('btn-tb-speak-enemy');
      if (speakBtn) {
        speakBtn.addEventListener('click', () => {
          speakText(`對手是${curEnemy.typeLabel}的${curEnemy.pokemon.name}`);
        });
      }
    }

    function updateTrainerHpBar(barId, hp) {
      const bar = document.getElementById(barId);
      const clamped = Math.max(0, Math.min(100, hp));
      if (bar) {
        bar.style.width = `${clamped}%`;
        bar.style.backgroundColor = hpColorFor(clamped);
      }
      if (barId === 'tb-player-hp-bar') {
        const txt = document.getElementById('tb-player-hp-text');
        if (txt) txt.textContent = `${clamped} / 100`;
      }
    }

    function spawnElementalVfx(typeId = 'electric', target = 'enemy', isBig = false) {
      if (!els.labArenaBox) return;
      const themes = {
        fire:     { flash: 'rgba(230,40,41,0.45)',  ring: '#E62829', center: '<span style="font-size:4rem;line-height:1;">🔥</span>', particles: ['🔥','💥','✨','🔥','☄️'] },
        water:    { flash: 'rgba(41,128,239,0.45)', ring: '#2980EF', center: '<span style="font-size:4rem;line-height:1;">🌊</span>', particles: ['💧','🌊','💦','✨','🫧'] },
        grass:    { flash: 'rgba(63,161,41,0.45)',  ring: '#3FA129', center: '<span style="font-size:4rem;line-height:1;">🌿</span>', particles: ['🌿','🍃','🌱','✨','🍀'] },
        electric: {
          flash: 'rgba(250,192,0,0.50)',
          ring: '#FAC000',
          center: '<svg width="84" height="96" viewBox="0 0 64 76" aria-hidden="true"><polygon points="38,2 10,42 30,42 22,74 54,32 34,32" fill="#facc15" stroke="#ca8a04" stroke-width="3" stroke-linejoin="round"/></svg>',
          particles: ['⚡','✨','💥','⚡','🌟']
        },
        ice:      { flash: 'rgba(61,206,243,0.46)', ring: '#3DCEF3', center: '<span style="font-size:4rem;line-height:1;">❄️</span>', particles: ['❄️','🧊','✨','💎','❄️'] },
        fighting: { flash: 'rgba(255,128,0,0.46)',  ring: '#FF8000', center: '<span style="font-size:4rem;line-height:1;">🥊</span>', particles: ['💥','🥊','⚡','✨','🔥'] },
        flying:   { flash: 'rgba(129,185,239,0.45)',ring: '#81B9EF', center: '<span style="font-size:4rem;line-height:1;">🌪️</span>', particles: ['💨','🪽','🌪️','✨','💨'] },
        ground:   { flash: 'rgba(145,81,33,0.46)',  ring: '#915121', center: '<span style="font-size:4rem;line-height:1;">🏔️</span>', particles: ['🪨','💥','🏜️','✨','⚡'] },
        rock:     { flash: 'rgba(175,169,129,0.48)',ring: '#AFA981', center: '<span style="font-size:4rem;line-height:1;">🪨</span>', particles: ['🪨','💥','✨','🪨','⛰️'] },
        psychic:  { flash: 'rgba(239,65,121,0.46)', ring: '#EF4179', center: '<span style="font-size:4rem;line-height:1;">🔮</span>', particles: ['🔮','✨','💫','🌟','💖'] },
        bug:      { flash: 'rgba(145,161,25,0.46)', ring: '#91A119', center: '<span style="font-size:4rem;line-height:1;">🦋</span>', particles: ['✨','🌿','💫','🐝','💥'] },
        ghost:    { flash: 'rgba(112,65,112,0.48)', ring: '#704170', center: '<span style="font-size:4rem;line-height:1;">👻</span>', particles: ['👻','🟣','✨','💫','🌙'] },
        poison:   { flash: 'rgba(145,65,203,0.46)', ring: '#9141CB', center: '<span style="font-size:4rem;line-height:1;">🟣</span>', particles: ['🫧','🟣','✨','💥','💜'] },
        dragon:   { flash: 'rgba(80,96,225,0.48)',  ring: '#5060E1', center: '<span style="font-size:4rem;line-height:1;">🐉</span>', particles: ['🐉','💥','✨','🌟','⚡'] }
      };
      const fx = themes[typeId] || themes.electric;

      const arenaRect = els.labArenaBox.getBoundingClientRect();
      const targetEl = document.getElementById(target === 'player' ? 'lab-player-img' : 'lab-enemy-img');
      let cx = target === 'player' ? arenaRect.width * 0.18 : arenaRect.width * 0.80;
      let cy = target === 'player' ? arenaRect.height * 0.78 : arenaRect.height * 0.26;
      if (targetEl && arenaRect.width > 0) {
        const tRect = targetEl.getBoundingClientRect();
        cx = (tRect.left - arenaRect.left) + tRect.width / 2;
        cy = (tRect.top - arenaRect.top) + tRect.height / 2;
      }

      const overlay = document.createElement('div');
      overlay.className = 'vfx-overlay';
      const count = isBig ? 12 : 7;
      const radius = isBig ? 98 : 66;

      let particlesHtml = '';
      for (let i = 0; i < count; i++) {
        const angle = (Math.PI * 2 * i) / count + (Math.random() * 0.35 - 0.17);
        const dist = radius * (0.7 + Math.random() * 0.55);
        const tx = Math.round(Math.cos(angle) * dist);
        const ty = Math.round(Math.sin(angle) * dist);
        const rot = Math.round(Math.random() * 140 - 70);
        const sym = fx.particles[i % fx.particles.length];
        particlesHtml += `<span class="vfx-particle" style="left:${cx}px;top:${cy}px;--tx:${tx}px;--ty:${ty}px;--rot:${rot}deg;font-size:${isBig ? '2.2rem' : '1.65rem'};">${sym}</span>`;
      }

      overlay.innerHTML = `
        <div class="vfx-flash" style="background:radial-gradient(circle at ${cx}px ${cy}px, ${fx.flash} 0%, transparent 70%);"></div>
        <div class="vfx-ring ${isBig ? 'vfx-ring-big' : ''}" style="left:${cx}px;top:${cy}px;border-color:${fx.ring};box-shadow:0 0 24px ${fx.ring};"></div>
        <div class="vfx-center-fx" style="left:${cx}px;top:${cy}px;">${fx.center}</div>
        ${particlesHtml}`;

      els.labArenaBox.appendChild(overlay);
      setTimeout(() => overlay.remove(), 1400);
    }

    function triggerEnemyAttackAnim(onDone = null, typeId = 'rock', delayMs = 1750) {
      const pImg = document.getElementById('lab-player-img');
      const eImg = document.getElementById('lab-enemy-img');
      if (eImg) { eImg.classList.remove('anim-enemy-lunge'); void eImg.offsetWidth; eImg.classList.add('anim-enemy-lunge'); }
      if (pImg) { pImg.classList.remove('anim-hit'); void pImg.offsetWidth; pImg.classList.add('anim-hit'); }
      spawnElementalVfx(typeId, 'player', false);
      playWrongSound();
      if (onDone) setTimeout(onDone, delayMs);
    }

    function finishTrainerDefeat() {
      labState.busy = true;
      els.labEnemyZone.innerHTML = `
        <div class="w-full flex flex-col items-center justify-center gap-2 py-2 text-center">
          <div class="text-5xl">💪</div>
          <div class="text-xl sm:text-2xl font-black">差一點點就贏了！</div>
        </div>`;
      setLabBanner('我方 3 隻寶可夢都累了，休息一下再挑戰訓練家吧！', 'warn');
      els.labPlayerZone.innerHTML = '';
      els.labControls.innerHTML = `
        <div class="grid grid-cols-2 gap-3">
          <button id="btn-lab-replay" type="button"
            class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base sm:text-lg font-black cursor-pointer shadow-md flex items-center justify-center gap-2">
            <span class="text-2xl leading-none">🚀</span><span>再挑戰一次</span>
          </button>
          <button id="btn-lab-home" type="button"
            class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-base sm:text-lg font-black cursor-pointer shadow-sm flex items-center justify-center gap-2">
            <span class="text-2xl leading-none">🏠</span><span>回首頁</span>
          </button>
        </div>`;
      document.getElementById('btn-lab-replay').addEventListener('click', () => startBattleLab('moves4'));
      document.getElementById('btn-lab-home').addEventListener('click', () => { playSelectSound(); showScreen('home', 'left'); });
    }

    function renderTrainerBattleControls() {
      const tb = labState.trainerBattle;
      if (!tb) return;
      const curEnemy = tb.enemyTeam[tb.enemyIndex];

      // 階段一：選擇屬性（純國字＋注音，不靠顏色/圖示猜答案）
      if (!tb.selectedTypeId) {
        els.labControls.innerHTML = `
          <div class="space-y-2">
            <div class="text-center text-xs sm:text-sm font-black opacity-80">步驟 1：看字選出剋制「${curEnemy.typeLabel}」的屬性</div>
            <div class="grid grid-cols-2 gap-3">
              ${TRAINER_ATTACK_TYPES.map(t => {
                const remain = t.moves.filter(m => !tb.usedMoves.has(m.id)).length;
                const exhausted = remain === 0;
                return `
                  <button type="button" data-tb-type="${t.id}" ${exhausted ? 'disabled' : ''}
                    class="tb-type-btn min-h-[72px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] ${exhausted ? 'opacity-40 cursor-not-allowed' : 'hover:border-[var(--primary)] cursor-pointer'} flex flex-col items-center justify-center gap-1 shadow-sm">
                    <div class="flex items-center justify-center">${renderPhraseWithZhuyin(t.zhPairs, true)}</div>
                    <span class="text-xs font-extrabold ${exhausted ? 'text-[var(--error)]' : 'opacity-70'}">${exhausted ? '招式已用完' : `剩 ${remain} 招可用`}</span>
                  </button>`;
              }).join('')}
            </div>
          </div>`;

        els.labControls.querySelectorAll('.tb-type-btn').forEach(btn => {
          btn.addEventListener('click', () => {
            if (labState.busy || btn.disabled) return;
            const chosen = TRAINER_ATTACK_TYPES.find(t => t.id === btn.dataset.tbType);
            if (!chosen) return;
            playSelectSound();
            speakText(chosen.name);
            tb.selectedTypeId = chosen.id;
            renderTrainerBattleControls();
          });
        });
        return;
      }

      // 階段二：列出該屬性的 2 個招式（不顯示威力，讓小朋友認字並從對戰體會招式強弱）
      const selectedType = TRAINER_ATTACK_TYPES.find(t => t.id === tb.selectedTypeId);
      const moves = tb.moveOrders[selectedType.id] || selectedType.moves;
      els.labControls.innerHTML = `
        <div class="space-y-2.5">
          <div class="text-center text-xs sm:text-sm font-black opacity-80">步驟 2：選出「${selectedType.name}」的招式（每招只能用一次）</div>
          <div class="grid grid-cols-2 gap-3">
            ${moves.map(mv => {
              const used = tb.usedMoves.has(mv.id);
              return `
                <button type="button" data-tb-move="${mv.id}" ${used ? 'disabled' : ''}
                  class="tb-move-btn min-h-[82px] p-3 rounded-2xl border-2 ${used ? 'border-[var(--border)] bg-[var(--secondary)] opacity-40 cursor-not-allowed' : 'border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer'} flex flex-col items-center justify-center gap-1.5 shadow-sm">
                  <div class="flex items-center justify-center ${used ? 'line-through' : ''}">${renderPhraseWithZhuyin(mv.zhPairs, true)}</div>
                  <span class="text-xs font-black ${used ? 'text-[var(--error)]' : 'opacity-70'}">${used ? '已使用' : '可用 1 次'}</span>
                </button>`;
            }).join('')}
          </div>
          <div class="flex justify-center">
            <button id="btn-tb-back-type" type="button"
              class="min-h-[64px] px-6 py-2.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm sm:text-base font-black cursor-pointer">
              ⬅️ 重選屬性
            </button>
          </div>
        </div>`;

      document.getElementById('btn-tb-back-type').addEventListener('click', () => {
        if (labState.busy) return;
        playSelectSound();
        tb.selectedTypeId = null;
        renderTrainerBattleControls();
      });

      els.labControls.querySelectorAll('.tb-move-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          if (labState.busy || btn.disabled) return;
          const mv = selectedType.moves.find(m => m.id === btn.dataset.tbMove);
          if (!mv || tb.usedMoves.has(mv.id)) return;
          executeTrainerBattleMove(selectedType, mv);
        });
      });
    }

    function executeTrainerBattleMove(typeObj, moveObj) {
      const tb = labState.trainerBattle;
      if (!tb || labState.busy) return;
      labState.busy = true;
      tb.usedMoves.add(moveObj.id);
      tb.selectedTypeId = null;

      const curEnemy = tb.enemyTeam[tb.enemyIndex];
      const curPlayer = tb.playerTeam[tb.playerIndex];
      const isSuperEffective = typeObj.strongAgainst.includes(curEnemy.typeId);

      // 傷害計算：剋制＋高威力 => 一擊必殺；剋制＋低威力 => 55 傷；非剋制 => 無法一擊必殺
      let damage = 20;
      if (isSuperEffective && moveObj.high) damage = 100;
      else if (isSuperEffective && !moveObj.high) damage = 55;
      else if (!isSuperEffective && moveObj.high) damage = 35;

      curEnemy.hp = Math.max(0, curEnemy.hp - damage);

      if (curEnemy.hp <= 0) {
        state.caughtIds.add(curEnemy.pokemon.id);
        const steps = [
          {
            text: `${curPlayer.pokemon.name} 使出 ${moveObj.name}！`,
            tone: 'neutral',
            durationMs: 2200,
            onShow: () => {
              speakText(`${curPlayer.pokemon.name}使出${moveObj.name}`);
              spawnElementalVfx(typeObj.id, 'enemy', isSuperEffective && moveObj.high);
              triggerAttackAnim(false, null, 0);
            }
          },
          {
            text: isSuperEffective ? '效果絕佳！' : '命中了！',
            tone: 'good',
            durationMs: 2100,
            onShow: () => {
              updateTrainerHpBar('tb-enemy-hp-bar', 0);
              playFanfareSound();
            }
          },
          {
            text: `對手的 ${curEnemy.pokemon.name} 倒下了！`,
            tone: 'good',
            durationMs: 2100,
            onShow: () => {
              const eImg = document.getElementById('lab-enemy-img');
              if (eImg) eImg.classList.add('opacity-25', 'scale-90', 'transition-all', 'duration-500');
              labState.step += 1;
              updateLabHud();
            }
          }
        ];

        const hasNext = tb.enemyIndex + 1 < tb.enemyTeam.length;
        if (hasNext) {
          const nextEnemy = tb.enemyTeam[tb.enemyIndex + 1];
          steps.push({
            text: `對手派出了 ${nextEnemy.pokemon.name}！`,
            tone: 'neutral',
            durationMs: 2100,
            onShow: () => {
              tb.enemyIndex += 1;
              const counterIdx = tb.playerTeam.findIndex(m => m.hp > 0 && m.typeId === nextEnemy.counterType);
              if (counterIdx >= 0) tb.playerIndex = counterIdx;
              if (tb.usedMoves.size >= TRAINER_ATTACK_TYPES.length * 2) tb.usedMoves.clear();
              renderTrainerBattleScene();
              playSelectSound();
            }
          });
        }

        playDialogueSequence(steps, () => {
          if (!hasNext) {
            finishLabSession();
            return;
          }
          labState.busy = false;
          renderTrainerBattleControls();
        });
        return;
      }

      // 沒有一擊必殺 → 下方對話框逐句演出，接著換對手寶可夢攻擊
      if (!isSuperEffective) {
        labState.mistakes += 1;
        sessionLabWrongIds.add(curEnemy.pokemon.id);
      }
      curPlayer.hp = Math.max(0, curPlayer.hp - 50);

      const oppMoveName = (SWITCH_TYPE_CATALOG[curEnemy.typeId] && SWITCH_TYPE_CATALOG[curEnemy.typeId].moveName) || '撞擊';
      const steps = [
        {
          text: `${curPlayer.pokemon.name} 使出 ${moveObj.name}！`,
          tone: 'neutral',
          durationMs: 2200,
          onShow: () => {
            speakText(`${curPlayer.pokemon.name}使出${moveObj.name}`);
            spawnElementalVfx(typeObj.id, 'enemy', false);
            triggerAttackAnim(false, null, 0);
          }
        },
        {
          text: isSuperEffective ? '沒有一擊必殺⋯⋯' : '效果不太好⋯⋯',
          tone: 'warn',
          durationMs: 2100,
          onShow: () => {
            updateTrainerHpBar('tb-enemy-hp-bar', curEnemy.hp);
            playWrongSound();
          }
        },
        {
          text: `對手的 ${curEnemy.pokemon.name} 使出 ${oppMoveName}！`,
          tone: 'warn',
          durationMs: 2200,
          onShow: () => {
            speakText(`${curEnemy.pokemon.name}使出${oppMoveName}`);
            triggerEnemyAttackAnim(null, curEnemy.typeId, 0);
            setTimeout(() => updateTrainerHpBar('tb-player-hp-bar', curPlayer.hp), 250);
          }
        }
      ];

      let nextAliveIdx = -1;
      if (curPlayer.hp <= 0) {
        nextAliveIdx = tb.playerTeam.findIndex(m => m.hp > 0);
        steps.push({
          text: `我方的 ${curPlayer.pokemon.name} 倒下了⋯⋯`,
          tone: 'warn',
          durationMs: 2100,
          onShow: () => {
            const pImg = document.getElementById('lab-player-img');
            if (pImg) pImg.classList.add('opacity-25', 'scale-90', 'transition-all', 'duration-500');
          }
        });
        if (nextAliveIdx >= 0) {
          const nextPlayer = tb.playerTeam[nextAliveIdx];
          steps.push({
            text: `去吧！${nextPlayer.pokemon.name}！`,
            tone: 'neutral',
            durationMs: 2000,
            onShow: () => {
              tb.playerIndex = nextAliveIdx;
              renderTrainerBattleScene();
              playSelectSound();
            }
          });
        }
      }

      playDialogueSequence(steps, () => {
        if (curPlayer.hp <= 0 && nextAliveIdx < 0) {
          finishTrainerDefeat();
          return;
        }
        if (tb.usedMoves.size >= TRAINER_ATTACK_TYPES.length * 2) {
          tb.usedMoves.clear();
        }
        renderTrainerBattleScene();
        labState.busy = false;
        renderTrainerBattleControls();
      });
    }

    // -------------------------------------------------------------------------
    // 夢幻屬性戰（1v6）：我方只有夢幻，對手 6 隻寶可夢；戰前預習 Switch 屬性圖示
    // -------------------------------------------------------------------------
    function pickSwitchTypePokemon(typeId, usedIds) {
      const t = SWITCH_TYPE_CATALOG[typeId] || SWITCH_TYPE_CATALOG.fire;
      const rawIds = state.activeRegion === 'all'
        ? [...t.kanto, ...(t.johto || []), ...(t.hoenn || []), ...(t.paldea || [])]
        : ((t[state.activeRegion] && t[state.activeRegion].length) ? t[state.activeRegion] : t.kanto);
      const candidates = shuffle(rawIds.map(id => POKEMON_BY_ID.get(id)).filter(p => p && p.id !== '151' && !usedIds.has(p.id)));
      const chosen = candidates[0] || POKEMON_BY_ID.get(rawIds[0]) || POKEMON_BY_ID.get('25');
      if (chosen) usedIds.add(chosen.id);
      return chosen;
    }

    function initMewBattle() {
      const usedIds = new Set(['151']);
      const pickedMatchups = shuffle(MEW_MATCHUP_POOL).slice(0, 6);
      const enemyTeam = pickedMatchups.map((m, idx) => ({
        pokemon: pickSwitchTypePokemon(m.oppType, usedIds),
        typeId: m.oppType,
        counterType: m.counterType,
        lv: 60 + idx * 2,
        hp: 100
      }));
      const previewTypes = pickedMatchups.map(m => m.counterType);
      const mew = POKEMON_BY_ID.get('151') || POKEMON_BY_ID.get('25');

      labState.mewBattle = {
        phase: 'preview', // 'preview' | 'battle'
        mew,
        mewHp: 100,
        enemyTeam,
        enemyIndex: 0,
        previewTypes,
        previewIndex: 0,
        currentChoices: []
      };
    }

    function renderMewPreview(autoSpeak = true) {
      const mb = labState.mewBattle;
      if (!mb) return;
      const total = mb.previewTypes.length;
      const idx = mb.previewIndex;
      const typeId = mb.previewTypes[idx];
      const t = SWITCH_TYPE_CATALOG[typeId];
      const isFirst = idx === 0;
      const isLast = idx === total - 1;

      els.labCounter.textContent = `預習 ${idx + 1} / ${total}`;
      els.labProgressBar.style.width = `${Math.round(((idx + 1) / total) * 100)}%`;

      els.labEnemyZone.innerHTML = `
        <div class="w-full flex flex-col items-center justify-center py-2">
          <button id="mew-flashcard-btn" type="button" aria-label="再聽一次${t.fullName}"
            class="w-full max-w-[380px] min-h-[175px] p-5 rounded-3xl border-4 bg-[var(--background)] hover:scale-[1.01] active:scale-[0.98] transition-transform cursor-pointer flex flex-col items-center justify-center gap-3 shadow-md"
            style="border-color:${t.color};">
            <div class="flex items-center justify-center gap-4">
              ${renderSwitchTypeIcon(typeId, 88)}
              <div class="flex items-center justify-center">${renderPhraseWithZhuyin(t.zhPairs, 'xl')}</div>
            </div>
            <div class="flex items-center justify-center gap-2 flex-wrap">
              <span class="px-3 py-1 rounded-full text-sm font-black text-white shadow-xs" style="background:${t.color};">${t.hint}</span>
              <span class="px-3 py-1 rounded-full text-sm font-black bg-[var(--secondary)] border border-[var(--border)]">招式：${t.moveName}</span>
            </div>
          </button>
        </div>`;

      setLabBanner(`📖 夢幻屬性預習（${idx + 1} / ${total}）：記住「${t.fullName}」的圖示與國字！`, 'neutral');
      els.labPlayerZone.innerHTML = '';

      els.labControls.innerHTML = `
        <div class="space-y-3">
          <div class="flex justify-center">
            <button id="btn-mew-replay-voice" type="button"
              class="min-h-[68px] w-full sm:w-auto sm:min-w-[260px] px-7 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-lg font-black cursor-pointer shadow-sm flex items-center justify-center gap-2.5">
              <span class="text-2xl leading-none">🔊</span><span>再聽一次</span>
            </button>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <button id="btn-mew-prev-type" type="button" ${isFirst ? 'disabled' : ''}
              class="min-h-[68px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] ${isFirst ? 'opacity-40 cursor-not-allowed' : 'hover:border-[var(--primary)] cursor-pointer'} text-base sm:text-lg font-black flex items-center justify-center gap-2">
              <span class="text-2xl leading-none">⬅️</span><span>上一個</span>
            </button>
            <button id="btn-mew-next-type" type="button"
              class="min-h-[68px] px-5 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base sm:text-lg font-black cursor-pointer shadow-md flex items-center justify-center gap-2">
              <span class="text-2xl leading-none">${isLast ? '🚀' : '➡️'}</span><span>${isLast ? '夢幻出戰！' : '下一個'}</span>
            </button>
          </div>
        </div>`;

      const speakCurrentType = () => {
        speakText(`${t.fullName}，${t.hint.replace(/・/g, '和')}`);
      };

      if (autoSpeak) {
        clearLabDialogueTimers();
        const tid = setTimeout(speakCurrentType, 220);
        labState.dialogueTimers.push(tid);
      }

      document.getElementById('mew-flashcard-btn').addEventListener('click', () => {
        playSelectSound();
        speakCurrentType();
      });

      document.getElementById('btn-mew-replay-voice').addEventListener('click', () => {
        playSelectSound();
        speakCurrentType();
      });

      document.getElementById('btn-mew-prev-type').addEventListener('click', () => {
        if (mb.previewIndex <= 0) return;
        playSelectSound();
        mb.previewIndex -= 1;
        renderMewPreview(true);
      });

      document.getElementById('btn-mew-next-type').addEventListener('click', () => {
        if (!isLast) {
          playSelectSound();
          mb.previewIndex += 1;
          renderMewPreview(true);
          return;
        }
        playStartSound();
        mb.phase = 'battle';
        labState.busy = true;
        updateLabHud();
        renderMewBattleScene();
        const curEnemy = mb.enemyTeam[mb.enemyIndex];
        playDialogueSequence([
          { text: `對手派出了 ${curEnemy.pokemon.name}！`, tone: 'neutral', durationMs: 2100 }
        ], () => {
          labState.busy = false;
          renderMewBattleControls();
        });
      });
    }

    function renderMewBattleScene() {
      const mb = labState.mewBattle;
      if (!mb) return;
      els.labBanner.classList.add('hidden');
      const curEnemy = mb.enemyTeam[mb.enemyIndex];
      const oppType = SWITCH_TYPE_CATALOG[curEnemy.typeId];
      labState.enemy = curEnemy.pokemon;
      labState.partner = mb.mew;
      labState.enemyHp = curEnemy.hp;
      labState.playerHp = mb.mewHp;

      const enemyBalls = renderTeamBallsHtml(mb.enemyTeam, mb.enemyIndex);

      els.labEnemyZone.innerHTML = `
        <div class="flex-1 min-w-0 max-w-[275px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] px-3.5 py-2.5 shadow-sm space-y-1.5 text-left">
          <div class="flex items-center justify-between gap-2">
            ${enemyBalls}
            <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-[var(--card)] border border-[var(--border)] text-[11px] font-black shrink-0">
              ${renderSwitchTypeIcon(curEnemy.typeId, 18)}
              <span>${oppType.name}</span>
            </span>
          </div>
          <div class="flex items-baseline justify-between gap-2">
            <span class="text-sm sm:text-base font-black truncate">${curEnemy.pokemon.name}</span>
            <span class="text-xs sm:text-sm font-black tabular-nums shrink-0 opacity-85">Lv.${curEnemy.lv || 65}</span>
          </div>
          <div class="flex items-center gap-1.5">
            <span class="text-[10px] font-black px-1.5 py-0.5 rounded bg-amber-400 text-slate-950 leading-none shrink-0">HP</span>
            <div class="flex-1 h-3.5 rounded-full border border-[var(--border)] overflow-hidden" style="background:rgba(100,116,139,0.32);">
              <div id="tb-enemy-hp-bar" class="h-full transition-all duration-700 rounded-full" style="width:${Math.max(0, Math.min(100, curEnemy.hp))}%;background-color:${hpColorFor(curEnemy.hp)};"></div>
            </div>
          </div>
        </div>
        <div class="flex items-center gap-2 shrink-0">
          <button id="btn-mew-speak-enemy" type="button" aria-label="念出對手屬性"
            class="min-w-[64px] min-h-[64px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-2xl cursor-pointer flex items-center justify-center">🔊</button>
          <img id="lab-enemy-img" src="${curEnemy.pokemon.img}" alt="${curEnemy.pokemon.name}" class="poke-img w-24 h-24 sm:w-28 sm:h-28 object-contain" />
        </div>`;

      els.labPlayerZone.innerHTML = `
        <div class="flex items-center gap-2 shrink-0">
          <img id="lab-player-img" src="${mb.mew.img}" alt="夢幻" class="poke-img w-20 h-20 sm:w-24 sm:h-24 object-contain" />
        </div>
        <div class="flex-1 min-w-0 max-w-[275px] rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] px-3.5 py-2.5 shadow-sm space-y-1.5">
          <div class="flex items-baseline justify-between gap-2">
            <span class="text-sm sm:text-base font-black">夢幻</span>
            <span class="text-xs sm:text-sm font-black tabular-nums shrink-0 opacity-85">Lv.100</span>
          </div>
          <div class="flex items-center gap-1.5">
            <span class="text-[10px] font-black px-1.5 py-0.5 rounded bg-amber-400 text-slate-950 leading-none shrink-0">HP</span>
            <div class="flex-1 h-3.5 rounded-full border border-[var(--border)] overflow-hidden" style="background:rgba(100,116,139,0.32);">
              <div id="tb-player-hp-bar" class="h-full transition-all duration-700 rounded-full" style="width:${Math.max(0, Math.min(100, mb.mewHp))}%;background-color:${hpColorFor(mb.mewHp)};"></div>
            </div>
          </div>
          <div id="tb-player-hp-text" class="text-right text-xs font-black tabular-nums opacity-85">${Math.max(0, Math.min(100, mb.mewHp))} / 100</div>
        </div>`;

      const speakBtn = document.getElementById('btn-mew-speak-enemy');
      if (speakBtn) {
        speakBtn.addEventListener('click', () => {
          speakText(`對手是${oppType.fullName}的${curEnemy.pokemon.name}`);
        });
      }
    }

    function renderMewBattleControls() {
      const mb = labState.mewBattle;
      if (!mb) return;
      const curEnemy = mb.enemyTeam[mb.enemyIndex];
      const oppType = SWITCH_TYPE_CATALOG[curEnemy.typeId];

      // 從剛才預習的 6 種屬性中挑出 1 個正確剋制屬性 + 3 個干擾屬性（純國字＋注音，不放圖示以免直接靠顏色猜）
      const distractors = shuffle(mb.previewTypes.filter(id => id !== curEnemy.counterType)).slice(0, 3);
      const choices = shuffle([curEnemy.counterType, ...distractors]);
      mb.currentChoices = choices;

      els.labControls.innerHTML = `
        <div class="space-y-2">
          <div class="text-center text-xs sm:text-sm font-black opacity-80">看國字選出夢幻要使出的剋制屬性（對手：${oppType.fullName}）</div>
          <div class="grid grid-cols-2 gap-3">
            ${choices.map(typeId => {
              const t = SWITCH_TYPE_CATALOG[typeId];
              return `
                <button type="button" data-mew-type="${typeId}"
                  class="mew-type-btn min-h-[72px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center shadow-sm">
                  ${renderPhraseWithZhuyin(t.zhPairs, true)}
                </button>`;
            }).join('')}
          </div>
        </div>`;

      els.labControls.querySelectorAll('.mew-type-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          if (labState.busy) return;
          executeMewAttack(btn.dataset.mewType);
        });
      });
    }

    function finishMewDefeat() {
      labState.busy = true;
      const mb = labState.mewBattle;
      els.labEnemyZone.innerHTML = `
        <div class="w-full flex flex-col items-center justify-center gap-2 py-2 text-center">
          <img src="${mb.mew.img}" alt="夢幻" class="poke-img w-20 h-20 object-contain opacity-80" />
          <div class="text-xl sm:text-2xl font-black">夢幻需要休息一下！</div>
        </div>`;
      setLabBanner('再預習一次屬性國字，夢幻就能打敗全部 6 隻寶可夢喔！', 'warn');
      els.labPlayerZone.innerHTML = '';
      els.labControls.innerHTML = `
        <div class="grid grid-cols-2 gap-3">
          <button id="btn-lab-replay" type="button"
            class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base sm:text-lg font-black cursor-pointer shadow-md flex items-center justify-center gap-2">
            <span class="text-2xl leading-none">📖</span><span>重看預習再戰</span>
          </button>
          <button id="btn-lab-home" type="button"
            class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-base sm:text-lg font-black cursor-pointer shadow-sm flex items-center justify-center gap-2">
            <span class="text-2xl leading-none">🏠</span><span>回首頁</span>
          </button>
        </div>`;
      document.getElementById('btn-lab-replay').addEventListener('click', () => startBattleLab('mew_battle'));
      document.getElementById('btn-lab-home').addEventListener('click', () => { playSelectSound(); showScreen('home', 'left'); });
    }

    function executeMewAttack(chosenTypeId) {
      const mb = labState.mewBattle;
      if (!mb || labState.busy) return;
      labState.busy = true;

      const curEnemy = mb.enemyTeam[mb.enemyIndex];
      const chosenType = SWITCH_TYPE_CATALOG[chosenTypeId];
      const oppType = SWITCH_TYPE_CATALOG[curEnemy.typeId];
      const isSuper = chosenType.strongAgainst.includes(curEnemy.typeId);

      if (isSuper) {
        curEnemy.hp = 0;
        state.caughtIds.add(curEnemy.pokemon.id);

        const steps = [
          {
            text: `夢幻 使出 ${chosenType.moveName}！`,
            tone: 'neutral',
            durationMs: 2200,
            onShow: () => {
              speakText(`夢幻使出${chosenType.moveName}`);
              spawnElementalVfx(chosenTypeId, 'enemy', true);
              triggerAttackAnim(false, null, 0);
            }
          },
          {
            text: '效果絕佳！',
            tone: 'good',
            durationMs: 2100,
            onShow: () => {
              updateTrainerHpBar('tb-enemy-hp-bar', 0);
              playFanfareSound();
            }
          },
          {
            text: `對手的 ${curEnemy.pokemon.name} 倒下了！`,
            tone: 'good',
            durationMs: 2100,
            onShow: () => {
              const eImg = document.getElementById('lab-enemy-img');
              if (eImg) eImg.classList.add('opacity-25', 'scale-90', 'transition-all', 'duration-500');
              labState.step += 1;
              updateLabHud();
            }
          }
        ];

        const hasNext = mb.enemyIndex + 1 < mb.enemyTeam.length;
        if (hasNext) {
          const nextEnemy = mb.enemyTeam[mb.enemyIndex + 1];
          steps.push({
            text: `對手派出了 ${nextEnemy.pokemon.name}！`,
            tone: 'neutral',
            durationMs: 2100,
            onShow: () => {
              mb.enemyIndex += 1;
              renderMewBattleScene();
              playSelectSound();
            }
          });
        }

        playDialogueSequence(steps, () => {
          if (!hasNext) {
            finishLabSession();
            return;
          }
          labState.busy = false;
          renderMewBattleControls();
        });
        return;
      }

      // 非剋制屬性 → 一句一個對話框，最後由對手反擊
      labState.mistakes += 1;
      sessionLabWrongIds.add(curEnemy.pokemon.id);
      curEnemy.hp = Math.max(20, curEnemy.hp - 20);
      mb.mewHp = Math.max(0, mb.mewHp - 25);

      const missSteps = [
        {
          text: `夢幻 使出 ${chosenType.moveName}！`,
          tone: 'neutral',
          durationMs: 2200,
          onShow: () => {
            speakText(`夢幻使出${chosenType.moveName}`);
            spawnElementalVfx(chosenTypeId, 'enemy', false);
            triggerAttackAnim(false, null, 0);
          }
        },
        {
          text: '效果不太好⋯⋯',
          tone: 'warn',
          durationMs: 2100,
          onShow: () => {
            updateTrainerHpBar('tb-enemy-hp-bar', curEnemy.hp);
            playWrongSound();
          }
        },
        {
          text: `對手的 ${curEnemy.pokemon.name} 使出 ${oppType.moveName}！`,
          tone: 'warn',
          durationMs: 2200,
          onShow: () => {
            speakText(`${curEnemy.pokemon.name}使出${oppType.moveName}`);
            triggerEnemyAttackAnim(null, curEnemy.typeId, 0);
            setTimeout(() => updateTrainerHpBar('tb-player-hp-bar', mb.mewHp), 250);
          }
        }
      ];

      if (mb.mewHp <= 0) {
        missSteps.push({
          text: '夢幻 倒下了⋯⋯',
          tone: 'warn',
          durationMs: 2100,
          onShow: () => {
            const pImg = document.getElementById('lab-player-img');
            if (pImg) pImg.classList.add('opacity-25', 'scale-90', 'transition-all', 'duration-500');
          }
        });
      }

      playDialogueSequence(missSteps, () => {
        if (mb.mewHp <= 0) {
          finishMewDefeat();
          return;
        }
        renderMewBattleScene();
        labState.busy = false;
        renderMewBattleControls();
      });
    }

    function renderGymBadges() {
      const badges = [
        { icon: '🌱', name: '二字館' },
        { icon: '🌊', name: '三字館' },
        { icon: '🔥', name: '四字館' },
        { icon: '⚡', name: '撞字王' }
      ];
      els.labGymBadges.innerHTML = badges.map((b, i) => {
        const won = i < labState.gymBadgesEarned;
        const cur = i === Math.floor(labState.step / 2) && labState.step < labState.total;
        return `
          <div class="px-3 py-1 rounded-xl border-2 text-xs sm:text-sm font-black flex items-center gap-1 ${won ? 'border-[var(--success)] bg-[var(--secondary)]' : (cur ? 'border-[var(--primary)] bg-[var(--card)]' : 'border-[var(--border)] bg-[var(--card)] opacity-50')}">
            <span>${won ? '🏅' : b.icon}</span>
            <span>${b.name}</span>
          </div>`;
      }).join('');
    }

    function renderStandardBattleScene({ enemyLabel = '野生寶可夢', silhouette = false, enemyExtraHtml = '', playerExtraHtml = '' } = {}) {
      const e = labState.enemy;
      const p = labState.partner;
      els.labEnemyZone.innerHTML = `
        ${labHpBarHtml(enemyLabel, labState.enemyHp, true)}
        <div class="flex items-center gap-2 shrink-0">
          ${enemyExtraHtml}
          <img id="lab-enemy-img" src="${e.img}" alt="${e.code}" class="poke-img w-24 h-24 sm:w-28 sm:h-28 object-contain ${silhouette ? 'silhouette-img' : ''}" />
        </div>`;
      els.labPlayerZone.innerHTML = `
        <div class="flex items-center gap-2 shrink-0">
          <img id="lab-player-img" src="${p.img}" alt="${p.name}" class="poke-img w-20 h-20 sm:w-24 sm:h-24 object-contain" />
          ${playerExtraHtml}
        </div>
        ${labHpBarHtml(`我方夥伴：${p.name}`, labState.playerHp, false)}`;
    }

    function triggerAttackAnim(isCrit = false, onDone = null, delayMs = 1550) {
      const pImg = document.getElementById('lab-player-img');
      const eImg = document.getElementById('lab-enemy-img');
      if (pImg) { pImg.classList.remove('anim-lunge'); void pImg.offsetWidth; pImg.classList.add('anim-lunge'); }
      if (eImg) { eImg.classList.remove('anim-hit'); void eImg.offsetWidth; eImg.classList.add('anim-hit'); }
      if (isCrit) playFanfareSound(); else playCorrectSound();
      if (onDone) setTimeout(onDone, delayMs);
    }

    function recordLabMiss(pokemonId) {
      labState.mistakes += 1;
      if (pokemonId) sessionLabWrongIds.add(pokemonId);
      playWrongSound();
    }

    function finishLabSession() {
      labState.busy = true;
      els.labProgressBar.style.width = '100%';
      els.labCounter.textContent = `${labState.total} / ${labState.total}`;
      if (labState.modeId === 'gym') {
        labState.gymBadgesEarned = 4;
        renderGymBadges();
      }
      playFanfareSound();
      launchConfetti();

      const acc = Math.max(0, Math.round(((labState.total - Math.min(labState.total, labState.mistakes)) / Math.max(1, labState.total)) * 100));
      const rank = getRankForScore(acc);
      state.stars += 2;
      els.starCount.textContent = String(state.stars);

      const clearTitle = labState.modeId === 'moves4'
        ? '🏆 擊敗對手訓練家！'
        : (labState.modeId === 'mew_battle' ? '✨ 夢幻 1v6 全勝通關！' : '🎉 戰鬥特訓通關！');

      els.labEnemyZone.innerHTML = `
        <div class="w-full flex flex-col items-center justify-center gap-2 py-2 text-center">
          <div class="w-24 h-24">${rank.svg}</div>
          <span class="px-3 py-1 rounded-full text-sm font-black" style="${rank.badgeStyle}">${rank.name}・${acc} 分</span>
          <div class="text-xl sm:text-2xl font-black">${clearTitle}</div>
        </div>`;
      setLabBanner(labState.modeId === 'gym' ? '👑 恭喜收集全部 4 枚道館徽章，登錄冠軍殿堂！' : `獲得 ⭐ 2 顆星星！共完成 ${labState.total} 回合（失誤 ${labState.mistakes} 次）`, 'good');
      els.labPlayerZone.innerHTML = '';

      els.labControls.innerHTML = `
        <div class="grid grid-cols-2 gap-3">
          <button id="btn-lab-replay" type="button"
            class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-base sm:text-lg font-black cursor-pointer shadow-md flex items-center justify-center gap-2">
            <span class="text-2xl leading-none">🚀</span><span>再玩一次</span>
          </button>
          <button id="btn-lab-home" type="button"
            class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-base sm:text-lg font-black cursor-pointer shadow-sm flex items-center justify-center gap-2">
            <span class="text-2xl leading-none">🏠</span><span>回首頁</span>
          </button>
        </div>`;
      document.getElementById('btn-lab-replay').addEventListener('click', () => startBattleLab(labState.modeId));
      document.getElementById('btn-lab-home').addEventListener('click', () => { playSelectSound(); showScreen('home', 'left'); });
    }

    function advanceLabTurn() {
      labState.step += 1;
      if (labState.step >= labState.total) {
        finishLabSession();
      } else {
        loadNextLabTurn();
      }
    }

    // =========================================================================
    // 18-0. 🌿 方案一實驗：野生草叢＋發光圈投球捕獲（僅 dev.html 實驗功能區）
    // =========================================================================
    const SAFARI_BALL_CFG = [
      { id: 'pokeball',    name: '精靈球', speed: 1.55, ringMax: 1.12, baseRate: 0.44, sweetBonus: 0.36, desc: '標準捕獲圈',    meta: () => BALL_RANKS[3] },
      { id: 'greatball',   name: '超級球', speed: 1.32, ringMax: 1.18, baseRate: 0.62, sweetBonus: 0.30, desc: '大圈＋機率提升', meta: () => BALL_RANKS[2] },
      { id: 'ultraball',   name: '高級球', speed: 1.02, ringMax: 1.24, baseRate: 0.78, sweetBonus: 0.20, desc: '慢速大圈＋高率', meta: () => BALL_RANKS[1] },
      { id: 'masterball',  name: '大師球', speed: 0,    ringMax: 1.00, baseRate: 1.00, sweetBonus: 0.00, desc: '100% 必中免瞄準', guaranteed: true, meta: () => BALL_RANKS[0] },
      { id: 'premierball', name: '紀念球', speed: 1.18, ringMax: 1.20, baseRate: 0.72, sweetBonus: 0.25, desc: '✨ 閃亮幸運加成', meta: () => PREMIER_BALL_META }
    ];

    function stopSafariRingLoop() {
      if (labState.safari && labState.safari.rafId) {
        cancelAnimationFrame(labState.safari.rafId);
        labState.safari.rafId = null;
      }
    }

    function rollSafariBushes() {
      const regIdx = REGION_INDEX[state.activeRegion] || REGION_INDEX.kanto;
      const caughtSet = new Set((labState.safari?.caughtList || []).map(p => p.id));
      const uncaught = regIdx.pool.filter(p => !caughtSet.has(p.id));
      const source = uncaught.length >= 3 ? uncaught : regIdx.pool;
      return shuffle(source).slice(0, 3);
    }

    function initSafariCatch() {
      stopSafariRingLoop();
      labState.safari = {
        bag: { pokeball: 6, greatball: 4, ultraball: 3, masterball: 2, premierball: 2 },
        selectedBallId: 'pokeball',
        phase: 'bushes', // 'bushes' | 'encounter' | 'throwing' | 'caught'
        bushes: [],
        wild: null,
        ringScale: 0.85,
        ringPhase: 0,
        lastTs: 0,
        rafId: null,
        caughtList: []
      };
      labState.safari.bushes = rollSafariBushes();
    }

    function getSafariSelectedBall() {
      const sf = labState.safari;
      if (!sf) return SAFARI_BALL_CFG[0];
      if ((sf.bag[sf.selectedBallId] || 0) <= 0) {
        const avail = SAFARI_BALL_CFG.find(b => (sf.bag[b.id] || 0) > 0);
        if (avail) sf.selectedBallId = avail.id;
      }
      return SAFARI_BALL_CFG.find(b => b.id === sf.selectedBallId) || SAFARI_BALL_CFG[0];
    }

    function startSafariRingLoop() {
      stopSafariRingLoop();
      const sf = labState.safari;
      if (!sf || sf.phase !== 'encounter') return;
      const ballCfg = getSafariSelectedBall();
      if (ballCfg.guaranteed) {
        sf.ringScale = 0.55;
        return;
      }
      sf.lastTs = performance.now();
      const tick = (now) => {
        if (!labState.safari || labState.safari.phase !== 'encounter') return;
        const curBall = getSafariSelectedBall();
        if (curBall.guaranteed) return;
        const dt = Math.min(0.08, (now - sf.lastTs) / 1000);
        sf.lastTs = now;
        sf.ringPhase += dt * curBall.speed * 2.1;
        // 在 0.36 ～ ringMax 之間平滑縮放，無倒數壓力
        const wave = (Math.cos(sf.ringPhase) + 1) / 2; // 0..1
        sf.ringScale = 0.36 + wave * (curBall.ringMax - 0.36);

        const ringEl = document.getElementById('safari-catch-ring');
        const zoneEl = document.getElementById('safari-ring-grade');
        if (ringEl) {
          ringEl.style.transform = `scale(${sf.ringScale.toFixed(3)})`;
          let color = '#22c55e';
          let gradeText = '✨ 完美時機！快丟！';
          if (sf.ringScale > 0.88) {
            color = '#ef4444';
            gradeText = '⏳ 等圈圈縮小一點…';
          } else if (sf.ringScale > 0.62) {
            color = '#f59e0b';
            gradeText = '👍 不錯喔！可以丟！';
          }
          ringEl.style.borderColor = color;
          ringEl.style.boxShadow = `0 0 18px ${color}66`;
          if (zoneEl) {
            zoneEl.textContent = gradeText;
            zoneEl.style.color = color;
          }
        }
        sf.rafId = requestAnimationFrame(tick);
      };
      sf.rafId = requestAnimationFrame(tick);
    }

    function renderSafariStage() {
      const sf = labState.safari;
      if (!sf) return;
      updateLabHud();
      const regMeta = REGIONS.find(r => r.id === state.activeRegion);
      const regName = regMeta ? regMeta.shortName : '關都';

      if (sf.phase === 'bushes') {
        stopSafariRingLoop();
        const miniCaught = sf.caughtList.slice(-6).map(p =>
          `<img src="${p.img}" alt="${p.name}" title="${p.name}" class="w-9 h-9 object-contain rounded-xl bg-[var(--secondary)] p-0.5 border border-[var(--border)]" />`
        ).join('');

        els.labEnemyZone.innerHTML = `
          <div class="w-full flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2">
              <span class="px-3 py-1 rounded-xl bg-[var(--secondary)] border-2 border-[var(--border)] text-xs sm:text-sm font-black">🗺️ ${regName}原野</span>
              <span class="text-xs sm:text-sm font-black text-[var(--primary)]">${POKEBALL_BADGE_SVG} 本次已收服 ${sf.caughtList.length} 隻</span>
            </div>
            <div class="flex items-center gap-1.5">
              ${miniCaught}
              <button id="btn-safari-refill" type="button"
                class="min-h-[44px] px-3 py-1.5 rounded-xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-xs font-black cursor-pointer">
                🎁 補滿測試球
              </button>
            </div>
          </div>`;

        setLabBanner('🌿 點一個會晃動的草叢，看看哪隻野生寶可夢躲在裡面！', 'neutral');

        els.labPlayerZone.innerHTML = `
          <div class="w-full grid grid-cols-3 gap-3 sm:gap-5 py-2">
            ${sf.bushes.map((p, idx) => `
              <button type="button" data-safari-bush="${idx}"
                class="min-h-[118px] sm:min-h-[136px] rounded-3xl border-3 border-[var(--success)]/70 bg-gradient-to-b from-emerald-500/15 to-emerald-600/25 hover:border-[var(--primary)] hover:scale-[1.03] active:scale-[0.98] transition cursor-pointer flex flex-col items-center justify-center gap-1.5 shadow-sm">
                <span class="text-5xl sm:text-6xl leading-none animate-safari-bush" style="animation-delay:${idx * 0.35}s;" aria-hidden="true">🌿</span>
                <span class="text-sm sm:text-base font-black">草叢 ${idx + 1}</span>
                <span class="text-[11px] font-bold text-[var(--foreground)]/70">沙沙作響…</span>
              </button>
            `).join('')}
          </div>`;

        els.labControls.innerHTML = `
          <div class="p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] flex flex-wrap items-center justify-center gap-2 sm:gap-3">
            <span class="text-xs sm:text-sm font-black text-[var(--foreground)]/75">🎒 測試球袋：</span>
            ${SAFARI_BALL_CFG.map(b => `
              <span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-xl bg-[var(--secondary)] border border-[var(--border)] text-xs sm:text-sm font-black tabular-nums">
                <span class="w-5 h-5 inline-block">${b.meta().svg}</span>
                <span>${b.name} ×${sf.bag[b.id] || 0}</span>
              </span>
            `).join('')}
          </div>`;

        document.getElementById('btn-safari-refill')?.addEventListener('click', () => {
          sf.bag = { pokeball: 6, greatball: 4, ultraball: 3, masterball: 2, premierball: 2 };
          playSelectSound();
          renderSafariStage();
        });
        els.labPlayerZone.querySelectorAll('[data-safari-bush]').forEach(btn => {
          btn.addEventListener('click', () => {
            const idx = Number(btn.dataset.safariBush);
            sf.wild = sf.bushes[idx] || sf.bushes[0];
            sf.phase = 'encounter';
            sf.ringPhase = 0;
            playSelectSound();
            renderSafariStage();
          });
        });
        return;
      }

      if (sf.phase === 'encounter') {
        const wild = sf.wild;
        const ballCfg = getSafariSelectedBall();
        const totalBalls = SAFARI_BALL_CFG.reduce((s, b) => s + (sf.bag[b.id] || 0), 0);

        els.labEnemyZone.innerHTML = `
          <div class="w-full flex flex-col items-center justify-center py-1 relative">
            <button id="btn-safari-tap-poke" type="button" aria-label="投球收服野生寶可夢"
              class="relative w-40 h-40 sm:w-44 sm:h-44 rounded-full flex items-center justify-center cursor-pointer bg-transparent border-0">
              <!-- 外層參考圈 -->
              <div class="absolute inset-2 rounded-full border-4 border-dashed border-[var(--border)]/70 pointer-events-none"></div>
              <!-- 動態縮放發光捕獲圈 -->
              <div id="safari-catch-ring"
                class="absolute inset-2 rounded-full border-[5px] pointer-events-none transition-colors"
                style="border-color:${ballCfg.guaranteed ? '#a855f7' : '#22c55e'}; box-shadow:0 0 22px ${ballCfg.guaranteed ? '#a855f799' : '#22c55e66'}; transform:scale(${ballCfg.guaranteed ? '0.92' : '0.85'});"></div>
              <img src="${wild.img}" alt="野生寶可夢" class="poke-img w-28 h-28 sm:w-32 sm:h-32 object-contain relative z-10 animate-pop" />
            </button>
            <div id="safari-ring-grade" class="text-sm sm:text-base font-black mt-0.5" style="color:${ballCfg.guaranteed ? '#9333ea' : '#22c55e'};">
              ${ballCfg.guaranteed ? '✨ 大師球 100% 必中！直接投球！' : '🎯 趁發光圈變小時點「投球！」'}
            </div>
          </div>`;

        setLabBanner(
          totalBalls > 0
            ? `野生的寶可夢跳出來了！目前選擇：${ballCfg.name}（${ballCfg.desc}）`
            : '🎒 測試球用完囉！點下方「補滿測試球」繼續玩！',
          'neutral'
        );

        els.labPlayerZone.innerHTML = `
          <div class="w-full grid grid-cols-5 gap-1.5 sm:gap-2">
            ${SAFARI_BALL_CFG.map(b => {
              const cnt = sf.bag[b.id] || 0;
              const active = sf.selectedBallId === b.id && cnt > 0;
              return `
                <button type="button" data-safari-ball="${b.id}" ${cnt <= 0 ? 'disabled' : ''}
                  class="min-h-[68px] p-1.5 sm:p-2 rounded-2xl border-2 flex flex-col items-center justify-center gap-0.5 transition cursor-pointer ${active ? 'border-[var(--primary)] bg-[var(--secondary)] ring-2 ring-[var(--primary)] scale-[1.03]' : 'border-[var(--border)] bg-[var(--background)] hover:border-[var(--primary)]'} ${cnt <= 0 ? 'opacity-40 cursor-not-allowed' : ''}">
                  <div class="w-7 h-7 sm:w-8 sm:h-8">${b.meta().svg}</div>
                  <div class="text-[11px] sm:text-xs font-black truncate max-w-full">${b.name}</div>
                  <div class="text-[11px] font-black text-[var(--primary)] tabular-nums">×${cnt}</div>
                </button>`;
            }).join('')}
          </div>`;

        els.labControls.innerHTML = `
          <div class="flex items-center justify-center gap-3">
            <button id="btn-safari-back-bushes" type="button"
              class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-sm sm:text-base font-black cursor-pointer">
              🌿 換個草叢
            </button>
            ${totalBalls > 0 ? `
              <button id="btn-safari-throw" type="button"
                class="min-h-[68px] flex-1 max-w-sm px-6 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-95 text-lg sm:text-xl font-black cursor-pointer shadow-md flex items-center justify-center gap-2">
                <span class="w-7 h-7 inline-block">${ballCfg.meta().svg}</span>
                <span>投出 ${ballCfg.name}！</span>
              </button>
            ` : `
              <button id="btn-safari-refill-enc" type="button"
                class="min-h-[68px] flex-1 max-w-sm px-6 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-lg font-black cursor-pointer shadow-md">
                🎁 補滿測試球
              </button>
            `}
          </div>`;

        els.labPlayerZone.querySelectorAll('[data-safari-ball]').forEach(btn => {
          btn.addEventListener('click', () => {
            const bid = btn.dataset.safariBall;
            if ((sf.bag[bid] || 0) <= 0) return;
            sf.selectedBallId = bid;
            playSelectSound();
            renderSafariStage();
          });
        });
        document.getElementById('btn-safari-back-bushes')?.addEventListener('click', () => {
          stopSafariRingLoop();
          sf.bushes = rollSafariBushes();
          sf.phase = 'bushes';
          playSelectSound();
          renderSafariStage();
        });
        document.getElementById('btn-safari-refill-enc')?.addEventListener('click', () => {
          sf.bag = { pokeball: 6, greatball: 4, ultraball: 3, masterball: 2, premierball: 2 };
          playSelectSound();
          renderSafariStage();
        });
        const doThrow = () => throwSafariBall();
        document.getElementById('btn-safari-throw')?.addEventListener('click', doThrow);
        document.getElementById('btn-safari-tap-poke')?.addEventListener('click', doThrow);
        startSafariRingLoop();
        return;
      }

      if (sf.phase === 'caught') {
        stopSafariRingLoop();
        const wild = sf.wild;
        els.labEnemyZone.innerHTML = `
          <div class="w-full flex flex-col items-center justify-center gap-2 py-2 animate-pop">
            <div class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[var(--secondary)] border-2 border-[var(--success)] text-xs sm:text-sm font-black text-[var(--success)]">
              ${POKEBALL_BADGE_SVG}<span>收服成功！圖鑑已蓋上寶貝球印章</span>
            </div>
            <img src="${wild.img}" alt="${wild.name}" class="poke-img w-32 h-32 sm:w-36 sm:h-36 object-contain" />
            <div class="flex items-center justify-center flex-wrap">${renderWordWithZhuyin(wild, false)}</div>
          </div>`;

        setLabBanner(`🎉 叮！成功收服了「${wild.name}」！`, 'good');
        els.labPlayerZone.innerHTML = '';
        els.labControls.innerHTML = `
          <div class="flex items-center justify-center gap-3">
            <button id="btn-safari-speak" type="button"
              class="min-h-[64px] px-5 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-base font-black cursor-pointer">
              🔊 再聽一次
            </button>
            <button id="btn-safari-next-bush" type="button"
              class="min-h-[68px] flex-1 max-w-sm px-6 py-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-95 text-lg sm:text-xl font-black cursor-pointer shadow-md">
              🌿 繼續找草叢！
            </button>
          </div>`;
        document.getElementById('btn-safari-speak')?.addEventListener('click', () => speakText(wild.name));
        document.getElementById('btn-safari-next-bush')?.addEventListener('click', () => {
          sf.bushes = rollSafariBushes();
          sf.phase = 'bushes';
          playSelectSound();
          renderSafariStage();
        });
      }
    }

    function throwSafariBall() {
      const sf = labState.safari;
      if (!sf || sf.phase !== 'encounter') return;
      const ballCfg = getSafariSelectedBall();
      if ((sf.bag[ballCfg.id] || 0) <= 0) return;

      stopSafariRingLoop();
      sf.phase = 'throwing';
      sf.bag[ballCfg.id] -= 1;

      const wild = sf.wild;
      const ringScale = sf.ringScale;
      const isSweet = ringScale <= 0.62;
      const isGood = ringScale <= 0.88;
      let catchProb = ballCfg.guaranteed
        ? 1
        : Math.min(0.96, ballCfg.baseRate + (isSweet ? ballCfg.sweetBonus : (isGood ? ballCfg.sweetBonus * 0.5 : 0)));
      const caught = Math.random() <= catchProb;
      const timingTag = ballCfg.guaranteed
        ? '✨ 大師球必中！'
        : (isSweet ? '🌟 完美投球！' : (isGood ? '👍 很棒的一球！' : '🎯 丟出去囉！'));

      playThrowWhooshSound(false);
      els.labEnemyZone.innerHTML = `
        <div class="w-full flex flex-col items-center justify-center gap-2 py-4">
          <div class="w-24 h-24 sm:w-28 sm:h-28 animate-safari-wobble">${ballCfg.meta().svg}</div>
          <div id="safari-shake-dots" class="text-lg font-black tracking-widest text-[var(--primary)]">晃動中…</div>
        </div>`;
      setLabBanner(`${timingTag} ${ballCfg.name} 搖晃中…`, 'neutral');
      els.labPlayerZone.innerHTML = '';
      els.labControls.innerHTML = `
        <div class="min-h-[68px] flex items-center justify-center text-base sm:text-lg font-black text-[var(--foreground)]/75">
          🤞 屏息等待收服結果…
        </div>`;

      const t1 = setTimeout(() => {
        const d = document.getElementById('safari-shake-dots');
        if (d) d.textContent = '✨ 晃一下…';
        playBallWobbleSound(1);
      }, 520);
      const t2 = setTimeout(() => {
        const d = document.getElementById('safari-shake-dots');
        if (d) d.textContent = '✨✨ 晃兩下…';
        playBallWobbleSound(2);
      }, 1050);
      const t3 = setTimeout(() => {
        if (!labState.safari) return;
        if (caught) {
          sf.phase = 'caught';
          if (!sf.caughtList.some(p => p.id === wild.id)) {
            sf.caughtList.push(wild);
          }
          playCatchClickFanfareSound();
          launchConfetti();
          speakText(`太棒了！收服了 ${wild.name}`);
          renderSafariStage();
        } else {
          // 防挫敗設計：寶可夢俏皮跳出來，不逃跑，可換球再試
          sf.phase = 'encounter';
          playWrongSound();
          renderSafariStage();
          setLabBanner('呀！寶可夢俏皮地跳出來了！牠還在這裡，換顆球再試一次吧！', 'warn');
        }
      }, 1650);
      labState.dialogueTimers.push(t1, t2, t3);
    }

    // =========================================================================
    // 18-0B. 🎯 寶可夢 GO 擬真滑動投球捕獲（2.5D Canvas 拋物線＋曲球＋蔓莓果，僅 dev.html）
    // =========================================================================
    const POGO_BALL_STYLES = {
      pokeball:    { top: '#ef4444', bottom: '#ffffff', band: '#1f2937', btn: '#ffffff', mult: 1.0, name: '精靈球', trail: '#fca5a5' },
      greatball:   { top: '#2563eb', bottom: '#ffffff', band: '#1f2937', btn: '#dbeafe', mult: 1.5, name: '超級球', trail: '#93c5fd', accent: '#ef4444' },
      ultraball:   { top: '#374151', bottom: '#ffffff', band: '#1f2937', btn: '#fef08a', mult: 2.0, name: '高級球', trail: '#fde047', accent: '#facc15' },
      masterball:  { top: '#7c3aed', bottom: '#ffffff', band: '#1f2937', btn: '#e9d5ff', mult: 99,  name: '大師球', trail: '#d8b4fe', accent: '#ec4899', guaranteed: true },
      premierball: { top: '#f8fafc', bottom: '#f1f5f9', band: '#ef4444', btn: '#fecaca', mult: 1.5, name: '紀念球', trail: '#fda4af' }
    };

    // 依寶可夢本傳／GO 稀有度與進化階級分類（4 階真實基礎捕獲率 BCR）
    const POGO_LEGENDARY_IDS = new Set([
      144,145,146,150,151,
      243,244,245,249,250,251,
      377,378,379,380,381,382,383,384,385,386,
      1001,1002,1003,1004,1007,1008,1009,1010,1014,1015,1016,1017,1020,1021,1022,1023,1024,1025
    ]);
    const POGO_RARE_FINAL_IDS = new Set([
      3,6,9,59,65,68,76,94,130,131,134,135,136,142,143,149,
      154,157,160,181,196,197,208,212,214,229,230,233,242,248,
      254,257,260,282,289,306,330,350,359,373,376,
      908,911,914,936,937,959,979,983,984,985,986,987,988,989,990,991,992,993,994,995,998,1000,1005,1006,1018,1019
    ]);
    const POGO_MID_STARTER_IDS = new Set([
      1,2,4,5,7,8,18,25,26,38,55,78,103,105,112,115,123,125,126,127,128,133,137,139,141,147,148,
      152,153,155,156,158,159,169,172,175,176,184,186,199,202,215,217,227,232,246,247,
      252,253,255,256,258,259,281,286,297,303,305,310,319,321,329,334,335,336,342,344,346,348,354,356,365,371,372,374,375,
      906,907,909,910,912,913,923,934,935,939,941,943,945,949,952,956,964,966,970,972,977,978,980,996,997
    ]);

    function getPogoSpeciesTier(p) {
      const num = Number(p?.num || p?.id || 0);
      if (POGO_LEGENDARY_IDS.has(num)) {
        return { key: 'legendary', label: '🌟 傳說級', bcr: 0.05, cpRange: [1850, 2950] };
      }
      if (POGO_RARE_FINAL_IDS.has(num)) {
        return { key: 'rare_final', label: '🔥 稀有進化', bcr: 0.15, cpRange: [1100, 2250] };
      }
      if (POGO_MID_STARTER_IDS.has(num)) {
        return { key: 'mid_starter', label: '⭐ 人氣中階', bcr: 0.30, cpRange: [480, 1350] };
      }
      return { key: 'common', label: '🌿 常見', bcr: 0.55, cpRange: [120, 680] };
    }

    // Pokémon GO 真實乘法捕獲率公式：P = 1 - (1 - BCR)^(M_ball * M_berry * M_throw * M_curve * M_pity)
    function calcPogoCatchProb(pg, { ballId, berryActive, throwMult = 1.0, curveMult = 1.0, includePity = true } = {}) {
      const st = POGO_BALL_STYLES[ballId || getPogoBallId()] || POGO_BALL_STYLES.pokeball;
      if (st.guaranteed) return 1.0;
      const bcr = Math.max(0.02, Math.min(0.85, pg.wildBcr || 0.35));
      const berryMult = berryActive ? 1.5 : 1.0;
      const pityMult = includePity ? (1.0 + (pg.escapeCount || 0) * 0.25) : 1.0;
      const totalMult = st.mult * berryMult * throwMult * curveMult * pityMult;
      return Math.min(0.98, 1 - Math.pow(1 - bcr, totalMult));
    }

    function stopPogoLoop() {
      if (labState.pogo && labState.pogo.rafId) {
        cancelAnimationFrame(labState.pogo.rafId);
        labState.pogo.rafId = null;
      }
    }

    function pickPogoWild(caughtList) {
      const regIdx = REGION_INDEX[state.activeRegion] || REGION_INDEX.kanto;
      const caughtSet = new Set((caughtList || []).map(p => p.id));
      const pool = regIdx.pool.filter(p => !caughtSet.has(p.id));
      const src = pool.length > 0 ? pool : regIdx.pool;
      return src[Math.floor(Math.random() * src.length)];
    }

    function initPogoCatch() {
      stopPogoLoop();
      const firstWild = pickPogoWild([]);
      const tier = getPogoSpeciesTier(firstWild);
      const pg = {
        bag: { pokeball: 10, greatball: 6, ultraball: 4, masterball: 2, premierball: 3 },
        berries: 10,
        selectedBallId: 'pokeball',
        wild: firstWild,
        wildTier: tier,
        wildBcr: tier.bcr,
        wildCp: tier.cpRange[0] + Math.floor(Math.random() * (tier.cpRange[1] - tier.cpRange[0])),
        escapeCount: 0,
        berryActive: false,
        caughtList: [],
        phase: 'ready', // 'ready' | 'dragging' | 'flying' | 'sucking' | 'bouncing' | 'shaking' | 'caught'
        phaseTime: 0,
        t: 0,
        ringRatio: 1.0,
        hopTimer: 3.5,
        hopY: 0,
        // 球體 2.5D 狀態
        ball: { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, rot: 0, spin: 0, isCurve: false, scale: 1 },
        // 拖曳狀態
        drag: { active: false, pointerId: null, startX: 0, startY: 0, lastX: 0, lastY: 0, lastTs: 0, vx: 0, vy: 0, spinAcc: 0, points: [] },
        // 特效與浮字
        particles: [],
        popups: [],
        berryFly: null,
        shakeCount: 0,
        shakeTarget: 3,
        willCatch: false,
        throwLabel: '',
        pokeImg: null,
        rafId: null,
        lastTs: 0
      };
      labState.pogo = pg;
      loadPogoWildImage(pg);
    }

    function loadPogoWildImage(pg) {
      const img = new Image();
      img.src = pg.wild.img;
      pg.pokeImg = img;
    }

    function spawnPogoNextWild() {
      const pg = labState.pogo;
      if (!pg) return;
      pg.wild = pickPogoWild(pg.caughtList);
      pg.wildTier = getPogoSpeciesTier(pg.wild);
      pg.wildBcr = pg.wildTier.bcr;
      pg.wildCp = pg.wildTier.cpRange[0] + Math.floor(Math.random() * (pg.wildTier.cpRange[1] - pg.wildTier.cpRange[0]));
      pg.escapeCount = 0;
      pg.berryActive = false;
      pg.phase = 'ready';
      pg.phaseTime = 0;
      pg.ringRatio = 1.0;
      pg.hopTimer = 3.2;
      pg.hopY = 0;
      pg.particles = [];
      pg.popups = [];
      pg.berryFly = null;
      loadPogoWildImage(pg);
      renderPogoControls();
      updateLabHud();
    }

    function getPogoBallId() {
      const pg = labState.pogo;
      if (!pg) return 'pokeball';
      if ((pg.bag[pg.selectedBallId] || 0) <= 0) {
        const avail = Object.keys(POGO_BALL_STYLES).find(id => (pg.bag[id] || 0) > 0);
        if (avail) pg.selectedBallId = avail;
      }
      return pg.selectedBallId;
    }

    function getPogoRingColor(pg) {
      const ballId = getPogoBallId();
      const st = POGO_BALL_STYLES[ballId] || POGO_BALL_STYLES.pokeball;
      if (st.guaranteed) return '#a855f7';
      const baseProb = calcPogoCatchProb(pg, { ballId, berryActive: pg.berryActive, throwMult: 1.0, curveMult: 1.0, includePity: true });
      if (baseProb >= 0.65) return '#22c55e'; // 綠：容易
      if (baseProb >= 0.40) return '#facc15'; // 黃：中等
      if (baseProb >= 0.20) return '#f97316'; // 橘：稍難
      return '#ef4444';                       // 紅：困難（神獸／稀有）
    }

    function drawPogoPokeball(ctx, x, y, r, ballId, rot = 0) {
      const st = POGO_BALL_STYLES[ballId] || POGO_BALL_STYLES.pokeball;
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(rot);

      // 球體底色（下半白）
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.fillStyle = st.bottom;
      ctx.fill();

      // 上半球顏色
      ctx.beginPath();
      ctx.arc(0, 0, r, Math.PI, 0);
      ctx.closePath();
      ctx.fillStyle = st.top;
      ctx.fill();

      // 超級球／高級球／大師球紋路
      if (ballId === 'greatball') {
        ctx.fillStyle = st.accent;
        ctx.beginPath();
        ctx.ellipse(-r * 0.48, -r * 0.42, r * 0.26, r * 0.13, -0.5, 0, Math.PI * 2);
        ctx.ellipse(r * 0.48, -r * 0.42, r * 0.26, r * 0.13, 0.5, 0, Math.PI * 2);
        ctx.fill();
      } else if (ballId === 'ultraball') {
        ctx.strokeStyle = st.accent;
        ctx.lineWidth = Math.max(2, r * 0.2);
        ctx.beginPath();
        ctx.arc(0, -r * 0.1, r * 0.58, Math.PI * 1.18, Math.PI * 1.82);
        ctx.stroke();
      } else if (ballId === 'masterball') {
        ctx.fillStyle = st.accent;
        ctx.beginPath();
        ctx.ellipse(-r * 0.52, -r * 0.42, r * 0.24, r * 0.18, -0.55, 0, Math.PI * 2);
        ctx.ellipse(r * 0.52, -r * 0.42, r * 0.24, r * 0.18, 0.55, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = Math.max(1.8, r * 0.1);
        ctx.beginPath();
        ctx.moveTo(-r * 0.22, -r * 0.22);
        ctx.lineTo(-r * 0.16, -r * 0.58);
        ctx.lineTo(0, -r * 0.36);
        ctx.lineTo(r * 0.16, -r * 0.58);
        ctx.lineTo(r * 0.22, -r * 0.22);
        ctx.stroke();
      }

      // 中央黑帶（或紀念球紅帶）
      ctx.beginPath();
      ctx.moveTo(-r, 0);
      ctx.lineTo(r, 0);
      ctx.strokeStyle = st.band;
      ctx.lineWidth = Math.max(2.5, r * 0.16);
      ctx.stroke();

      // 外框
      ctx.beginPath();
      ctx.arc(0, 0, r, 0, Math.PI * 2);
      ctx.strokeStyle = '#1f2937';
      ctx.lineWidth = Math.max(2, r * 0.1);
      ctx.stroke();

      // 中央按鈕
      ctx.beginPath();
      ctx.arc(0, 0, r * 0.28, 0, Math.PI * 2);
      ctx.fillStyle = '#ffffff';
      ctx.fill();
      ctx.strokeStyle = st.band;
      ctx.lineWidth = Math.max(2, r * 0.1);
      ctx.stroke();

      ctx.beginPath();
      ctx.arc(0, 0, r * 0.13, 0, Math.PI * 2);
      ctx.fillStyle = st.btn;
      ctx.fill();

      // 高光點
      ctx.beginPath();
      ctx.ellipse(-r * 0.32, -r * 0.45, r * 0.22, r * 0.11, -0.45, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(255,255,255,0.45)';
      ctx.fill();

      ctx.restore();
    }

    function addPogoParticles(pg, x, y, count, color, speed = 120, shape = 'dot') {
      for (let i = 0; i < count; i++) {
        const ang = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.5;
        const spd = speed * (0.45 + Math.random() * 0.75);
        pg.particles.push({
          x, y,
          vx: Math.cos(ang) * spd,
          vy: Math.sin(ang) * spd - 35,
          life: 0.55 + Math.random() * 0.45,
          maxLife: 1.0,
          size: 3 + Math.random() * 4.5,
          color,
          shape
        });
      }
    }

    function addPogoPopup(pg, x, y, text, color = '#facc15', size = 24) {
      pg.popups.push({ x, y, text, color, size, life: 1.25, maxLife: 1.25 });
    }

    function pogoFeedBerry() {
      const pg = labState.pogo;
      if (!pg || pg.phase !== 'ready' || pg.berryActive || pg.berries <= 0) return;
      pg.berries -= 1;
      pg.berryFly = { progress: 0 };
      playSelectSound();
      renderPogoControls();
    }

    function pogoLaunchBall(canvasW, canvasH, customVx = null, customVy = null, spin = 0) {
      const pg = labState.pogo;
      if (!pg || (pg.phase !== 'ready' && pg.phase !== 'dragging')) return;
      const ballId = getPogoBallId();
      if ((pg.bag[ballId] || 0) <= 0) return;

      pg.bag[ballId] -= 1;
      pg.phase = 'flying';
      pg.phaseTime = 0;

      const homeX = canvasW * 0.5;
      const homeY = canvasH * 0.84;
      const targetX = canvasW * 0.5;
      const targetY = canvasH * 0.40 - pg.hopY;
      const flightTime = 0.58; // 約 0.58 秒飛抵寶可夢
      const gravity = 820;

      const isCurve = Math.abs(spin) >= 1.15;
      let startX = pg.drag.active ? pg.ball.x : homeX;
      let startY = pg.drag.active ? pg.ball.y : homeY;

      // 計算拋物線初速：支援真實滑動手感＋5–6 歲友善磁吸校正
      const idealVx = (targetX - startX) / flightTime;
      const idealVy = (targetY - startY - 0.5 * gravity * flightTime * flightTime) / flightTime;

      let vx = idealVx;
      let vy = idealVy;
      if (customVx !== null && customVy !== null) {
        // 混合 38% 玩家滑動方向 + 62% 溫和輔助瞄準，保留曲球／偏移感但不易空包彈
        const clampedUserVx = Math.max(-360, Math.min(360, customVx * 0.42));
        vx = idealVx * 0.62 + clampedUserVx * 0.38;
        const curveDir = isCurve ? Math.sign(spin) : 0;
        if (curveDir !== 0) vx -= curveDir * 115; // 曲球先往側邊飛再彎回目標
        vy = idealVy;
      }

      pg.ball = {
        x: startX,
        y: startY,
        z: 0,
        vx,
        vy,
        vz: 1 / flightTime,
        rot: 0,
        spin: isCurve ? Math.sign(spin) * 390 : 0,
        isCurve,
        scale: 1,
        ballId,
        targetX,
        targetY
      };
      pg.drag.active = false;
      playThrowWhooshSound(isCurve);
      renderPogoControls();
    }

    // 抓到後完整圖鑑登錄演出：
    // 1. 顯示圖鑑列表 → 2. 平滑滑動到該寶可夢位置並停留看清原本陰影狀態 → 3. 陰影實心填滿成全彩 → 4. 開啟該寶可夢詳細頁面
    function showPogoDexReveal(wild, onNext) {
      document.getElementById('pogo-dex-reveal')?.remove();
      const regName = wild.region === 'kanto' ? '關都地區' : (wild.region === 'johto' ? '城都地區' : (wild.region === 'hoenn' ? '豐緣地區' : '帕底亞地區'));
      const regList = POKEMON_LIST.filter(p => p.region === wild.region);
      const targetIdx = Math.max(0, regList.findIndex(p => p.id === wild.id));

      // 取包含目標在內的圖鑑視窗（目標前方至少保留 12～18 隻，讓「滑動尋找位置」的過程清楚有感）
      const startIdx = Math.max(0, targetIdx - 15);
      const endIdx = Math.min(regList.length, Math.max(startIdx + 24, targetIdx + 9));
      const sliceList = regList.slice(startIdx, endIdx);

      // 本次遊玩已收服過的其他寶可夢（不包含剛抓到這隻，讓目標先維持原本未捕獲狀態）
      const prevCaughtIds = new Set((labState.pogo?.caughtList || []).map(p => p.id).filter(id => id !== wild.id));

      const overlay = document.createElement('div');
      overlay.id = 'pogo-dex-reveal';
      overlay.className = 'fixed inset-0 z-50 bg-black/75 backdrop-blur-xs flex items-center justify-center p-3 sm:p-4';
      overlay.innerHTML = `
        <div class="hc-surface max-w-lg w-full rounded-3xl border-4 border-[var(--primary)] bg-[var(--card)] overflow-hidden shadow-2xl animate-pop">
          <!-- 圖鑑紅白頂部欄（極簡遊戲風格，無多餘說明文字） -->
          <div class="px-5 py-3 bg-gradient-to-r from-red-600 to-rose-500 text-white flex items-center justify-between gap-2">
            <div class="flex items-center gap-2 font-black text-base sm:text-lg min-w-0">
              <span class="w-4 h-4 rounded-full bg-sky-300 border-2 border-white shadow-inner shrink-0"></span>
              <span id="pogo-dex-title" class="truncate">${regName}圖鑑</span>
            </div>
            <span class="font-mono font-black text-sm px-2.5 py-0.5 rounded-lg bg-black/25 shrink-0">${wild.code}</span>
          </div>

          <!-- 階段 1～3：圖鑑列表（滑動定位停止 → 停頓看原本陰影 → 實心填滿全彩） -->
          <div id="pogo-dex-list-stage" class="p-3 sm:p-4">
            <div id="pogo-dex-scroll" class="relative h-[340px] sm:h-[380px] overflow-y-auto rounded-2xl border-2 border-[var(--border)] bg-[var(--background)]/75 p-2.5">
              <div class="grid grid-cols-3 gap-2.5">
                ${sliceList.map(p => {
                  const isTarget = p.id === wild.id;
                  const alreadyCaught = prevCaughtIds.has(p.id);
                  if (isTarget) {
                    return `
                      <div id="pogo-dex-target-card"
                        class="relative flex flex-col items-center gap-1 p-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)]/85 transition-all duration-700 overflow-hidden">
                        <div id="pogo-dex-target-scan" class="hidden absolute inset-x-0 top-0 h-10 bg-gradient-to-b from-transparent via-amber-300/75 to-transparent pointer-events-none z-20"></div>
                        <div class="w-full flex items-center justify-between text-[11px] font-mono font-bold text-[var(--foreground)]/60">
                          <span>${p.code}</span>
                          <span id="pogo-dex-target-badge" class="font-sans">🔒</span>
                        </div>
                        <img id="pogo-dex-target-img" src="${p.img}" alt="尚未捕獲的寶可夢"
                          class="pogo-dex-art is-silhouette w-16 h-16 sm:w-20 sm:h-20 object-contain pointer-events-none" />
                        <div id="pogo-dex-target-name" class="text-xs sm:text-sm font-black tracking-widest text-[var(--foreground)]/50 truncate max-w-full">？？？</div>
                      </div>`;
                  }
                  if (alreadyCaught) {
                    return `
                      <div class="flex flex-col items-center gap-1 p-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)]"
                        style="background-image: linear-gradient(180deg, ${p.bgTint}, transparent 65%);">
                        <div class="w-full flex items-center justify-between text-[11px] font-mono font-bold text-[var(--foreground)]/65">
                          <span>${p.code}</span>
                          <span class="inline-flex items-center">${POKEBALL_BADGE_SVG}</span>
                        </div>
                        <img src="${p.img}" alt="${p.name}" class="w-16 h-16 sm:w-20 sm:h-20 object-contain pointer-events-none" />
                        <div class="text-xs font-black truncate max-w-full">${p.name}</div>
                      </div>`;
                  }
                  return `
                    <div class="flex flex-col items-center gap-1 p-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)]/55 opacity-75">
                      <div class="w-full flex items-center justify-between text-[11px] font-mono font-bold text-[var(--foreground)]/45">
                        <span>${p.code}</span>
                        <span>🔒</span>
                      </div>
                      <img src="${p.img}" alt="尚未遇見" class="w-16 h-16 sm:w-20 sm:h-20 object-contain pointer-events-none" style="filter: brightness(0) opacity(0.68);" />
                      <div class="text-xs font-black tracking-widest text-[var(--foreground)]/40">？？？</div>
                    </div>`;
                }).join('')}
              </div>
            </div>
          </div>

          <!-- 階段 4：開啟這隻寶可夢的完整圖鑑詳細頁面 -->
          <div id="pogo-dex-detail-stage" class="hidden animate-pop">
            <div class="px-6 pt-6 pb-4 flex flex-col items-center justify-center gap-2"
              style="background: radial-gradient(circle at center, ${wild.bgTint || 'rgba(59,130,246,0.18)'}, transparent 72%);">
              <div class="inline-flex items-center gap-1.5 px-3.5 py-1 rounded-full bg-[var(--secondary)] border-2 border-[var(--success)] text-xs sm:text-sm font-black text-[var(--success)]">
                ${POKEBALL_BADGE_SVG}<span>已捕獲</span>
              </div>
              <img src="${wild.img}" alt="${wild.name}" class="poke-img w-40 h-40 sm:w-44 sm:h-44 object-contain" />
              <div class="flex items-center justify-center flex-wrap">${renderWordWithZhuyin(wild, false)}</div>
              <div class="flex flex-wrap items-center justify-center gap-2 text-xs sm:text-sm font-extrabold text-[var(--foreground)]/75 pt-1">
                <span class="px-2.5 py-0.5 rounded-lg bg-[var(--secondary)] border border-[var(--border)]">🗺️ ${regName}</span>
                <span class="px-2.5 py-0.5 rounded-lg bg-[var(--secondary)] border border-[var(--border)]">🔢 ${wild.code}</span>
                <span class="px-2.5 py-0.5 rounded-lg bg-[var(--secondary)] border border-[var(--border)]">✏️ ${wild.len} 個字</span>
              </div>
            </div>
            <div class="px-5 py-4 border-t-2 border-[var(--border)] bg-[var(--background)]/70 flex items-center justify-center gap-2.5">
              <button id="btn-pogo-dex-speak" type="button"
                class="min-h-[64px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-base font-black cursor-pointer">
                🔊 再聽一次
              </button>
              <button id="btn-pogo-dex-next" type="button"
                class="min-h-[64px] flex-1 px-5 py-2 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-95 text-base sm:text-lg font-black cursor-pointer shadow-md">
                🌿 繼續抓下一隻！
              </button>
            </div>
          </div>
        </div>`;

      els.viewBattleLab.appendChild(overlay);

      // 嚴格串列事件鏈：1. 滑動列表 → 2. 確實停止後才停留看清原本陰影 → 3. 實心填滿顏色 → 4. 開啟詳細頁
      const startDetailStage = () => {
        if (!document.getElementById('pogo-dex-reveal')) return;
        document.getElementById('pogo-dex-list-stage')?.classList.add('hidden');
        document.getElementById('pogo-dex-detail-stage')?.classList.remove('hidden');
        const title = document.getElementById('pogo-dex-title');
        if (title) title.textContent = `${wild.name}`;
        playStartSound();
        speakText(wild.name);
      };

      const startFillStage = () => {
        if (!document.getElementById('pogo-dex-reveal')) return;
        const card = document.getElementById('pogo-dex-target-card');
        const img = document.getElementById('pogo-dex-target-img');
        const scan = document.getElementById('pogo-dex-target-scan');
        const badge = document.getElementById('pogo-dex-target-badge');
        const nameEl = document.getElementById('pogo-dex-target-name');

        if (scan) {
          scan.classList.remove('hidden');
          scan.classList.add('pogo-dex-scanbar');
        }
        if (card) {
          card.style.backgroundImage = `linear-gradient(180deg, ${wild.bgTint || 'rgba(59,130,246,0.18)'}, var(--card) 75%)`;
          card.classList.remove('ring-amber-400', 'bg-[var(--secondary)]/85');
          card.classList.add('ring-[var(--success)]', 'bg-[var(--card)]', 'scale-[1.08]');
        }
        if (img) {
          img.classList.remove('is-silhouette');
          img.classList.add('is-filled');
          img.setAttribute('alt', wild.name);
        }
        if (badge) badge.innerHTML = POKEBALL_BADGE_SVG;
        if (nameEl) {
          nameEl.textContent = wild.name;
          nameEl.className = 'text-xs sm:text-sm font-black text-[var(--foreground)] truncate max-w-full';
        }
        playDexFillSound();

        const tDetail = setTimeout(startDetailStage, 1550);
        labState.dialogueTimers.push(tDetail);
      };

      const tScroll = setTimeout(() => {
        const scrollBox = document.getElementById('pogo-dex-scroll');
        const targetCard = document.getElementById('pogo-dex-target-card');
        if (!scrollBox || !targetCard) return;

        // 以 getBoundingClientRect 精準計算目標卡片置中位置，避免 iOS Safari offsetTop 誤差
        const boxRect = scrollBox.getBoundingClientRect();
        const cardRect = targetCard.getBoundingClientRect();
        const startTop = scrollBox.scrollTop;
        const rawTargetTop = startTop + (cardRect.top - boxRect.top) - (boxRect.height - cardRect.height) / 2;
        const maxScroll = Math.max(0, scrollBox.scrollHeight - scrollBox.clientHeight);
        const desiredTop = Math.max(0, Math.min(maxScroll, rawTargetTop));

        const duration = 1250;
        const startTs = performance.now();
        const stepScroll = (now) => {
          if (!document.getElementById('pogo-dex-reveal')) return;
          const p = Math.min(1, (now - startTs) / duration);
          const ease = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
          scrollBox.scrollTop = startTop + (desiredTop - startTop) * ease;
          if (p < 1) {
            requestAnimationFrame(stepScroll);
          } else {
            // 捲動 100% 停止後才亮起金框，停留 1.05 秒看清原本陰影，再觸發實心填色
            scrollBox.scrollTop = desiredTop;
            targetCard.classList.add('ring-4', 'ring-amber-400', 'scale-[1.04]', 'z-10');
            playSelectSound();
            const tFill = setTimeout(startFillStage, 1050);
            labState.dialogueTimers.push(tFill);
          }
        };
        requestAnimationFrame(stepScroll);
      }, 380);

      labState.dialogueTimers.push(tScroll);

      document.getElementById('btn-pogo-dex-speak')?.addEventListener('click', () => speakText(wild.name));
      document.getElementById('btn-pogo-dex-next')?.addEventListener('click', () => {
        overlay.remove();
        playSelectSound();
        if (typeof onNext === 'function') onNext();
      });
    }

    function renderPogoControls() {
      const pg = labState.pogo;
      if (!pg) return;
      const ballId = getPogoBallId();
      const totalBalls = Object.values(pg.bag).reduce((a, b) => a + b, 0);

      if (pg.phase === 'caught') {
        els.labControls.innerHTML = `
          <div class="p-3 rounded-2xl border-2 border-[var(--success)] bg-[var(--card)] flex flex-wrap items-center justify-between gap-3 animate-pop">
            <div class="flex items-center gap-2.5">
              <img src="${pg.wild.img}" alt="${pg.wild.name}" class="w-12 h-12 object-contain" />
              <div>
                <div class="text-xs font-black text-[var(--success)]">${POKEBALL_BADGE_SVG} Gotcha！收服成功！</div>
                <div class="flex items-center">${renderWordWithZhuyin(pg.wild, true)}</div>
              </div>
            </div>
            <div class="flex items-center gap-2">
              <button id="btn-pogo-speak" type="button"
                class="min-h-[64px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-base font-black cursor-pointer">
                🔊 發音
              </button>
              <button id="btn-pogo-next" type="button"
                class="min-h-[64px] px-5 py-2 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-base sm:text-lg font-black cursor-pointer shadow-sm">
                🌿 下一隻寶可夢！
              </button>
            </div>
          </div>`;
        document.getElementById('btn-pogo-speak')?.addEventListener('click', () => speakText(pg.wild.name));
        document.getElementById('btn-pogo-next')?.addEventListener('click', () => {
          playSelectSound();
          spawnPogoNextWild();
        });
        return;
      }

      els.labControls.innerHTML = `
        <div class="space-y-2">
          <!-- 五種球切換列（點擊即時更換手中寶貝球與目標圈顏色） -->
          <div class="grid grid-cols-5 gap-1.5">
            ${SAFARI_BALL_CFG.map(b => {
              const cnt = pg.bag[b.id] || 0;
              const active = ballId === b.id && cnt > 0;
              return `
                <button type="button" data-pogo-ball="${b.id}" ${cnt <= 0 ? 'disabled' : ''}
                  class="min-h-[64px] p-1 rounded-2xl border-2 flex flex-col items-center justify-center gap-0.5 transition cursor-pointer ${active ? 'border-[var(--primary)] bg-[var(--secondary)] ring-2 ring-[var(--primary)] scale-[1.02]' : 'border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)]'} ${cnt <= 0 ? 'opacity-40 cursor-not-allowed' : ''}">
                  <div class="w-6 h-6 sm:w-7 sm:h-7">${b.meta().svg}</div>
                  <div class="text-[11px] font-black truncate max-w-full">${b.name}</div>
                  <div class="text-[11px] font-black text-[var(--primary)] tabular-nums">×${cnt}</div>
                </button>`;
            }).join('')}
          </div>
          <!-- 動作列：餵蔓莓果 / 一鍵投球 / 換一隻 / 補球 -->
          <div class="flex items-center justify-center gap-2">
            <button id="btn-pogo-berry" type="button" ${pg.berryActive || pg.berries <= 0 || pg.phase !== 'ready' ? 'disabled' : ''}
              class="min-h-[64px] px-3.5 py-2 rounded-2xl border-2 border-pink-400/80 bg-[var(--card)] hover:border-pink-500 text-xs sm:text-sm font-black cursor-pointer disabled:opacity-45">
              🍓 ${pg.berryActive ? '已餵食' : `蔓莓果 ×${pg.berries}`}
            </button>
            ${totalBalls > 0 ? `
              <button id="btn-pogo-tap-throw" type="button" ${pg.phase !== 'ready' ? 'disabled' : ''}
                class="min-h-[64px] flex-1 max-w-xs px-4 py-2 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-base sm:text-lg font-black cursor-pointer shadow-sm disabled:opacity-50">
                🎯 一鍵投球（或往上滑）
              </button>
            ` : `
              <button id="btn-pogo-refill" type="button"
                class="min-h-[64px] flex-1 max-w-xs px-4 py-2 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-base font-black cursor-pointer shadow-sm">
                🎁 補滿測試球與莓果
              </button>
            `}
            <button id="btn-pogo-skip" type="button" ${pg.phase !== 'ready' ? 'disabled' : ''}
              class="min-h-[64px] px-3.5 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-xs sm:text-sm font-black cursor-pointer disabled:opacity-45">
              🔄 換一隻
            </button>
          </div>
        </div>`;

      els.labControls.querySelectorAll('[data-pogo-ball]').forEach(btn => {
        btn.addEventListener('click', () => {
          const bid = btn.dataset.pogoBall;
          if ((pg.bag[bid] || 0) <= 0 || pg.phase !== 'ready') return;
          pg.selectedBallId = bid;
          playSelectSound();
          renderPogoControls();
        });
      });
      document.getElementById('btn-pogo-berry')?.addEventListener('click', pogoFeedBerry);
      document.getElementById('btn-pogo-tap-throw')?.addEventListener('click', () => {
        const c = document.getElementById('pogo-canvas');
        if (!c) return;
        const rect = c.getBoundingClientRect();
        pogoLaunchBall(rect.width, rect.height, 0, -600, 0);
      });
      document.getElementById('btn-pogo-refill')?.addEventListener('click', () => {
        pg.bag = { pokeball: 10, greatball: 6, ultraball: 4, masterball: 2, premierball: 3 };
        pg.berries = 10;
        playSelectSound();
        renderPogoControls();
      });
      document.getElementById('btn-pogo-skip')?.addEventListener('click', () => {
        playSelectSound();
        spawnPogoNextWild();
      });
    }

    function renderPogoUI() {
      const pg = labState.pogo;
      if (!pg) return;
      updateLabHud();
      els.labBanner.classList.add('hidden');
      els.labPlayerZone.innerHTML = '';
      els.labEnemyZone.innerHTML = `
        <div class="w-full h-full flex flex-col items-center justify-center relative">
          <canvas id="pogo-canvas" class="w-full h-[320px] sm:h-[360px] rounded-2xl block cursor-grab active:cursor-grabbing" style="touch-action:none;"></canvas>
        </div>`;

      renderPogoControls();

      const canvas = document.getElementById('pogo-canvas');
      if (!canvas) return;
      const ctx = canvas.getContext('2d');

      const getLocalPos = (e) => {
        const r = canvas.getBoundingClientRect();
        return { x: e.clientX - r.left, y: e.clientY - r.top, w: r.width, h: r.height };
      };

      canvas.addEventListener('pointerdown', (e) => {
        if (pg.phase !== 'ready') return;
        const pos = getLocalPos(e);
        const homeX = pos.w * 0.5;
        const homeY = pos.h * 0.84;
        const targetX = pos.w * 0.5;
        const targetY = pos.h * 0.40 - pg.hopY;

        // 點在寶可夢身上也可直接觸發一鍵投球（兼顧不擅長拖曳的小朋友）
        if (Math.hypot(pos.x - targetX, pos.y - targetY) < 72 && Math.hypot(pos.x - homeX, pos.y - homeY) > 76) {
          pogoLaunchBall(pos.w, pos.h, 0, -600, 0);
          return;
        }

        // 抓住下方精靈球開始拖曳／轉曲球
        if (Math.hypot(pos.x - homeX, pos.y - homeY) <= 88 || pos.y > pos.h * 0.62) {
          canvas.setPointerCapture?.(e.pointerId);
          pg.phase = 'dragging';
          pg.drag = {
            active: true,
            pointerId: e.pointerId,
            startX: pos.x,
            startY: pos.y,
            lastX: pos.x,
            lastY: pos.y,
            lastTs: performance.now(),
            vx: 0,
            vy: 0,
            spinAcc: 0,
            points: [{ x: pos.x, y: pos.y, t: performance.now() }]
          };
          pg.ball.x = pos.x;
          pg.ball.y = pos.y;
          pg.ball.rot = 0;
        }
      });

      canvas.addEventListener('pointermove', (e) => {
        if (!pg.drag.active || pg.phase !== 'dragging') return;
        const pos = getLocalPos(e);
        const now = performance.now();
        const dt = Math.max(0.008, (now - pg.drag.lastTs) / 1000);
        const dx = pos.x - pg.drag.lastX;
        const dy = pos.y - pg.drag.lastY;

        // 計算轉圈角速度（旋轉寶貝球集氣曲球！）
        const cx = pos.w * 0.5;
        const cy = pos.h * 0.78;
        const cross = (pg.drag.lastX - cx) * dy - (pg.drag.lastY - cy) * dx;
        if (Math.hypot(dx, dy) > 2) {
          pg.drag.spinAcc = pg.drag.spinAcc * 0.86 + Math.sign(cross) * Math.min(0.45, Math.hypot(dx, dy) / 36);
        }

        pg.drag.vx = dx / dt;
        pg.drag.vy = dy / dt;
        pg.drag.lastX = pos.x;
        pg.drag.lastY = pos.y;
        pg.drag.lastTs = now;
        pg.ball.x = pos.x;
        pg.ball.y = pos.y;
        pg.ball.rot += pg.drag.spinAcc * 0.32;

        if (Math.abs(pg.drag.spinAcc) >= 1.15 && Math.random() < 0.45) {
          addPogoParticles(pg, pos.x + (Math.random() - 0.5) * 28, pos.y + (Math.random() - 0.5) * 28, 1, '#facc15', 45, 'star');
        }
      });

      const endDrag = (e) => {
        if (!pg.drag.active || pg.phase !== 'dragging') return;
        const pos = getLocalPos(e);
        const totalDy = pos.y - pg.drag.startY;
        if (totalDy < -32 || pg.drag.vy < -220) {
          pogoLaunchBall(pos.w, pos.h, pg.drag.vx, pg.drag.vy, pg.drag.spinAcc);
        } else {
          // 滑動距離太短：球溫和彈回手中，不浪費球
          pg.drag.active = false;
          pg.phase = 'ready';
        }
      };
      canvas.addEventListener('pointerup', endDrag);
      canvas.addEventListener('pointercancel', endDrag);

      // 啟動 60fps 2.5D 渲染與物理主迴圈
      stopPogoLoop();
      pg.lastTs = performance.now();
      const loop = (now) => {
        if (!labState.pogo || labState.modeId !== 'pogo_catch') return;
        const dt = Math.min(0.05, (now - pg.lastTs) / 1000);
        pg.lastTs = now;
        pg.t += dt;
        pg.phaseTime += dt;

        // 同步 DPR 清晰畫布
        const rect = canvas.getBoundingClientRect();
        const w = Math.max(280, Math.round(rect.width));
        const h = Math.max(260, Math.round(rect.height));
        const dpr = Math.min(2, window.devicePixelRatio || 1);
        if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
          canvas.width = Math.round(w * dpr);
          canvas.height = Math.round(h * dpr);
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const homeX = w * 0.5;
        const homeY = h * 0.84;
        const targetX = w * 0.5;
        const baseTargetY = h * 0.40;
        const groundY = h * 0.56;

        // 更新目標圈（平順縮放，經典 GO 節奏）
        if (pg.phase === 'ready' || pg.phase === 'dragging') {
          pg.ringRatio -= dt * 0.48;
          if (pg.ringRatio < 0.16) pg.ringRatio = 1.0;

          // 偶爾俏皮跳一下
          pg.hopTimer -= dt;
          if (pg.hopTimer <= 0) {
            pg.hopTimer = 4.2 + Math.random() * 2.5;
            pg.hopStart = pg.t;
          }
          if (pg.hopStart !== undefined) {
            const ht = pg.t - pg.hopStart;
            if (ht < 0.55) {
              pg.hopY = Math.sin((ht / 0.55) * Math.PI) * 34;
            } else {
              pg.hopY = 0;
              pg.hopStart = undefined;
            }
          }
        }

        // 更新餵食蔓莓果飛行動畫
        if (pg.berryFly) {
          pg.berryFly.progress += dt * 2.2;
          if (pg.berryFly.progress >= 1) {
            pg.berryFly = null;
            pg.berryActive = true;
            addPogoParticles(pg, targetX, baseTargetY - 12, 12, '#ec4899', 110, 'heart');
            addPogoPopup(pg, targetX, baseTargetY - 56, '🍓 好開心！更好收服了！', '#ec4899', 18);
            playCorrectSound();
            renderPogoControls();
          }
        }

        // 更新飛行中的精靈球物理
        if (pg.phase === 'flying') {
          const b = pg.ball;
          const gravity = 820;
          b.vx += b.spin * dt;
          b.vy += gravity * dt;
          b.x += b.vx * dt;
          b.y += b.vy * dt;
          b.z += b.vz * dt;
          b.rot += (b.isCurve ? 18 : 10) * dt;
          b.scale = Math.max(0.46, 1 - b.z * 0.52);

          if (Math.random() < 0.65) {
            const st = POGO_BALL_STYLES[b.ballId] || POGO_BALL_STYLES.pokeball;
            addPogoParticles(pg, b.x, b.y, 1, b.isCurve ? '#facc15' : st.trail, 35, b.isCurve ? 'star' : 'dot');
          }

          if (b.z >= 1.0) {
            // 判定是否命中寶可夢
            const curTargetY = baseTargetY - pg.hopY;
            const dist = Math.hypot(b.x - targetX, b.y - curTargetY);
            const ballStyle = POGO_BALL_STYLES[b.ballId] || POGO_BALL_STYLES.pokeball;
            if (dist <= 95 || ballStyle.guaranteed) {
              // 命中！依 Pokémon GO 連續投球倍率 (2 - ringRatio) 與曲球倍率 (×1.7) 計算最終捕獲率
              let throwMult = 1.0;
              let label = '';
              if (ballStyle.guaranteed) {
                label = '✨ 大師球必中！';
              } else if (pg.ringRatio <= 0.36) {
                throwMult = 2.0 - pg.ringRatio; // ~1.64–1.84x
                label = '🌟 Excellent! 太棒了！';
              } else if (pg.ringRatio <= 0.64) {
                throwMult = 2.0 - pg.ringRatio; // ~1.36–1.64x
                label = '✨ Great! 很棒！';
              } else if (pg.ringRatio <= 0.90) {
                throwMult = 2.0 - pg.ringRatio; // ~1.10–1.36x
                label = '👍 Nice! 好球！';
              }
              const curveMult = (b.isCurve && !ballStyle.guaranteed) ? 1.7 : 1.0;
              if (curveMult > 1.0) {
                label = (label ? label + ' ＋ 曲球！' : '🌀 曲球！');
              }
              if (label) addPogoPopup(pg, targetX, curTargetY - 62, label, '#facc15', 22);

              const finalRate = calcPogoCatchProb(pg, {
                ballId: b.ballId,
                berryActive: pg.berryActive,
                throwMult,
                curveMult,
                includePity: true
              });
              pg.willCatch = Math.random() <= finalRate;
              pg.shakeTarget = pg.willCatch ? 3 : (1 + Math.floor(Math.random() * 2));
              pg.shakeCount = 0;

              addPogoParticles(pg, targetX, curTargetY, 18, '#ffffff', 160, 'star');
              playBallImpactSound();
              pg.phase = 'sucking';
              pg.phaseTime = 0;
              b.x = targetX;
              b.y = curTargetY - 22;
              b.scale = 0.56;
            } else {
              // 偏太多沒打中
              addPogoPopup(pg, b.x, b.y - 20, '哎呀！偏了一點！', '#f97316', 18);
              playWrongSound();
              pg.phase = 'ready';
              pg.phaseTime = 0;
              renderPogoControls();
            }
          }
        } else if (pg.phase === 'sucking') {
          if (pg.phaseTime >= 0.45) {
            pg.phase = 'bouncing';
            pg.phaseTime = 0;
          }
        } else if (pg.phase === 'bouncing') {
          const p = Math.min(1, pg.phaseTime / 0.80);
          // 兩段落地彈跳弧線
          const bounce = p < 0.6 ? Math.abs(Math.sin((p / 0.6) * Math.PI)) * 68 : Math.abs(Math.sin(((p - 0.6) / 0.4) * Math.PI)) * 22;
          pg.ball.y = groundY - bounce;
          if (pg.phaseTime >= 0.80) {
            pg.phase = 'shaking';
            pg.phaseTime = 0;
            pg.ball.y = groundY;
            pg.ball.rot = 0;
            // 第一下扭動音效立即同步播放
            playBallWobbleSound(1);
          }
        } else if (pg.phase === 'shaking') {
          const cycle = 0.92;
          const idx = Math.floor(pg.phaseTime / cycle);
          const local = (pg.phaseTime % cycle) / cycle;
          if (idx > pg.shakeCount) {
            pg.shakeCount = idx;
            if (idx < pg.shakeTarget) {
              playBallWobbleSound(idx + 1);
            }
          }
          if (pg.shakeCount >= pg.shakeTarget) {
            if (pg.willCatch) {
              pg.phase = 'caught';
              pg.phaseTime = 0;
              pg.ball.rot = 0;
              if (!pg.caughtList.some(p => p.id === pg.wild.id)) {
                pg.caughtList.push(pg.wild);
              }
              addPogoParticles(pg, targetX, groundY - 24, 24, '#facc15', 180, 'star');
              addPogoPopup(pg, targetX, groundY - 68, '★ ★ ★ Gotcha！收服成功！', '#22c55e', 24);
              playCatchClickFanfareSound();
              launchConfetti();
              updateLabHud();
              renderPogoControls();
              // 確認捕獲後充裕停留 1.8 秒，再跳出圖鑑列表滑動登錄演出
              const caughtPoke = pg.wild;
              const tid = setTimeout(() => {
                if (labState.pogo && labState.modeId === 'pogo_catch') {
                  showPogoDexReveal(caughtPoke, () => spawnPogoNextWild());
                }
              }, 1800);
              labState.dialogueTimers.push(tid);
            } else {
              // 跳出來，不逃跑，且累計溫和保底好感度（避免 5–6 歲卡關）
              pg.escapeCount = (pg.escapeCount || 0) + 1;
              pg.phase = 'ready';
              pg.phaseTime = 0;
              pg.berryActive = false;
              addPogoParticles(pg, targetX, groundY - 12, 16, '#ef4444', 150, 'dot');
              addPogoPopup(pg, targetX, baseTargetY - 58, '呀！跳出來了！再丟一次！', '#ef4444', 20);
              playWrongSound();
              renderPogoControls();
            }
          } else {
            pg.ball.rot = local < 0.55 ? Math.sin(local / 0.55 * Math.PI * 2) * 0.42 : 0;
          }
        }

        // 更新粒子與浮字
        pg.particles = pg.particles.filter(pt => {
          pt.x += pt.vx * dt;
          pt.y += pt.vy * dt;
          pt.vy += 180 * dt;
          pt.life -= dt;
          return pt.life > 0;
        });
        pg.popups = pg.popups.filter(pp => {
          pp.y -= 28 * dt;
          pp.life -= dt;
          return pp.life > 0;
        });

        // ======================== 繪製 2.5D 寶可夢 GO 場景 ========================
        // 1. 天空漸層
        const skyGrad = ctx.createLinearGradient(0, 0, 0, h * 0.55);
        skyGrad.addColorStop(0, '#38bdf8');
        skyGrad.addColorStop(0.65, '#bae6fd');
        skyGrad.addColorStop(1, '#fef9c3');
        ctx.fillStyle = skyGrad;
        ctx.fillRect(0, 0, w, h * 0.55);

        // 2. 緩慢飄動白雲
        ctx.fillStyle = 'rgba(255,255,255,0.72)';
        for (let i = 0; i < 3; i++) {
          const cx = ((pg.t * (10 + i * 4) + i * (w * 0.38)) % (w + 120)) - 60;
          const cy = 26 + i * 24;
          ctx.beginPath();
          ctx.arc(cx, cy, 18, 0, Math.PI * 2);
          ctx.arc(cx + 18, cy - 5, 22, 0, Math.PI * 2);
          ctx.arc(cx + 38, cy, 16, 0, Math.PI * 2);
          ctx.fill();
        }

        // 3. 遠方山丘
        ctx.fillStyle = '#86efac';
        ctx.beginPath();
        ctx.moveTo(0, h * 0.52);
        ctx.quadraticCurveTo(w * 0.25, h * 0.36, w * 0.55, h * 0.49);
        ctx.quadraticCurveTo(w * 0.80, h * 0.39, w, h * 0.50);
        ctx.lineTo(w, h * 0.6);
        ctx.lineTo(0, h * 0.6);
        ctx.closePath();
        ctx.fill();

        // 4. 草地原野
        const grassGrad = ctx.createLinearGradient(0, h * 0.48, 0, h);
        grassGrad.addColorStop(0, '#4ade80');
        grassGrad.addColorStop(0.5, '#22c55e');
        grassGrad.addColorStop(1, '#15803d');
        ctx.fillStyle = grassGrad;
        ctx.fillRect(0, h * 0.48, w, h * 0.52);

        // 5. 畫面極簡化：不顯示階級、CP 或捕獲率文字，僅在餵食蔓莓果時顯示 🍓 圖示
        if (pg.berryActive) {
          ctx.save();
          ctx.fillStyle = 'rgba(255,255,255,0.85)';
          ctx.beginPath();
          ctx.arc(w * 0.5, 24, 16, 0, Math.PI * 2);
          ctx.fill();
          ctx.font = '18px sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('🍓', w * 0.5, 25);
          ctx.restore();
        }

        // 6. 寶可夢地面陰影與立繪
        const showPokemon = (pg.phase === 'ready' || pg.phase === 'dragging' || pg.phase === 'flying' || pg.phase === 'sucking');
        if (showPokemon) {
          const bob = Math.sin(pg.t * 3.0) * 4;
          const curY = baseTargetY - pg.hopY + bob;
          const suckScale = pg.phase === 'sucking' ? Math.max(0.05, 1 - pg.phaseTime / 0.42) : 1;

          // 陰影
          ctx.fillStyle = 'rgba(0,0,0,0.22)';
          ctx.beginPath();
          ctx.ellipse(targetX, groundY + 4, 48 * (1 - pg.hopY / 110) * suckScale, 12 * suckScale, 0, 0, Math.PI * 2);
          ctx.fill();

          if (pg.pokeImg && pg.pokeImg.complete) {
            const drawSize = 136 * suckScale;
            ctx.drawImage(pg.pokeImg, targetX - drawSize / 2, curY - drawSize / 2, drawSize, drawSize);
          }

          // 經典 Pokémon GO 雙層目標圈（白外圈＋彩色內縮圈）
          if (pg.phase === 'ready' || pg.phase === 'dragging') {
            const outerR = 54;
            const ringColor = getPogoRingColor(pg);
            ctx.save();
            ctx.beginPath();
            ctx.arc(targetX, curY, outerR, 0, Math.PI * 2);
            ctx.strokeStyle = 'rgba(255,255,255,0.88)';
            ctx.lineWidth = 3.5;
            ctx.stroke();

            ctx.beginPath();
            ctx.arc(targetX, curY, outerR * pg.ringRatio, 0, Math.PI * 2);
            ctx.strokeStyle = ringColor;
            ctx.lineWidth = 4.5;
            ctx.shadowColor = ringColor;
            ctx.shadowBlur = 10;
            ctx.stroke();
            ctx.restore();
          }
        }

        // 7. 飛行中的蔓莓果
        if (pg.berryFly) {
          const p = pg.berryFly.progress;
          const bx = homeX + (targetX - homeX) * p;
          const by = homeY + (baseTargetY - homeY) * p - Math.sin(p * Math.PI) * 90;
          ctx.font = `${Math.round(32 * (1 - p * 0.35))}px sans-serif`;
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('🍓', bx, by);
        }

        // 8. 精靈球繪製（依狀態：手中 / 拖曳中 / 飛行中 / 落地搖晃 / 收服成功）
        const activeBallId = (pg.phase === 'ready' || pg.phase === 'dragging') ? getPogoBallId() : (pg.ball.ballId || getPogoBallId());
        const totalBalls = Object.values(pg.bag).reduce((a, b) => a + b, 0);
        if (pg.phase === 'ready' && totalBalls > 0) {
          // 往上滑動提示箭頭
          const hintAlpha = 0.45 + Math.sin(pg.t * 4) * 0.25;
          ctx.save();
          ctx.fillStyle = `rgba(255,255,255,${hintAlpha.toFixed(2)})`;
          ctx.font = '900 13px sans-serif';
          ctx.textAlign = 'center';
          ctx.fillText('▲ 往上滑丟球（轉圈可丟曲球！）', homeX, homeY - 46);
          ctx.restore();

          drawPogoPokeball(ctx, homeX, homeY, 30, activeBallId, Math.sin(pg.t * 2.2) * 0.08);
        } else if (pg.phase === 'dragging') {
          drawPogoPokeball(ctx, pg.ball.x, pg.ball.y, 32, activeBallId, pg.ball.rot);
        } else if (pg.phase === 'flying' || pg.phase === 'sucking' || pg.phase === 'bouncing' || pg.phase === 'shaking' || pg.phase === 'caught') {
          // 球落地陰影
          const shadowY = pg.phase === 'flying' ? (homeY + (groundY - homeY) * Math.min(1, pg.ball.z)) : (groundY + 12);
          ctx.fillStyle = 'rgba(0,0,0,0.25)';
          ctx.beginPath();
          ctx.ellipse(pg.ball.x, shadowY, 20 * pg.ball.scale, 6 * pg.ball.scale, 0, 0, Math.PI * 2);
          ctx.fill();

          drawPogoPokeball(ctx, pg.ball.x, pg.ball.y, 30 * pg.ball.scale, activeBallId, pg.ball.rot);
        }

        // 9. 粒子與浮字（Nice / Great / Excellent / 曲球 / Gotcha）
        pg.particles.forEach(pt => {
          ctx.save();
          ctx.globalAlpha = Math.max(0, pt.life / pt.maxLife);
          ctx.fillStyle = pt.color;
          if (pt.shape === 'heart') {
            ctx.font = `${Math.round(pt.size * 3)}px sans-serif`;
            ctx.fillText('💖', pt.x, pt.y);
          } else if (pt.shape === 'star') {
            ctx.font = `${Math.round(pt.size * 3)}px sans-serif`;
            ctx.fillText('★', pt.x, pt.y);
          } else {
            ctx.beginPath();
            ctx.arc(pt.x, pt.y, pt.size, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.restore();
        });

        pg.popups.forEach(pp => {
          ctx.save();
          ctx.globalAlpha = Math.max(0, Math.min(1, pp.life * 1.4));
          ctx.font = `900 ${pp.size}px sans-serif`;
          ctx.textAlign = 'center';
          ctx.strokeStyle = 'rgba(15,23,42,0.85)';
          ctx.lineWidth = 4;
          ctx.strokeText(pp.text, pp.x, pp.y);
          ctx.fillStyle = pp.color;
          ctx.fillText(pp.text, pp.x, pp.y);
          ctx.restore();
        });

        pg.rafId = requestAnimationFrame(loop);
      };
      pg.rafId = requestAnimationFrame(loop);
    }

    function loadNextLabTurn() {
      labState.busy = false;
      labState.enemyHp = 100;
      labState.subPhase = 0;
      updateLabHud();

      const regIdx = REGION_INDEX[state.activeRegion] || REGION_INDEX.kanto;
      const mode = labState.modeId;

      // -----------------------------------------------------------------------
      // Mode 0A: 🎯 寶可夢 GO 擬真滑動投球捕獲（2.5D Canvas 拋物線＋曲球＋蔓莓果）
      // -----------------------------------------------------------------------
      if (mode === 'pogo_catch') {
        renderPogoUI();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 0B: 🌿 草叢投球捕獲（方案一舊版保留）
      // -----------------------------------------------------------------------
      if (mode === 'safari_catch') {
        renderSafariStage();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 1: ⚡ 招式屬性戰（3v3 訓練家對戰：選屬性認字 → 兩招擇一，每招限用一次）
      // -----------------------------------------------------------------------
      if (mode === 'moves4') {
        const tb = labState.trainerBattle;
        if (!tb) return;
        const curEnemy = tb.enemyTeam[tb.enemyIndex];
        labState.busy = true;
        renderTrainerBattleScene();
        playDialogueSequence([
          { text: `對手派出了 ${curEnemy.pokemon.name}！`, tone: 'neutral', durationMs: 2100 }
        ], () => {
          labState.busy = false;
          renderTrainerBattleControls();
        });
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 1.5: ✨ 夢幻屬性戰（1v6：戰前預習 Switch 屬性圖示 → 夢幻 1 隻挑戰 6 隻）
      // -----------------------------------------------------------------------
      if (mode === 'mew_battle') {
        const mb = labState.mewBattle;
        if (!mb) return;
        if (mb.phase === 'preview') {
          renderMewPreview();
        } else {
          renderMewBattleScene();
          renderMewBattleControls();
        }
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 2: 🔥 屬性部首道館戰（部首歸類剋制）
      // -----------------------------------------------------------------------
      if (mode === 'radical') {
        const validGroups = RADICAL_GROUPS.map(g => ({
          ...g,
          members: regIdx.pool.filter(p => g.chars.test(p.name))
        })).filter(g => g.members.length > 0);
        const targetGroup = shuffle(validGroups)[0];
        const enemy = shuffle(targetGroup.members)[0];
        labState.enemy = enemy;

        const wrongGroups = shuffle(validGroups.filter(g => g.id !== targetGroup.id)).slice(0, 3);
        const choices = shuffle([targetGroup, ...wrongGroups]);

        renderStandardBattleScene({
          enemyLabel: `道館挑戰：${enemy.code}`,
          enemyExtraHtml: `<div class="px-3 py-1.5 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)]">${renderWordWithZhuyin(enemy, true)}</div>`
        });
        setLabBanner('🔥 看名字裡的國字部首，選出正確的屬性招式！');
        speakText(enemy.name);

        els.labControls.innerHTML = `<div class="grid grid-cols-2 gap-3">${choices.map(g => `
          <button type="button" data-rad="${g.id}" class="lab-opt min-h-[68px] px-4 py-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center gap-2.5 text-base sm:text-lg font-black shadow-sm">
            <span class="text-2xl leading-none">${g.icon}</span>
            <span>${g.label}</span>
          </button>`).join('')}</div>`;

        els.labControls.querySelectorAll('.lab-opt').forEach(btn => {
          btn.addEventListener('click', () => {
            if (labState.busy) return;
            if (btn.dataset.rad === targetGroup.id) {
              labState.busy = true;
              labState.enemyHp = 0;
              state.caughtIds.add(enemy.id);
              renderStandardBattleScene({
                enemyLabel: `${enemy.name}（效果絕佳！）`,
                enemyExtraHtml: `<div class="px-3 py-1.5 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--success)]">${renderWordWithZhuyin(enemy, true)}</div>`
              });
              setLabBanner(`💥 效果絕佳！「${enemy.name}」屬於 ${targetGroup.icon} ${targetGroup.label}！`, 'good');
              triggerAttackAnim(true, advanceLabTurn);
            } else {
              recordLabMiss(enemy.id);
              btn.classList.add('is-wrong');
              setLabBanner('💡 效果不太好，再看看名字裡的哪個字代表屬性喔！', 'warn');
              setTimeout(() => btn.classList.remove('is-wrong'), 450);
            }
          });
        });
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 3: 🧩 招式拼字連擊（逐字組詞攻擊）
      // -----------------------------------------------------------------------
      if (mode === 'spell') {
        const pool3 = (regIdx.byLen.get(3) || regIdx.pool).filter(p => p.len >= 2 && p.len <= 4);
        const enemy = shuffle(pool3)[0];
        labState.enemy = enemy;
        labState.spellProgress = 0;

        const tiles = shuffle(enemy.chars.map((c, idx) => ({ ...c, origIdx: idx, used: false })));

        const renderSpellUI = () => {
          const slotsHtml = enemy.chars.map((c, i) => {
            const filled = i < labState.spellProgress;
            return `<div class="min-w-[54px] h-[54px] px-2 rounded-xl border-2 flex items-center justify-center text-2xl font-black ${filled ? 'border-[var(--success)] bg-[var(--secondary)]' : 'border-dashed border-[var(--border)] bg-[var(--background)]'}">${filled ? c.ch : ''}</div>`;
          }).join('');

          renderStandardBattleScene({
            enemyLabel: `拼字連擊 ${enemy.code}`,
            enemyExtraHtml: `<button id="btn-spell-speak" type="button" class="w-12 h-12 rounded-2xl border-2 border-[var(--border)] bg-[var(--secondary)] text-xl cursor-pointer shadow-xs" title="聽提示">🔊</button>`
          });
          document.getElementById('btn-spell-speak')?.addEventListener('click', () => speakText(enemy.name));

          els.labControls.innerHTML = `
            <div class="flex items-center justify-center gap-2 pb-1">${slotsHtml}</div>
            <div class="flex flex-wrap items-center justify-center gap-3">
              ${tiles.map((t, ti) => `
                <button type="button" data-tile="${ti}" ${t.used ? 'disabled' : ''}
                  class="min-w-[74px] min-h-[68px] px-4 py-2 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] disabled:opacity-30 cursor-pointer flex items-center justify-center shadow-sm">
                  <span class="char-unit">
                    <span class="char-glyph-sm">${t.ch}</span>
                    <span class="zhuyin-col">${t.tone === '˙' ? '<span class="zhuyin-neutral">˙</span>' : ''}<span class="zhuyin-phonetic">${t.syms.map(s => `<span>${s}</span>`).join('')}${t.tone && t.tone !== '˙' ? `<span class="zhuyin-tone">${t.tone}</span>` : ''}</span></span>
                  </span>
                </button>`).join('')}
            </div>`;

          els.labControls.querySelectorAll('[data-tile]').forEach(btn => {
            btn.addEventListener('click', () => {
              if (labState.busy) return;
              const ti = Number(btn.dataset.tile);
              const tile = tiles[ti];
              const expectedChar = enemy.chars[labState.spellProgress].ch;
              if (tile.ch === expectedChar) {
                tile.used = true;
                labState.spellProgress += 1;
                labState.enemyHp = Math.max(0, Math.round((1 - labState.spellProgress / enemy.chars.length) * 100));
                if (labState.spellProgress >= enemy.chars.length) {
                  labState.busy = true;
                  state.caughtIds.add(enemy.id);
                  renderSpellUI();
                  setLabBanner(`💥 ${enemy.chars.length} 連擊必殺！「${enemy.name}」拼字完成！`, 'good');
                  speakText(enemy.name);
                  triggerAttackAnim(true, advanceLabTurn);
                } else {
                  playCorrectSound();
                  setLabBanner(`⚡ ${labState.spellProgress} HIT！繼續點下一個字！`, 'good');
                  renderSpellUI();
                }
              } else {
                recordLabMiss(enemy.id);
                btn.classList.add('is-wrong');
                setLabBanner('💡 順序不太對喔！點旁邊 🔊 聽聽看哪個字在前面！', 'warn');
                setTimeout(() => btn.classList.remove('is-wrong'), 450);
              }
            });
          });
        };

        setLabBanner('🧩 依正確順序點擊字塊，發動拼字連擊！');
        speakText(enemy.name);
        renderSpellUI();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 4: 🎯 精靈球收服戰（弱化＋捕捉二階段）
      // -----------------------------------------------------------------------
      if (mode === 'catch') {
        const enemy = shuffle(regIdx.pool)[0];
        labState.enemy = enemy;
        labState.subPhase = 1; // 1 = 削弱, 2 = 精靈球捕捉

        const renderCatchPhase = () => {
          const isPhase2 = labState.subPhase === 2;
          const opts = labPickSameLenOptions(enemy, 3, isPhase2);
          renderStandardBattleScene({
            enemyLabel: isPhase2 ? `🎯 紅血可收服！${enemy.code}` : `野生寶可夢 ${enemy.code}`,
            enemyExtraHtml: isPhase2 ? `<span class="text-3xl animate-bounce" aria-hidden="true">🔴</span>` : ''
          });
          setLabBanner(isPhase2 ? '🎯 第 2 階段：相似字決戰！選對就丟出精靈球收服！' : '⚔️ 第 1 階段：先選出正確名字削弱體力！');

          els.labControls.innerHTML = `<div class="grid grid-cols-1 sm:grid-cols-3 gap-3">${opts.map(o => `
            <button type="button" data-ans="${o.id}" class="lab-opt min-h-[68px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center shadow-sm">
              ${renderWordWithZhuyin(o, true)}
            </button>`).join('')}</div>`;

          els.labControls.querySelectorAll('.lab-opt').forEach(btn => {
            btn.addEventListener('click', () => {
              if (labState.busy) return;
              if (btn.dataset.ans === enemy.id) {
                if (labState.subPhase === 1) {
                  labState.enemyHp = 22;
                  labState.subPhase = 2;
                  triggerAttackAnim(false);
                  setLabBanner('⚡ 削弱成功！快準備丟精靈球收服！', 'good');
                  setTimeout(renderCatchPhase, 550);
                } else {
                  labState.busy = true;
                  labState.enemyHp = 0;
                  state.caughtIds.add(enemy.id);
                  renderStandardBattleScene({ enemyLabel: `✨ 收服了 ${enemy.name}！`, enemyExtraHtml: `<span class="text-3xl">✨🔴✨</span>` });
                  setLabBanner(`🎯 叮咚！成功收服「${enemy.name}」登錄圖鑑！`, 'good');
                  speakText(`收服了${enemy.name}`);
                  triggerAttackAnim(true, advanceLabTurn);
                }
              } else {
                recordLabMiss(enemy.id);
                btn.classList.add('is-wrong');
                setLabBanner('💨 精靈球差一點點！再看一次名字！', 'warn');
                setTimeout(() => btn.classList.remove('is-wrong'), 450);
              }
            });
          });
        };
        renderCatchPhase();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 5: 🧬 連勝進化之路（進化家族認字）
      // -----------------------------------------------------------------------
      if (mode === 'evolve') {
        const stageIdx = Math.min(2, Math.floor(labState.step / 2));
        labState.partner = POKEMON_BY_ID.get(labState.evolveChain[stageIdx]);
        const chainMembers = labState.evolveChain.map(id => POKEMON_BY_ID.get(id)).filter(Boolean);
        // 考驗辨識本進化家族的成員（交替出同家族與同字數干擾）
        const enemy = chainMembers[labState.step % chainMembers.length];
        labState.enemy = enemy;
        const opts = shuffle(chainMembers);

        renderStandardBattleScene({
          enemyLabel: `進化特訓・第 ${stageIdx + 1} 階`,
          playerExtraHtml: `<span class="px-2.5 py-1 rounded-xl bg-[var(--secondary)] border border-[var(--border)] text-xs font-black">Lv.${(stageIdx + 1) * 16}</span>`
        });
        setLabBanner(`🧬 仔細分辨進化家族！圖片裡是哪一隻？`);

        els.labControls.innerHTML = `<div class="grid grid-cols-1 sm:grid-cols-3 gap-3">${opts.map(o => `
          <button type="button" data-ans="${o.id}" class="lab-opt min-h-[68px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center shadow-sm">
            ${renderWordWithZhuyin(o, true)}
          </button>`).join('')}</div>`;

        els.labControls.querySelectorAll('.lab-opt').forEach(btn => {
          btn.addEventListener('click', () => {
            if (labState.busy) return;
            if (btn.dataset.ans === enemy.id) {
              labState.busy = true;
              labState.enemyHp = 0;
              state.caughtIds.add(enemy.id);
              const willEvolve = (labState.step === 1 || labState.step === 3);
              if (willEvolve) {
                const nextStage = Math.min(2, stageIdx + 1);
                const evolved = POKEMON_BY_ID.get(labState.evolveChain[nextStage]);
                labState.partner = evolved;
                renderStandardBattleScene({ enemyLabel: `${enemy.name} ✅` });
                const pImg = document.getElementById('lab-player-img');
                if (pImg) pImg.classList.add('anim-evolve');
                setLabBanner(`✨ 恭喜！夥伴進化成「${evolved.name}」了！`, 'good');
                speakText(`進化成${evolved.name}`);
                playFanfareSound();
                launchConfetti();
                setTimeout(advanceLabTurn, 1300);
              } else {
                renderStandardBattleScene({ enemyLabel: `${enemy.name} ✅` });
                setLabBanner(`🧬 答對了！這隻是「${enemy.name}」！`, 'good');
                speakText(enemy.name);
                triggerAttackAnim(false, advanceLabTurn);
              }
            } else {
              recordLabMiss(enemy.id);
              btn.classList.add('is-wrong');
              setLabBanner('💡 進化家族名字很像喔！再比較一下不同的字！', 'warn');
              setTimeout(() => btn.classList.remove('is-wrong'), 450);
            }
          });
        });
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 6: 👂 剪影聽音防禦戰（聽音辨字反擊）
      // -----------------------------------------------------------------------
      if (mode === 'silhouette') {
        const enemy = shuffle(regIdx.pool)[0];
        labState.enemy = enemy;
        const opts = labPickSameLenOptions(enemy, 3, false);

        renderStandardBattleScene({
          enemyLabel: '❓ 神秘剪影寶可夢',
          silhouette: true,
          enemyExtraHtml: `<button id="btn-sil-speak" type="button" class="min-w-[64px] min-h-[64px] px-3 rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-2xl cursor-pointer shadow-sm" title="再聽一次">🔊</button>`
        });
        document.getElementById('btn-sil-speak')?.addEventListener('click', () => speakText(enemy.name));
        setLabBanner('👂 仔細聽名字，舉起正確的國字盾牌反擊！');
        setTimeout(() => speakText(enemy.name), 220);

        els.labControls.innerHTML = `<div class="grid grid-cols-1 sm:grid-cols-3 gap-3">${opts.map(o => `
          <button type="button" data-ans="${o.id}" class="lab-opt min-h-[68px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center gap-2 shadow-sm">
            <span class="text-xl" aria-hidden="true">🛡️</span>
            <span>${renderWordWithZhuyin(o, true)}</span>
          </button>`).join('')}</div>`;

        els.labControls.querySelectorAll('.lab-opt').forEach(btn => {
          btn.addEventListener('click', () => {
            if (labState.busy) return;
            if (btn.dataset.ans === enemy.id) {
              labState.busy = true;
              labState.enemyHp = 0;
              state.caughtIds.add(enemy.id);
              renderStandardBattleScene({ enemyLabel: `✨ 正解：${enemy.name}！`, silhouette: false });
              setLabBanner(`🛡️ 完美防禦並反擊！原來是「${enemy.name}」！`, 'good');
              triggerAttackAnim(true, advanceLabTurn);
            } else {
              recordLabMiss(enemy.id);
              btn.classList.add('is-wrong');
              setLabBanner('💡 再按 🔊 聽一次發音，選出正確盾牌！', 'warn');
              setTimeout(() => btn.classList.remove('is-wrong'), 450);
            }
          });
        });
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 7: 🔍 解除混亂・抓出錯別字（形近字偵探）
      // -----------------------------------------------------------------------
      if (mode === 'typo') {
        const candidates = regIdx.pool.filter(p => Array.from(p.name).some(ch => CONFUSABLE_CHAR_MAP[ch]));
        const enemy = shuffle(candidates.length ? candidates : regIdx.pool)[0];
        labState.enemy = enemy;
        const validIdxs = Array.from(enemy.name).map((ch, i) => CONFUSABLE_CHAR_MAP[ch] ? i : -1).filter(i => i >= 0);
        const typoIdx = validIdxs.length ? validIdxs[Math.floor(Math.random() * validIdxs.length)] : 0;
        const realChar = enemy.name[typoIdx];
        const fakeChar = CONFUSABLE_CHAR_MAP[realChar] || '大';
        labState.typoIndex = typoIdx;
        labState.typoFakeChar = fakeChar;
        labState.subPhase = 1; // 1 = 點出怪怪的字, 2 = 選回正確的字

        const renderTypoPhase = () => {
          renderStandardBattleScene({
            enemyLabel: labState.subPhase === 1 ? '💫 混亂中！抓出錯別字' : '🔧 把正確的字換回來！'
          });
          if (labState.subPhase === 1) {
            setLabBanner('🔍 敵人施放了混亂！哪一個字長得怪怪的？點出來！');
            els.labControls.innerHTML = `<div class="flex items-center justify-center gap-3 flex-wrap">${
              Array.from(enemy.name).map((ch, idx) => {
                const shown = idx === typoIdx ? fakeChar : ch;
                return `<button type="button" data-typo-idx="${idx}" class="min-w-[76px] min-h-[72px] px-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-3xl font-black cursor-pointer shadow-sm">${shown}</button>`;
              }).join('')
            }</div>`;
            els.labControls.querySelectorAll('[data-typo-idx]').forEach(btn => {
              btn.addEventListener('click', () => {
                if (Number(btn.dataset.typoIdx) === typoIdx) {
                  playCorrectSound();
                  labState.subPhase = 2;
                  renderTypoPhase();
                } else {
                  recordLabMiss(enemy.id);
                  btn.classList.add('is-wrong');
                  setLabBanner('💡 這個字是對的喔！找找看哪一個字怪怪的！', 'warn');
                  setTimeout(() => btn.classList.remove('is-wrong'), 450);
                }
              });
            });
          } else {
            setLabBanner(`✨ 抓到了！「${fakeChar}」應該換成哪一個正確的字？`);
            const extraFake = shuffle(Object.values(CONFUSABLE_CHAR_MAP).filter(c => c !== realChar && c !== fakeChar))[0] || '木';
            const charOpts = shuffle([realChar, fakeChar, extraFake]);
            els.labControls.innerHTML = `<div class="grid grid-cols-3 gap-3 max-w-md mx-auto">${
              charOpts.map(ch => `<button type="button" data-fix-char="${ch}" class="min-h-[72px] rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] text-3xl font-black cursor-pointer shadow-sm">${ch}</button>`).join('')
            }</div>`;
            els.labControls.querySelectorAll('[data-fix-char]').forEach(btn => {
              btn.addEventListener('click', () => {
                if (labState.busy) return;
                if (btn.dataset.fixChar === realChar) {
                  labState.busy = true;
                  labState.enemyHp = 0;
                  state.caughtIds.add(enemy.id);
                  renderStandardBattleScene({ enemyLabel: `✨ ${enemy.name}（混亂解除！）` });
                  setLabBanner(`💥 混亂解除！正確名字是「${enemy.name}」！`, 'good');
                  speakText(enemy.name);
                  triggerAttackAnim(true, advanceLabTurn);
                } else {
                  recordLabMiss(enemy.id);
                  btn.classList.add('is-wrong');
                  setLabBanner('💡 再仔細看筆畫喔！', 'warn');
                  setTimeout(() => btn.classList.remove('is-wrong'), 450);
                }
              });
            });
          }
        };
        speakText(enemy.name);
        renderTypoPhase();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 8: 🤝 雙打合體技（2v2 兩次點擊配對對戰）
      // -----------------------------------------------------------------------
      if (mode === 'double') {
        const pair = pickFromPool(regIdx.byLen.get(3) || regIdx.pool, 2);
        const names = shuffle([...pair]);
        labState.doubleEnemies = pair;
        labState.doubleMatched = new Set();
        labState.doubleSelectedEnemyId = null;

        const renderDoubleUI = () => {
          els.labEnemyZone.innerHTML = `<div class="w-full grid grid-cols-2 gap-3">${pair.map(e => {
            const done = labState.doubleMatched.has(e.id);
            const sel = labState.doubleSelectedEnemyId === e.id;
            return `<button type="button" data-dbl-enemy="${e.id}" ${done ? 'disabled' : ''}
              class="min-h-[92px] p-2.5 rounded-2xl border-2 cursor-pointer flex items-center justify-center gap-2 transition ${done ? 'border-[var(--success)] opacity-60' : (sel ? 'border-[var(--primary)] ring-2 ring-[var(--primary)] bg-[var(--secondary)]' : 'border-[var(--border)] bg-[var(--background)]')}">
              <img src="${e.img}" alt="${e.code}" class="poke-img w-20 h-20 object-contain" />
              <span class="text-sm font-black">${done ? '✅' : (sel ? '👈 選名字' : '點我')}</span>
            </button>`;
          }).join('')}</div>`;

          els.labPlayerZone.innerHTML = `<div class="w-full text-center text-xs sm:text-sm font-black text-[var(--primary)]">🤝 雙打進度：${labState.doubleMatched.size} / 2 組（點上面寶可夢 ➔ 再點下面名字）</div>`;

          els.labControls.innerHTML = `<div class="grid grid-cols-2 gap-3">${names.map(n => {
            const done = labState.doubleMatched.has(n.id);
            return `<button type="button" data-dbl-name="${n.id}" ${done ? 'disabled' : ''}
              class="min-h-[72px] p-3 rounded-2xl border-2 cursor-pointer flex items-center justify-center shadow-sm ${done ? 'border-[var(--success)] opacity-50 bg-[var(--secondary)]' : 'border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)]'}">
              ${renderWordWithZhuyin(n, true)}
            </button>`;
          }).join('')}</div>`;

          els.labEnemyZone.querySelectorAll('[data-dbl-enemy]').forEach(btn => {
            btn.addEventListener('click', () => {
              if (labState.busy) return;
              playSelectSound();
              labState.doubleSelectedEnemyId = btn.dataset.dblEnemy;
              renderDoubleUI();
            });
          });

          els.labControls.querySelectorAll('[data-dbl-name]').forEach(btn => {
            btn.addEventListener('click', () => {
              if (labState.busy) return;
              if (!labState.doubleSelectedEnemyId) {
                setLabBanner('👆 先點上面一隻寶可夢，再點牠的名字喔！', 'warn');
                return;
              }
              const targetId = labState.doubleSelectedEnemyId;
              if (btn.dataset.dblName === targetId) {
                labState.doubleMatched.add(targetId);
                labState.doubleSelectedEnemyId = null;
                state.caughtIds.add(targetId);
                const p = POKEMON_BY_ID.get(targetId);
                if (p) speakText(p.name);
                if (labState.doubleMatched.size >= 2) {
                  labState.busy = true;
                  renderDoubleUI();
                  setLabBanner('💥 雙打合體必殺技！兩隻全部收服！', 'good');
                  playFanfareSound();
                  setTimeout(advanceLabTurn, 1000);
                } else {
                  playCorrectSound();
                  setLabBanner('⚡ 配對成功 1 組！再把另一隻也連起來！', 'good');
                  renderDoubleUI();
                }
              } else {
                recordLabMiss(targetId);
                btn.classList.add('is-wrong');
                setLabBanner('💡 這不是牠的名字喔，再試一次！', 'warn');
                setTimeout(() => btn.classList.remove('is-wrong'), 450);
              }
            });
          });
        };

        setLabBanner('🤝 雙打合體戰！點上面寶可夢 ➔ 再點下面對應國字！');
        renderDoubleUI();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 9: 💊 寶可夢中心補血特訓（錯題溫和複習）
      // -----------------------------------------------------------------------
      if (mode === 'center') {
        const patient = labState.centerQueue[labState.step % labState.centerQueue.length];
        labState.enemy = patient;
        labState.enemyHp = 25; // 疲憊等待治療
        labState.subPhase = 1; // 1 = 喬伊小姐閃卡複習, 2 = 1v2 溫和認字補血

        const renderCenterPhase = () => {
          if (labState.subPhase === 1) {
            els.labEnemyZone.innerHTML = `
              <div class="w-full flex flex-col items-center gap-2 py-1">
                <div class="text-sm font-black text-pink-500">🏥 寶可夢中心・溫和特訓</div>
                <img src="${patient.img}" alt="${patient.name}" class="poke-img w-28 h-28 object-contain" />
                <div class="flex items-center justify-center">${renderWordWithZhuyin(patient, false)}</div>
              </div>`;
            els.labPlayerZone.innerHTML = '';
            setLabBanner('💊 先記住牠的名字，等一下答對就幫牠補滿體力！');
            speakText(patient.name);

            els.labControls.innerHTML = `
              <div class="grid grid-cols-2 gap-3">
                <button id="btn-center-speak" type="button" class="min-h-[64px] rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] text-base font-black cursor-pointer flex items-center justify-center gap-2 shadow-sm">
                  <span class="text-2xl">🔊</span><span>再聽一次</span>
                </button>
                <button id="btn-center-heal" type="button" class="min-h-[64px] rounded-2xl border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] text-base font-black cursor-pointer flex items-center justify-center gap-2 shadow-md">
                  <span>❤️ 開始補血測驗</span>
                </button>
              </div>`;
            document.getElementById('btn-center-speak').addEventListener('click', () => speakText(patient.name));
            document.getElementById('btn-center-heal').addEventListener('click', () => {
              playSelectSound();
              labState.subPhase = 2;
              renderCenterPhase();
            });
          } else {
            const opts = labPickSameLenOptions(patient, 2, false);
            renderStandardBattleScene({ enemyLabel: `❤️ 待回復體力：${patient.code}` });
            setLabBanner('💖 選出正確名字，幫寶可夢補滿愛心體力！');

            els.labControls.innerHTML = `<div class="grid grid-cols-2 gap-3">${opts.map(o => `
              <button type="button" data-ans="${o.id}" class="lab-opt min-h-[72px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center shadow-sm">
                ${renderWordWithZhuyin(o, true)}
              </button>`).join('')}</div>`;

            els.labControls.querySelectorAll('.lab-opt').forEach(btn => {
              btn.addEventListener('click', () => {
                if (labState.busy) return;
                if (btn.dataset.ans === patient.id) {
                  labState.busy = true;
                  labState.enemyHp = 100;
                  sessionLabWrongIds.delete(patient.id);
                  renderStandardBattleScene({ enemyLabel: `💖 ${patient.name} 體力全滿！`, enemyExtraHtml: `<span class="text-3xl">💖✨</span>` });
                  setLabBanner(`💊 太棒了！「${patient.name}」活力滿滿地恢復了！`, 'good');
                  speakText(patient.name);
                  playFanfareSound();
                  setTimeout(advanceLabTurn, 1000);
                } else {
                  playWrongSound();
                  btn.classList.add('is-wrong');
                  setLabBanner('💗 沒關係，再看一次字形慢慢選！', 'warn');
                  setTimeout(() => btn.classList.remove('is-wrong'), 450);
                }
              });
            });
          }
        };
        renderCenterPhase();
        return;
      }

      // -----------------------------------------------------------------------
      // Mode 10: 👑 道館徽章車輪戰（4 關階段驗收：2字 → 3字 → 4字 → 撞字天王）
      // -----------------------------------------------------------------------
      if (mode === 'gym') {
        const gymIdx = Math.floor(labState.step / 2); // 0..3
        labState.gymBadgesEarned = gymIdx;
        renderGymBadges();

        const gymConfig = [
          { title: '🌱 第一道館・二字道館', len: 2, similar: false },
          { title: '🌊 第二道館・三字道館', len: 3, similar: false },
          { title: '🔥 第三道館・四字道館', len: 4, similar: false },
          { title: '⚡ 最終天王・撞字天王', len: 3, similar: true }
        ][gymIdx];

        const pool = regIdx.byLen.get(gymConfig.len) || regIdx.pool;
        const enemy = shuffle(pool)[0];
        labState.enemy = enemy;
        const opts = labPickSameLenOptions(enemy, 3, gymConfig.similar);

        renderStandardBattleScene({ enemyLabel: `${gymConfig.title} (${(labState.step % 2) + 1}/2)` });
        setLabBanner(`👑 ${gymConfig.title}！打敗對手贏取道館徽章！`);

        els.labControls.innerHTML = `<div class="grid grid-cols-1 sm:grid-cols-3 gap-3">${opts.map(o => `
          <button type="button" data-ans="${o.id}" class="lab-opt min-h-[68px] p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] cursor-pointer flex items-center justify-center shadow-sm">
            ${renderWordWithZhuyin(o, true)}
          </button>`).join('')}</div>`;

        els.labControls.querySelectorAll('.lab-opt').forEach(btn => {
          btn.addEventListener('click', () => {
            if (labState.busy) return;
            if (btn.dataset.ans === enemy.id) {
              labState.busy = true;
              labState.enemyHp = 0;
              state.caughtIds.add(enemy.id);
              const earnedBadgeNow = (labState.step % 2 === 1);
              if (earnedBadgeNow) {
                labState.gymBadgesEarned = gymIdx + 1;
                renderGymBadges();
              }
              renderStandardBattleScene({ enemyLabel: `${enemy.name} ✅` });
              setLabBanner(earnedBadgeNow ? `🏅 恭喜打敗 ${gymConfig.title}，獲得道館徽章！` : `⚡ 命中「${enemy.name}」！再贏 1 場就拿徽章！`, 'good');
              speakText(enemy.name);
              triggerAttackAnim(earnedBadgeNow, advanceLabTurn);
            } else {
              recordLabMiss(enemy.id);
              btn.classList.add('is-wrong');
              setLabBanner('💡 道館館主閃過了！再仔細看一次名字！', 'warn');
              setTimeout(() => btn.classList.remove('is-wrong'), 450);
            }
          });
        });
      }
    }

    els.btnLabExit.addEventListener('click', () => {
      clearLabDialogueTimers();
      playSelectSound();
      showScreen('home', 'left');
    });
    els.btnLabZhuyin.addEventListener('click', toggleZhuyin);
    els.btnLabSound.addEventListener('click', toggleSound);

    // =========================================================================
    // 19. 訓練家 ID 系統（Cookie 紀錄、歷代御三家／訓練家頭像、個人檔案與切換）
    // =========================================================================
    const COOKIE_TRAINERS_KEY = 'pm_trainers_index';
    const COOKIE_ACTIVE_KEY = 'pm_active_trainer';
    const LS_STATS_PREFIX = 'pm_trainer_stats_';

    // 歷代基礎御三家寶可夢（關都 / 城都 / 豐緣 / 帕底亞 共 12 隻）
    const STARTER_AVATAR_IDS = ['1', '4', '7', '152', '155', '158', '252', '255', '258', '906', '909', '912'];

    // 歷代本傳遊戲經典訓練家精靈圖（12 款，內嵌離線不破圖）
    const CLASSIC_TRAINER_AVATARS = __TRAINER_AVATARS_JSON__;

    function renderClassicTrainerSvg(t) {
      return `
        <div class="w-full h-full flex items-center justify-center rounded-xl overflow-hidden" style="background: ${t.bg || 'transparent'};">
          <img src="${t.img}" alt="${t.name}" class="w-full h-full object-contain" style="image-rendering: pixelated;" />
        </div>`;
    }

    function renderAvatarHtml(avatarType, avatarId, sizeCls = 'w-full h-full') {
      if (avatarType === 'trainer') {
        const t = CLASSIC_TRAINER_AVATARS.find(x => x.id === avatarId) || CLASSIC_TRAINER_AVATARS[0];
        return `<div class="${sizeCls} flex items-center justify-center">${renderClassicTrainerSvg(t)}</div>`;
      }
      const p = POKEMON_BY_ID.get(String(avatarId)) || POKEMON_BY_ID.get('1');
      if (!p) return '';
      return `<img src="${p.img}" alt="${p.name}" class="${sizeCls} object-contain p-0.5" />`;
    }

    function setCookie(name, value, days = 365) {
      try {
        const maxAge = days * 86400;
        document.cookie = `${encodeURIComponent(name)}=${encodeURIComponent(value)}; max-age=${maxAge}; path=/; SameSite=Lax`;
      } catch (e) {}
    }

    function getCookie(name) {
      try {
        const target = encodeURIComponent(name) + '=';
        const parts = (document.cookie || '').split(';');
        for (const raw of parts) {
          const s = raw.trim();
          if (s.startsWith(target)) return decodeURIComponent(s.slice(target.length));
        }
      } catch (e) {}
      return null;
    }

    const TIER_PASS_SCORE = 80;
    const DEFAULT_UNLOCKED_TIERS = () => ({ kanto: 0, johto: 0, hoenn: 0, paldea: 0, all: 0 });

    function createEmptyStats() {
      return {
        caughtIds: [],
        seenIds: [],
        balls: { pokeball: 0, greatball: 0, ultraball: 0, masterball: 0, premierball: 0 },
        unlockedTierByRegion: DEFAULT_UNLOCKED_TIERS(),
        completedChallenges: 0,
        totalAnswered: 0,
        totalCorrect: 0,
        totalFirstTryCorrect: 0,
        currentStreak: 0,
        bestStreak: 0,
        wrongPokemonCounts: {},
        wrongCharCounts: {},
        correctPokemonCounts: {},
        studyDays: [],
        recentHistory: []
      };
    }

    let trainerIndex = [];
    let activeTrainerId = null;
    let activeTrainerStats = createEmptyStats();
    let creatorAvatarTab = 'pokemon';
    let creatorSelectedAvatar = { type: 'pokemon', id: '1' };

    function loadTrainerIndex() {
      if (IS_DEV_FLAVOR) return;
      let raw = getCookie(COOKIE_TRAINERS_KEY);
      if (!raw) {
        try { raw = localStorage.getItem(COOKIE_TRAINERS_KEY); } catch (e) {}
      }
      try {
        const parsed = raw ? JSON.parse(raw) : [];
        trainerIndex = Array.isArray(parsed) ? parsed : [];
      } catch (e) {
        trainerIndex = [];
      }
      let savedActive = getCookie(COOKIE_ACTIVE_KEY);
      if (!savedActive) {
        try { savedActive = localStorage.getItem(COOKIE_ACTIVE_KEY); } catch (e) {}
      }
      activeTrainerId = trainerIndex.some(t => t.id === savedActive) ? savedActive : null;
    }

    function saveTrainerIndex() {
      if (IS_DEV_FLAVOR) return;
      const compact = trainerIndex.map(t => ({
        id: t.id,
        name: t.name,
        avatarType: t.avatarType,
        avatarId: t.avatarId,
        balls: t.balls || { pokeball: 0, greatball: 0, ultraball: 0, masterball: 0, premierball: 0 },
        caughtCount: t.caughtCount || 0,
        createdAt: t.createdAt
      }));
      const json = JSON.stringify(compact);
      setCookie(COOKIE_TRAINERS_KEY, json, 365);
      try { localStorage.setItem(COOKIE_TRAINERS_KEY, json); } catch (e) {}
      if (activeTrainerId) {
        setCookie(COOKIE_ACTIVE_KEY, activeTrainerId, 365);
        try { localStorage.setItem(COOKIE_ACTIVE_KEY, activeTrainerId); } catch (e) {}
      }
    }

    function loadTrainerStats(trainerId) {
      let raw = null;
      try { raw = localStorage.getItem(LS_STATS_PREFIX + trainerId); } catch (e) {}
      if (!raw) raw = getCookie(LS_STATS_PREFIX + trainerId);
      const base = createEmptyStats();
      if (raw) {
        try {
          const parsed = JSON.parse(raw);
          Object.assign(base, parsed);
          base.balls = Object.assign({ pokeball: 0, greatball: 0, ultraball: 0, masterball: 0, premierball: 0 }, parsed.balls || {});
          base.unlockedTierByRegion = Object.assign(DEFAULT_UNLOCKED_TIERS(), parsed.unlockedTierByRegion || {});
          if (!Array.isArray(base.seenIds)) base.seenIds = [];
        } catch (e) {}
      }
      return base;
    }

    function saveActiveTrainerStats() {
      if (IS_DEV_FLAVOR || !activeTrainerId) return;
      activeTrainerStats.caughtIds = Array.from(state.caughtIds);
      activeTrainerStats.seenIds = Array.from(state.seenIds);
      const meta = trainerIndex.find(t => t.id === activeTrainerId);
      if (meta) {
        meta.balls = { ...activeTrainerStats.balls };
        meta.caughtCount = activeTrainerStats.caughtIds.length;
      }
      saveTrainerIndex();
      try {
        localStorage.setItem(LS_STATS_PREFIX + activeTrainerId, JSON.stringify(activeTrainerStats));
      } catch (e) {}
    }

    function markPokemonSeen(ids) {
      if (!Array.isArray(ids) || !ids.length) return;
      let changed = false;
      for (const id of ids) {
        const sid = String(id);
        if (!state.seenIds.has(sid)) {
          state.seenIds.add(sid);
          changed = true;
        }
      }
      if (changed) saveActiveTrainerStats();
    }

    function getTodayDateStr() {
      const d = new Date();
      return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    }

    function getTrainerTotalBalls(ballsObj) {
      const b = ballsObj || activeTrainerStats.balls || {};
      return (b.pokeball || 0) + (b.greatball || 0) + (b.ultraball || 0) + (b.masterball || 0) + (b.premierball || 0);
    }

    function getTrainerUnlockedTier(regionId) {
      if (IS_DEV_FLAVOR) return 3;
      const map = activeTrainerStats.unlockedTierByRegion || DEFAULT_UNLOCKED_TIERS();
      const val = Number(map[regionId] ?? 0);
      return Math.max(0, Math.min(3, Number.isFinite(val) ? val : 0));
    }

    function evaluateTierUnlock(regionId, tierIdx, score) {
      if (IS_DEV_FLAVOR) return { unlockedNow: false, nextTierName: '', needsHigherScore: false };
      const currentUnlocked = getTrainerUnlockedTier(regionId);
      const tiers = getQuickTiers(regionId);
      if (score >= TIER_PASS_SCORE) {
        if (tierIdx >= currentUnlocked && currentUnlocked < tiers.length - 1) {
          const nextIdx = Math.min(tiers.length - 1, tierIdx + 1);
          if (!activeTrainerStats.unlockedTierByRegion) {
            activeTrainerStats.unlockedTierByRegion = DEFAULT_UNLOCKED_TIERS();
          }
          activeTrainerStats.unlockedTierByRegion[regionId] = nextIdx;
          saveActiveTrainerStats();
          renderQuickTiers();
          return {
            unlockedNow: true,
            nextTierName: tiers[nextIdx] ? tiers[nextIdx].name : '',
            needsHigherScore: false
          };
        }
        return { unlockedNow: false, nextTierName: '', needsHigherScore: false };
      }
      return {
        unlockedNow: false,
        nextTierName: '',
        needsHigherScore: (tierIdx === currentUnlocked && currentUnlocked < tiers.length - 1)
      };
    }

    function syncHeaderTrainerUI() {
      const meta = trainerIndex.find(t => t.id === activeTrainerId);
      if (!meta) return;
      els.headerTrainerName.textContent = meta.name;
      els.headerTrainerAvatar.innerHTML = renderAvatarHtml(meta.avatarType, meta.avatarId);
      updateStatusUI();
    }

    function selectTrainerAndEnterHome(trainerId) {
      const meta = trainerIndex.find(t => t.id === trainerId);
      if (!meta) return;
      activeTrainerId = trainerId;
      activeTrainerStats = loadTrainerStats(trainerId);
      if (getTrainerTotalBalls(activeTrainerStats.balls) === 0 && getTrainerTotalBalls(meta.balls) > 0) {
        activeTrainerStats.balls = { ...meta.balls };
      }
      state.caughtIds = new Set(activeTrainerStats.caughtIds || []);
      state.seenIds = new Set([...(activeTrainerStats.seenIds || []), ...(activeTrainerStats.caughtIds || [])]);
      state.stars = getTrainerTotalBalls(activeTrainerStats.balls);
      saveTrainerIndex();
      syncHeaderTrainerUI();
      renderQuickTiers();
      showScreen('home', 'right');
    }

    function recordTrainerMatchResult(pokemonId, isCorrect, isFirstTry) {
      if (!activeTrainerId) return;
      const today = getTodayDateStr();
      if (!activeTrainerStats.studyDays.includes(today)) {
        activeTrainerStats.studyDays.push(today);
      }
      if (isCorrect) {
        activeTrainerStats.totalAnswered += 1;
        activeTrainerStats.totalCorrect += 1;
        if (isFirstTry) {
          activeTrainerStats.totalFirstTryCorrect += 1;
          activeTrainerStats.currentStreak += 1;
          if (activeTrainerStats.currentStreak > activeTrainerStats.bestStreak) {
            activeTrainerStats.bestStreak = activeTrainerStats.currentStreak;
          }
        }
        activeTrainerStats.correctPokemonCounts[pokemonId] = (activeTrainerStats.correctPokemonCounts[pokemonId] || 0) + 1;
      } else {
        activeTrainerStats.currentStreak = 0;
        activeTrainerStats.wrongPokemonCounts[pokemonId] = (activeTrainerStats.wrongPokemonCounts[pokemonId] || 0) + 1;
        const p = POKEMON_BY_ID.get(pokemonId);
        if (p) {
          for (const ch of new Set(Array.from(p.name))) {
            activeTrainerStats.wrongCharCounts[ch] = (activeTrainerStats.wrongCharCounts[ch] || 0) + 1;
          }
        }
      }
      saveActiveTrainerStats();
    }

    function recordTrainerChallengeFinish({ rankId, rankName, score, label, region, isRetry, rewardCount, rewardBreakdown, rewardSummary, rewardTotal }) {
      if (IS_DEV_FLAVOR || !activeTrainerId) return;
      const today = getTodayDateStr();
      if (!activeTrainerStats.studyDays.includes(today)) {
        activeTrainerStats.studyDays.push(today);
      }
      if (!activeTrainerStats.balls) {
        activeTrainerStats.balls = { pokeball: 0, greatball: 0, ultraball: 0, masterball: 0, premierball: 0 };
      }
      const awardCnt = isRetry ? 1 : Math.max(1, Math.min(4, Number(rewardCount) || 1));
      const breakdown = Array.isArray(rewardBreakdown) && rewardBreakdown.length > 0
        ? rewardBreakdown
        : [{ id: isRetry ? PREMIER_BALL_META.id : rankId, name: isRetry ? PREMIER_BALL_META.name : rankName, count: awardCnt }];
      if (isRetry) {
        // 答錯重來全部做完：不評分，送 1 顆紀念球作為鼓勵
        activeTrainerStats.balls.premierball = (activeTrainerStats.balls.premierball || 0) + 1;
      } else {
        // 每次闖關完成（以首次分數為主）：分數等級與其以下所有球種皆贈送 awardCnt 顆（1～4 顆）
        activeTrainerStats.completedChallenges += 1;
        breakdown.forEach(item => {
          if (activeTrainerStats.balls[item.id] !== undefined) {
            activeTrainerStats.balls[item.id] += item.count;
          }
        });
      }
      const regMeta = REGIONS.find(r => r.id === region);
      activeTrainerStats.recentHistory.unshift({
        date: today,
        regionName: regMeta ? regMeta.shortName : '關都',
        label,
        score,
        rankId,
        rankName,
        isRetry,
        rewardCount: awardCnt,
        rewardSummary: rewardSummary || breakdown.map(item => `${item.name}×${item.count}`).join('、'),
        rewardTotal: rewardTotal || breakdown.reduce((s, i) => s + i.count, 0)
      });
      activeTrainerStats.recentHistory = activeTrainerStats.recentHistory.slice(0, 8);
      state.stars = getTrainerTotalBalls(activeTrainerStats.balls);
      saveActiveTrainerStats();
      updateStatusUI();
    }

    function renderAvatarPickerGrid() {
      const isPoke = creatorAvatarTab === 'pokemon';
      els.btnAvatarTabPokemon.className = `min-h-[48px] px-4 py-2 rounded-xl border-2 text-sm sm:text-base font-black cursor-pointer transition ${isPoke ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--secondary)]'}`;
      els.btnAvatarTabTrainer.className = `min-h-[48px] px-4 py-2 rounded-xl border-2 text-sm sm:text-base font-black cursor-pointer transition ${!isPoke ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--secondary)]'}`;

      if (isPoke) {
        els.trainerAvatarGrid.innerHTML = STARTER_AVATAR_IDS.map(pid => {
          const p = POKEMON_BY_ID.get(pid);
          if (!p) return '';
          const active = creatorSelectedAvatar.type === 'pokemon' && creatorSelectedAvatar.id === pid;
          return `
            <button type="button" data-pick-type="pokemon" data-pick-id="${pid}"
              class="min-h-[84px] p-2.5 rounded-2xl border-2 flex flex-col items-center justify-center gap-1 cursor-pointer transition ${active ? 'border-[var(--primary)] bg-[var(--secondary)] ring-2 ring-[var(--primary)] scale-[1.03]' : 'border-[var(--border)] bg-[var(--background)] hover:border-[var(--primary)]'}">
              <img src="${p.img}" alt="${p.name}" class="w-14 h-14 object-contain" />
              <span class="text-xs font-black truncate max-w-full">${p.name}</span>
            </button>`;
        }).join('');
      } else {
        els.trainerAvatarGrid.innerHTML = CLASSIC_TRAINER_AVATARS.map(t => {
          const active = creatorSelectedAvatar.type === 'trainer' && creatorSelectedAvatar.id === t.id;
          return `
            <button type="button" data-pick-type="trainer" data-pick-id="${t.id}"
              class="min-h-[84px] p-2.5 rounded-2xl border-2 flex flex-col items-center justify-center gap-1 cursor-pointer transition ${active ? 'border-[var(--primary)] bg-[var(--secondary)] ring-2 ring-[var(--primary)] scale-[1.03]' : 'border-[var(--border)] bg-[var(--background)] hover:border-[var(--primary)]'}">
              <div class="w-14 h-14 rounded-xl overflow-hidden">${renderClassicTrainerSvg(t)}</div>
              <span class="text-xs font-black truncate max-w-full">${t.name}</span>
            </button>`;
        }).join('');
      }

      els.trainerAvatarGrid.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          creatorSelectedAvatar = { type: btn.dataset.pickType, id: btn.dataset.pickId };
          playSelectSound();
          renderAvatarPickerGrid();
        });
      });
    }

    function openTrainerCreator(showCancel = true) {
      els.trainerListPanel.classList.add('hidden');
      els.trainerCreatePanel.classList.remove('hidden');
      els.btnCancelCreateTrainer.classList.toggle('hidden', !showCancel);
      els.trainerNameInput.value = '';
      els.trainerNameError.textContent = '';
      creatorAvatarTab = 'pokemon';
      creatorSelectedAvatar = { type: 'pokemon', id: STARTER_AVATAR_IDS[0] };
      renderAvatarPickerGrid();
    }

    function deleteTrainerById(trainerId) {
      trainerIndex = trainerIndex.filter(t => t.id !== trainerId);
      try { localStorage.removeItem(LS_STATS_PREFIX + trainerId); } catch (e) {}
      setCookie(LS_STATS_PREFIX + trainerId, '', -1);

      const deletedActive = (activeTrainerId === trainerId);
      if (deletedActive) {
        activeTrainerId = null;
        activeTrainerStats = createEmptyStats();
        state.caughtIds = new Set();
        state.seenIds = new Set();
        state.stars = 0;
        setCookie(COOKIE_ACTIVE_KEY, '', -1);
        try { localStorage.removeItem(COOKIE_ACTIVE_KEY); } catch (e) {}
      }
      saveTrainerIndex();
      if (typeof closeProfileModal === 'function') closeProfileModal(false);
      renderTrainerScreen();
      if (deletedActive || state.screen !== 'trainer') {
        showScreen('trainer', 'left');
      }
    }

    function requestDeleteTrainer(trainerId) {
      const meta = trainerIndex.find(t => t.id === trainerId);
      if (!meta) return;
      openParentalGate(
        `確定要永久刪除訓練家「${meta.name}」的精靈球與圖鑑紀錄嗎？請大人完成驗證：`,
        () => deleteTrainerById(trainerId)
      );
    }

    function renderTrainerScreen() {
      if (trainerIndex.length === 0) {
        openTrainerCreator(false);
        return;
      }
      els.trainerCreatePanel.classList.add('hidden');
      els.trainerListPanel.classList.remove('hidden');
      els.trainerCardsGrid.innerHTML = trainerIndex.map(t => {
        const totalBalls = getTrainerTotalBalls(t.balls);
        const caughtCnt = t.caughtCount || 0;
        const isLast = t.id === activeTrainerId;
        return `
          <div class="relative">
            <button type="button" data-select-trainer="${t.id}"
              class="w-full min-h-[120px] p-4 pr-12 rounded-2xl border-2 ${isLast ? 'border-[var(--primary)] bg-[var(--secondary)]/70' : 'border-[var(--border)] bg-[var(--background)]'} hover:border-[var(--primary)] hover:scale-[1.02] transition cursor-pointer flex items-center gap-4 text-left shadow-sm">
              <div class="w-18 h-18 sm:w-20 sm:h-20 rounded-2xl bg-[var(--card)] border-2 border-[var(--border)] overflow-hidden flex items-center justify-center shrink-0">
                ${renderAvatarHtml(t.avatarType, t.avatarId)}
              </div>
              <div class="min-w-0 flex-1 space-y-1">
                <div class="flex items-center gap-1.5">
                  <span class="text-lg sm:text-xl font-black truncate">${escapeHtmlSimple(t.name)}</span>
                  ${isLast ? '<span class="px-2 py-0.5 rounded-full text-[11px] font-black bg-[var(--primary)] text-[var(--primary-foreground)] shrink-0">上次</span>' : ''}
                </div>
                <div class="text-xs sm:text-sm font-bold text-[var(--foreground)]/75">🔴 精靈球：${totalBalls} 顆</div>
                <div class="text-xs sm:text-sm font-bold text-[var(--foreground)]/75">📖 圖鑑：${caughtCnt} / 506</div>
              </div>
            </button>
            <button type="button" data-delete-trainer="${t.id}" title="刪除訓練家（需家長驗證）" aria-label="刪除訓練家 ${escapeHtmlSimple(t.name)}"
              class="absolute top-2.5 right-2.5 w-9 h-9 rounded-xl border border-[var(--border)] bg-[var(--card)]/90 hover:border-[var(--error)] hover:text-[var(--error)] text-sm font-bold flex items-center justify-center cursor-pointer transition opacity-70 hover:opacity-100">
              🗑️
            </button>
          </div>`;
      }).join('');

      els.trainerCardsGrid.querySelectorAll('button[data-select-trainer]').forEach(btn => {
        btn.addEventListener('click', () => {
          playSelectSound();
          selectTrainerAndEnterHome(btn.dataset.selectTrainer);
        });
      });

      els.trainerCardsGrid.querySelectorAll('button[data-delete-trainer]').forEach(btn => {
        btn.addEventListener('click', e => {
          e.stopPropagation();
          playSelectSound();
          requestDeleteTrainer(btn.dataset.deleteTrainer);
        });
      });
    }

    function escapeHtmlSimple(str) {
      return String(str || '').replace(/[&<>"']/g, s => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[s]));
    }

    function renderProfileModalContent() {
      const meta = trainerIndex.find(t => t.id === activeTrainerId);
      if (!meta) return;
      const st = activeTrainerStats;
      const balls = st.balls || { pokeball: 0, greatball: 0, ultraball: 0, masterball: 0 };
      const totalBalls = getTrainerTotalBalls(balls);
      const accuracy = st.totalAnswered > 0 ? Math.round((st.totalFirstTryCorrect / st.totalAnswered) * 100) : 0;

      const kantoCaught = Array.from(state.caughtIds).filter(id => Number(id) <= 151).length;
      const johtoCaught = Array.from(state.caughtIds).filter(id => Number(id) > 151 && Number(id) <= 251).length;
      const hoennCaught = Array.from(state.caughtIds).filter(id => Number(id) > 251 && Number(id) <= 386).length;
      const paldeaCaught = Array.from(state.caughtIds).filter(id => Number(id) > 386).length;
      const seenOnlyCnt = Array.from(state.seenIds).filter(id => !state.caughtIds.has(id)).length;
      const unseenCnt = Math.max(0, 506 - state.caughtIds.size - seenOnlyCnt);

      els.profileAvatar.innerHTML = renderAvatarHtml(meta.avatarType, meta.avatarId);
      els.profileName.textContent = meta.name;
      els.profileSubtitle.textContent = `訓練家 ID：#${meta.id.slice(-4).toUpperCase()}・已累積學習 ${st.studyDays.length} 天`;

      // 最常搞錯的國字 Top 8
      const topWrongChars = Object.entries(st.wrongCharCounts || {})
        .sort((a, b) => b[1] - a[1])
        .slice(0, 8);

      // 最常搞錯的寶可夢 Top 6
      const topWrongPokes = Object.entries(st.wrongPokemonCounts || {})
        .sort((a, b) => b[1] - a[1])
        .slice(0, 6)
        .map(([id, cnt]) => ({ p: POKEMON_BY_ID.get(id), cnt }))
        .filter(x => x.p);

      // 最熟練的寶可夢 Top 5
      const topMasteredPokes = Object.entries(st.correctPokemonCounts || {})
        .sort((a, b) => b[1] - a[1])
        .slice(0, 5)
        .map(([id, cnt]) => ({ p: POKEMON_BY_ID.get(id), cnt }))
        .filter(x => x.p);

      const allBallsDisplay = [...BALL_RANKS, PREMIER_BALL_META];
      const ballCardsHtml = allBallsDisplay.map(r => `
        <div class="p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] flex flex-col items-center gap-1.5 text-center">
          <div class="w-10 h-10">${r.svg}</div>
          <div class="text-xs font-extrabold text-[var(--foreground)]/75">${r.name}</div>
          <div class="text-xl font-black tabular-nums">${balls[r.id] || 0}</div>
        </div>
      `).join('');

      els.profileBody.innerHTML = `
        <!-- 1. 收集精靈球（每次闖關＋10顆、全部答錯重來完成＋1顆紀念球） -->
        <div class="space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-1">
            <h3 class="text-base sm:text-lg font-black">🔴 收集到的精靈球（共 ${totalBalls} 顆）</h3>
            <span class="text-xs font-bold text-[var(--foreground)]/65">闖關＋10顆・錯題重來＋1顆紀念球</span>
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-5 gap-2.5">${ballCardsHtml}</div>
        </div>

        <!-- 2. 答題表現與學習紀錄 -->
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-3">
          <div class="p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] text-center">
            <div class="text-xs font-bold text-[var(--foreground)]/70">首次答對率</div>
            <div class="text-2xl font-black text-[var(--primary)] tabular-nums mt-1">${accuracy}%</div>
          </div>
          <div class="p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] text-center">
            <div class="text-xs font-bold text-[var(--foreground)]/70">總答對題數</div>
            <div class="text-2xl font-black tabular-nums mt-1">${st.totalCorrect}</div>
          </div>
          <div class="p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] text-center">
            <div class="text-xs font-bold text-[var(--foreground)]/70">最高連勝 Combo</div>
            <div class="text-2xl font-black text-[var(--success)] tabular-nums mt-1">🔥 ${st.bestStreak}</div>
          </div>
          <div class="p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] text-center">
            <div class="text-xs font-bold text-[var(--foreground)]/70">學習打卡天數</div>
            <div class="text-2xl font-black tabular-nums mt-1">📅 ${st.studyDays.length} 天</div>
          </div>
        </div>

        <!-- 3. 各地區圖鑑收服進度 -->
        <div class="p-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] space-y-2.5">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h3 class="text-base font-black">📖 圖鑑進度</h3>
            <span class="text-xs sm:text-sm font-black text-[var(--primary)] tabular-nums">${POKEBALL_BADGE_SVG} 已捕獲 ${state.caughtIds.size}・👀 看過 ${seenOnlyCnt}・🔒 沒看過 ${unseenCnt}</span>
          </div>
          <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs sm:text-sm font-bold">
            <div class="px-3 py-2 rounded-xl bg-[var(--secondary)] text-center">關都 ${kantoCaught}/151</div>
            <div class="px-3 py-2 rounded-xl bg-[var(--secondary)] text-center">城都 ${johtoCaught}/100</div>
            <div class="px-3 py-2 rounded-xl bg-[var(--secondary)] text-center">豐緣 ${hoennCaught}/135</div>
            <div class="px-3 py-2 rounded-xl bg-[var(--secondary)] text-center">帕底亞 ${paldeaCaught}/120</div>
          </div>
        </div>

        <!-- 4. 最常搞錯的國字與寶可夢 -->
        <div class="p-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] space-y-3">
          <h3 class="text-base font-black">✏️ 最常搞錯的國字</h3>
          ${topWrongChars.length > 0 ? `
            <div class="flex flex-wrap gap-2">
              ${topWrongChars.map(([ch, cnt]) => `
                <div class="px-3.5 py-2 rounded-2xl border-2 border-[var(--error)]/40 bg-[var(--secondary)] flex items-center gap-2">
                  <span class="text-2xl font-black">${escapeHtmlSimple(ch)}</span>
                  <span class="text-xs font-extrabold text-[var(--error)]">錯 ${cnt} 次</span>
                </div>
              `).join('')}
            </div>
          ` : `<p class="text-sm font-bold text-[var(--foreground)]/65">目前還沒有答錯的國字，表現超棒！</p>`}

          ${topWrongPokes.length > 0 ? `
            <div class="pt-2 border-t border-[var(--border)]/40 space-y-2">
              <div class="text-xs font-extrabold text-[var(--foreground)]/70">常搞混的寶可夢（點擊聽發音複習）</div>
              <div class="flex flex-wrap gap-2">
                ${topWrongPokes.map(({ p, cnt }) => `
                  <button type="button" data-profile-speak="${p.name}"
                    class="min-h-[48px] px-3 py-1.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] hover:border-[var(--primary)] cursor-pointer flex items-center gap-2">
                    <img src="${p.img}" alt="${p.name}" class="w-9 h-9 object-contain" />
                    <span class="text-sm font-black">${p.name}</span>
                    <span class="text-xs font-bold text-[var(--error)]">×${cnt}</span>
                  </button>
                `).join('')}
              </div>
            </div>
          ` : ''}
        </div>

        <!-- 5. 最熟練寶可夢 -->
        ${topMasteredPokes.length > 0 ? `
          <div class="p-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] space-y-2">
            <h3 class="text-base font-black">🌟 最熟練的認字明星</h3>
            <div class="flex flex-wrap gap-2">
              ${topMasteredPokes.map(({ p, cnt }) => `
                <button type="button" data-profile-speak="${p.name}"
                  class="min-h-[48px] px-3 py-1.5 rounded-2xl border-2 border-[var(--success)]/50 bg-[var(--background)] hover:border-[var(--primary)] cursor-pointer flex items-center gap-2">
                  <img src="${p.img}" alt="${p.name}" class="w-9 h-9 object-contain" />
                  <span class="text-sm font-black">${p.name}</span>
                  <span class="text-xs font-bold text-[var(--success)]">對 ${cnt} 次</span>
                </button>
              `).join('')}
            </div>
          </div>
        ` : ''}

        <!-- 6. 最近挑戰紀錄 -->
        ${st.recentHistory.length > 0 ? `
          <div class="p-4 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] space-y-2">
            <h3 class="text-base font-black">📜 最近挑戰紀錄</h3>
            <div class="space-y-1.5">
              ${st.recentHistory.slice(0, 5).map(h => `
                <div class="px-3 py-2 rounded-xl bg-[var(--secondary)] flex flex-wrap items-center justify-between gap-2 text-xs sm:text-sm font-bold">
                  <span>${escapeHtmlSimple(h.date)}・${escapeHtmlSimple(h.regionName)}・${escapeHtmlSimple(h.label)}${h.isRetry ? '（錯題複習）' : ''}</span>
                  <span class="font-black text-[var(--primary)]">${h.isRetry ? `✨ ${escapeHtmlSimple(h.rankName)} ×1` : `${h.score} 分・${escapeHtmlSimple(h.rewardSummary || `${h.rankName}×${h.rewardCount || 1}`)}`}</span>
                </div>
              `).join('')}
            </div>
          </div>
        ` : ''}

        <!-- 7. 家長管理區：刪除訓練家（低顯眼度＋家長鎖保護） -->
        <div class="pt-2 border-t border-[var(--border)]/50 flex justify-end">
          <button id="btn-delete-trainer" type="button"
            class="min-h-[48px] px-4 py-2 rounded-xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--error)] hover:text-[var(--error)] text-xs sm:text-sm font-extrabold text-[var(--foreground)]/70 cursor-pointer transition flex items-center gap-1.5">
            <span>🗑️</span>
            <span>刪除這位訓練家（需家長驗證）</span>
          </button>
        </div>
      `;

      els.profileBody.querySelectorAll('button[data-profile-speak]').forEach(btn => {
        btn.addEventListener('click', () => {
          playSelectSound();
          speakText(btn.dataset.profileSpeak);
        });
      });

      const delBtn = document.getElementById('btn-delete-trainer');
      if (delBtn) {
        delBtn.addEventListener('click', () => {
          playSelectSound();
          requestDeleteTrainer(activeTrainerId);
        });
      }
    }

    function openProfileModal() {
      if (!activeTrainerId) return;
      cancelAutoAdvance();
      if (typeof closeDexModal === 'function') closeDexModal(false);
      if (typeof closeParentalGate === 'function') closeParentalGate();
      if (typeof closeWrongIntroModal === 'function') closeWrongIntroModal(false);
      playSelectSound();
      renderProfileModalContent();
      els.trainerProfileModal.classList.remove('hidden');
      els.trainerProfileModal.classList.add('flex');
      document.body.style.overflow = 'hidden';
    }

    function closeProfileModal(playSound = false) {
      if (!els.trainerProfileModal) return;
      const wasOpen = !els.trainerProfileModal.classList.contains('hidden');
      els.trainerProfileModal.classList.add('hidden');
      els.trainerProfileModal.classList.remove('flex');
      const isFullscreenOverlay = (state.screen === 'game' || state.screen === 'preview' || state.screen === 'lab');
      document.body.style.overflow = isFullscreenOverlay ? 'hidden' : '';
      if (wasOpen && playSound) playSelectSound();
    }

    // 訓練家事件綁定
    els.btnShowCreateTrainer.addEventListener('click', () => {
      playSelectSound();
      openTrainerCreator(trainerIndex.length > 0);
    });
    els.btnCancelCreateTrainer.addEventListener('click', () => {
      playSelectSound();
      renderTrainerScreen();
    });
    els.btnAvatarTabPokemon.addEventListener('click', () => {
      creatorAvatarTab = 'pokemon';
      if (creatorSelectedAvatar.type !== 'pokemon') {
        creatorSelectedAvatar = { type: 'pokemon', id: STARTER_AVATAR_IDS[0] };
      }
      playSelectSound();
      renderAvatarPickerGrid();
    });
    els.btnAvatarTabTrainer.addEventListener('click', () => {
      creatorAvatarTab = 'trainer';
      if (creatorSelectedAvatar.type !== 'trainer') {
        creatorSelectedAvatar = { type: 'trainer', id: CLASSIC_TRAINER_AVATARS[0].id };
      }
      playSelectSound();
      renderAvatarPickerGrid();
    });
    els.btnConfirmCreateTrainer.addEventListener('click', () => {
      const name = els.trainerNameInput.value.trim();
      if (!name) {
        playWrongSound();
        els.trainerNameError.textContent = '請先輸入訓練家名字喔！';
        els.trainerNameInput.focus();
        return;
      }
      const newId = 'tr_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
      const newTrainer = {
        id: newId,
        name,
        avatarType: creatorSelectedAvatar.type,
        avatarId: creatorSelectedAvatar.id,
        balls: { pokeball: 0, greatball: 0, ultraball: 0, masterball: 0, premierball: 0 },
        caughtCount: 0,
        createdAt: getTodayDateStr()
      };
      trainerIndex.push(newTrainer);
      saveTrainerIndex();
      playCorrectSound();
      selectTrainerAndEnterHome(newId);
    });

    els.btnOpenProfile.addEventListener('click', openProfileModal);
    els.btnBallCounter.addEventListener('click', openProfileModal);
    els.btnCloseProfile.addEventListener('click', () => closeProfileModal(true));
    els.trainerProfileModal.addEventListener('click', e => {
      if (e.target === els.trainerProfileModal) closeProfileModal(true);
    });
    els.btnSwitchTrainer.addEventListener('click', () => {
      playSelectSound();
      closeProfileModal(false);
      renderTrainerScreen();
      showScreen('trainer', 'left');
    });

    // 啟動：依 flavor 切換正式版（prod）與實驗版（dev）行為
    renderRegionTabs();
    renderStep1UI();
    renderDifficultyCards();
    renderLengthCards();
    renderAutoDelayBtns();

    if (IS_DEV_FLAVOR) {
      // 🧪 DEV 實驗版：無訓練家 ID、無紀錄、不鎖難度、全圖鑑解鎖、開放實驗功能區
      els.btnOpenProfile?.classList.add('hidden');
      els.btnBallCounter?.classList.add('hidden');
      const devBadge = document.getElementById('dev-flavor-badge');
      if (devBadge) {
        devBadge.classList.remove('hidden');
        devBadge.classList.add('inline-flex');
      }
      renderQuickTiers();
      renderLabModesGrid();
      updateStatusUI();
      showScreen('home', 'right');
    } else {
      // 正式版（prod）：移除實驗功能區，啟動優先進入訓練家選擇頁
      document.getElementById('experimental-lab-section')?.remove();
      renderQuickTiers();
      loadTrainerIndex();
      renderTrainerScreen();
      showScreen('trainer', 'right');
    }
  </script>
</body>
</html>
"""

def build_flavor(raw_json: str, trainers_json: str, flavor: str, title: str, out_path: Path):
    html = (
        HTML_TEMPLATE
        .replace("__APP_FLAVOR__", flavor)
        .replace("__APP_TITLE__", title)
        .replace("__POKEMON_JSON__", raw_json)
        .replace("__TRAINER_AVATARS_JSON__", trainers_json)
    )
    out_path.write_text(html, encoding="utf-8")
    print(f"Wrote {out_path} [{flavor}] ({len(html)/1024:.1f} KB)")

def main():
    raw_json = DATA_PATH.read_text(encoding="utf-8")
    trainers_json = TRAINER_AVATARS_PATH.read_text(encoding="utf-8")
    build_flavor(
        raw_json, trainers_json,
        flavor="prod",
        title="寶可夢國字連連看（關都＋城都＋豐緣＋帕底亞 506 全收錄）",
        out_path=HTML_PATH,
    )
    build_flavor(
        raw_json, trainers_json,
        flavor="dev",
        title="🧪 [DEV] 寶可夢國字連連看（全解鎖實驗開發版）",
        out_path=DEV_HTML_PATH,
    )

if __name__ == "__main__":
    main()
