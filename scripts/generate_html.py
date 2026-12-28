import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "pokemon_251_full.json"
HTML_PATH = ROOT / "index.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>寶可夢國字連連看（關都＋城都 251 全收錄）</title>
  <meta name="description" content="專為小朋友設計的寶可夢國字連連看互動學習遊戲，完整收錄關都地區 #001–#151 與城都地區（金銀版）#152–#251 共 251 隻，支援分區快速挑戰、考前閃卡預習與四級精靈球計分。" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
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

    /* 全螢幕沈浸式預習層與答題層 */
    #view-game, #view-preview {
      position: fixed;
      inset: 0;
      z-index: 40;
      width: 100vw;
      height: 100dvh;
      overflow-y: auto;
      background-color: var(--background);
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
          <h1 class="text-xl sm:text-2xl font-black tracking-tight truncate">寶可夢國字連連看 <span class="text-xs sm:text-sm font-extrabold px-2.5 py-0.5 rounded-full bg-[var(--secondary)] border-2 border-[var(--border)] align-middle ml-1">關都・城都 251</span></h1>
          <p class="text-sm text-[var(--foreground)]/80 font-semibold truncate">選好地區與難度，立刻全螢幕開玩！</p>
        </div>
      </div>

      <!-- 大圖示高對比工具按鈕群 -->
      <div class="flex flex-wrap items-center gap-2">
        <div class="min-h-[48px] flex items-center gap-1.5 px-3.5 py-2 rounded-2xl bg-[var(--secondary)] border-2 border-[var(--border)] text-base font-black" title="累積星星數">
          <span class="text-xl leading-none" aria-hidden="true">⭐</span>
          <span id="star-count" class="tabular-nums">0</span>
        </div>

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
          <span id="caught-badge" class="px-2 py-0.5 rounded-lg bg-black/25 text-xs sm:text-sm font-black tabular-nums">0/251</span>
        </button>
      </div>
    </header>

    <!-- =================================================================== -->
    <!-- 畫面零（預設首頁）：選擇地區 ＋ 直接開始遊玩（四大寶可夢難度）＋ 自訂入口     -->
    <!-- =================================================================== -->
    <section id="view-home" aria-label="直接開始遊玩" class="hc-surface bg-[var(--card)] border-2 border-[var(--border)] rounded-2xl p-4 sm:p-6 space-y-5">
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
          <div class="flex items-baseline justify-center sm:justify-start gap-2">
            <span id="result-score" class="text-4xl sm:text-5xl font-black tabular-nums">100</span>
            <span class="text-lg font-bold text-[var(--muted-foreground)]">分</span>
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
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs">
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
        <div class="hidden md:flex items-center gap-1.5 px-3.5 h-12 rounded-2xl bg-[var(--card)] border-2 border-[var(--border)] text-sm font-black tabular-nums shadow-sm" title="累積星星">
          <span class="text-lg leading-none">⭐</span>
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

  <!-- 寶可夢國字圖鑑複習彈窗（關都＋城都 251） -->
  <div id="dex-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-2 sm:p-5 bg-black/60">
    <div class="bg-[var(--card)] border-2 border-[var(--border)] rounded-2xl w-full max-w-5xl h-[92dvh] max-h-[92dvh] flex flex-col shadow-xl overflow-hidden animate-pop">
      <!-- 單行精簡頂部標題列（不佔版面、不遮擋寶可夢） -->
      <div class="shrink-0 px-4 py-3 border-b-2 border-[var(--border)] flex items-center justify-between gap-2 bg-[var(--card)]">
        <div class="min-w-0">
          <h2 class="text-base sm:text-lg font-black truncate">📖 寶可夢國字圖鑑</h2>
          <p id="dex-summary" class="text-xs sm:text-sm font-semibold text-[var(--foreground)]/75 truncate">已收服 0 / 251 隻</p>
        </div>
        <button id="btn-close-dex" type="button"
          class="shrink-0 min-h-[42px] px-3.5 py-1.5 rounded-xl border-2 border-[var(--border)] bg-[var(--secondary)] hover:border-[var(--primary)] text-sm font-black cursor-pointer">
          ✕ 關閉
        </button>
      </div>

      <!-- 單一可捲動主區域：篩選列隨捲動收起，最大化寶可夢瀏覽空間 -->
      <div class="flex-1 min-h-0 overflow-y-auto p-3 sm:p-4 space-y-3 bg-[var(--background)]">
        <!-- 地區切換（單行橫向滑動，不折行佔高） -->
        <div id="dex-region-tabs" class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-0.5">
          <button type="button" data-dex-region="all" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] cursor-pointer">🌏 全部 (251)</button>
          <button type="button" data-dex-region="kanto" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🌿 關都 (151)</button>
          <button type="button" data-dex-region="johto" class="dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 border-[var(--border)] bg-[var(--secondary)] cursor-pointer">🌙 城都 (100)</button>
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

        <!-- 寶可夢卡片網格 -->
        <div id="dex-grid" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3 pt-1"></div>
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

  <script>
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
        region: num <= 151 ? 'kanto' : 'johto',
        code: '#' + String(num).padStart(3, '0'),
        name,
        len: name.length,
        chars,
        bgTint: COLOR_TINTS[color] || COLOR_TINTS.gray,
        img
      };
    });

    const POKEMON_BY_ID = new Map(POKEMON_LIST.map(p => [p.id, p]));

    const REGIONS = [
      { id: 'kanto', icon: '🌿', name: '關都地區', shortName: '關都', count: 151, range: '#001–#151' },
      { id: 'johto', icon: '🌙', name: '城都地區', shortName: '城都', count: 100, range: '#152–#251' },
      { id: 'all', icon: '🌏', name: '全部地區', shortName: '全地區', count: 251, range: '#001–#251' }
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
        questionCount: 12,
        autoAdvanceMs: 2000,
        stars: '★★★☆',
        badgeStyle: 'background:#ea580c;color:#ffffff;',
        cardBg: 'radial-gradient(circle at 85% 25%, rgba(249, 115, 22, 0.24), transparent 65%)',
        arenaBg: 'radial-gradient(ellipse at 50% 0%, rgba(249, 115, 22, 0.15), transparent 62%)',
        spec: '2對3 ・ 12 題 ・ 同字數含干擾',
        desc: '一次連 2 隻寶可夢，再加 1 個同字數干擾項，熱血升級！'
      },
      {
        difficultyIndex: 5, // 3對3
        lengthModeId: 'similar',
        questionCount: 12,
        autoAdvanceMs: 2000,
        stars: '★★★★',
        badgeStyle: 'background:#7c3aed;color:#ffffff;',
        cardBg: 'radial-gradient(circle at 85% 25%, rgba(168, 85, 247, 0.25), transparent 65%)',
        arenaBg: 'radial-gradient(ellipse at 50% 0%, rgba(168, 85, 247, 0.16), transparent 62%)',
        spec: '3對3 ・ 12 題 ・ 同字又撞字',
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
      all: [
        { id: 'all-1', name: '綠毛蟲／波克比級', subtitle: '全地區・新手冒險', pokemonIds: ['10', '175'] },
        { id: 'all-2', name: '大比鳥／叉字蝠級', subtitle: '全地區・進階飛行', pokemonIds: ['18', '169'] },
        { id: 'all-3', name: '噴火龍／火爆獸級', subtitle: '全地區・烈焰雙配對', pokemonIds: ['6', '157'] },
        { id: 'all-4', name: '超夢／洛奇亞級', subtitle: '全地區・雙傳說魔王', pokemonIds: ['150', '249'] }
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
      dexRegion: 'all',
      dexFilterLen: 'all',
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
    let audioCtx = null;

    function getAudioCtx() {
      if (!audioCtx) {
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (AudioContextClass) audioCtx = new AudioContextClass();
      }
      if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume();
      return audioCtx;
    }

    function playTone(freq, duration = 0.12, type = 'sine', offset = 0, vol = 0.14) {
      if (!state.soundEnabled) return;
      const ctx = getAudioCtx();
      if (!ctx) return;
      const now = ctx.currentTime + offset;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, now);
      gain.gain.setValueAtTime(vol, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + duration);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + duration);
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

    const playSelectSound = () => playTone(520, 0.08, 'sine', 0, 0.1);
    const playStartSound = () => {
      playTone(440, 0.1, 'triangle', 0, 0.14);
      playTone(554.37, 0.1, 'triangle', 0.08, 0.14);
      playTone(659.25, 0.22, 'triangle', 0.16, 0.16);
    };
    const playCorrectSound = () => {
      playTone(523.25, 0.14, 'triangle', 0, 0.16);
      playTone(659.25, 0.16, 'triangle', 0.09, 0.16);
      playTone(783.99, 0.22, 'triangle', 0.18, 0.16);
    };
    // 溫和鼓勵式錯誤提示音（圓潤正弦波，不使用刺耳蜂鳴）
    const playWrongSound = () => {
      playTone(320, 0.14, 'sine', 0, 0.11);
      playTone(250, 0.18, 'sine', 0.11, 0.11);
    };
    const playFanfareSound = () => {
      [523.25, 659.25, 783.99, 1046.5].forEach((n, i) => playTone(n, 0.24, 'triangle', i * 0.1, 0.16));
    };

    // 確保瀏覽器中文語音與台灣標準注音完全一致（修正破音字，如「彈」讀 ㄉㄢˋ 飛彈的彈）
    const SPEECH_OVERRIDE = {
      '瓦斯彈': '瓦斯蛋',
      '雙彈瓦斯': '雙蛋瓦斯',
      '頑皮雷彈': '頑皮雷蛋',
      '阿柏蛇': '阿伯蛇',
      '阿柏怪': '阿伯怪',
      '狃拉': '扭拉',
      '多邊獸Ⅱ': '多邊獸二'
    };

    function speakText(text) {
      if (!state.soundEnabled || !('speechSynthesis' in window)) return;
      try {
        window.speechSynthesis.cancel();
        const spoken = SPEECH_OVERRIDE[text] || text;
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

    function generateRoundItems(leftCount, rightCount, modeId) {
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

      if (modeId === 'mix') {
        const picked = pickFromPool(regIdx.pool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・混合字數` };
      }

      if (modeId === 'len2' || modeId === 'len3' || modeId === 'len4') {
        const targetLen = Number(modeId.slice(3));
        const picked = pickFromPool(regIdx.byLen.get(targetLen) || regIdx.pool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・同為 ${targetLen} 個字` };
      }

      if (modeId === 'similar') {
        const eligible = regIdx.similar.filter(g => g.members.length >= needed);
        if (eligible.length > 0) {
          const grp = eligible[Math.floor(Math.random() * eligible.length)];
          const picked = pickFromPool(grp.members, needed);
          return {
            leftPicked: picked.slice(0, leftCount),
            rightPicked: shuffle(picked),
            label: `撞字挑戰：${grp.len} 個字・都有「${grp.sharedChar}」`
          };
        }
        const fallback = regIdx.similar[Math.floor(Math.random() * regIdx.similar.length)];
        const picked = pickFromPool(fallback ? fallback.members : regIdx.pool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・同為 ${fallback ? fallback.len : 3} 個字` };
      }

      const candidates = [2, 3, 4].filter(l => (regIdx.byLen.get(l) || []).length >= needed);
      const weighted = [];
      for (const l of candidates) {
        const cnt = regIdx.byLen.get(l).length;
        for (let i = 0; i < cnt; i++) weighted.push(l);
      }
      const chosenLen = weighted[Math.floor(Math.random() * weighted.length)] || 3;
      const picked = pickFromPool(regIdx.byLen.get(chosenLen) || regIdx.pool, needed);
      return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `${regMeta.shortName}・皆為 ${chosenLen} 個字` };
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
      resultScore: document.getElementById('result-score'),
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
      dexGrid: document.getElementById('dex-grid'),
      dexSummary: document.getElementById('dex-summary'),
      dexSearch: document.getElementById('dex-search'),
      dexFilters: document.getElementById('dex-filters'),
      parentalGateModal: document.getElementById('parental-gate-modal'),
      parentalGateReason: document.getElementById('parental-gate-reason'),
      parentalGateQuestion: document.getElementById('parental-gate-question'),
      parentalGateChoices: document.getElementById('parental-gate-choices'),
      parentalGateFeedback: document.getElementById('parental-gate-feedback'),
      btnParentalCancel: document.getElementById('btn-parental-cancel')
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
      els.btnGameZhuyin.className = `w-12 h-12 rounded-2xl border-2 hover:opacity-90 flex items-center justify-center text-base font-black transition cursor-pointer shadow-sm ${state.showZhuyin ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--card)] text-[var(--foreground)]/65'}`;
      if (state.screen === 'game') {
        renderBoard();
        requestAnimationFrame(drawAllLines);
      }
      els.wrongReviewGrid.querySelectorAll('button').forEach(b => {
        b.classList.toggle('hide-zhuyin', !state.showZhuyin);
      });
    }

    function showScreen(screenName, direction = 'right') {
      cancelAutoAdvance();
      state.screen = screenName;
      const isFullscreenOverlay = (screenName === 'game' || screenName === 'preview');

      // 全螢幕預習與答題時隱藏底層容器與頁面捲軸
      els.appContainer.classList.toggle('hidden', isFullscreenOverlay);
      document.body.style.overflow = isFullscreenOverlay ? 'hidden' : '';
      if (!isFullscreenOverlay) exitBrowserFullscreenIfActive();

      const map = {
        home: els.viewHome,
        setup: els.viewSetup,
        preview: els.viewPreview,
        game: els.viewGame,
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
    function renderRegionTabs() {
      els.regionTabs.innerHTML = REGIONS.map(r => {
        const active = r.id === state.activeRegion;
        const cls = active
          ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)] shadow-md'
          : 'border-[var(--border)] bg-[var(--secondary)] text-[var(--foreground)] hover:border-[var(--primary)]';
        return `
          <button type="button" role="tab" aria-selected="${active}" data-region-id="${r.id}"
            class="min-h-[50px] px-4 py-2 rounded-2xl border-2 text-sm sm:text-base font-black transition cursor-pointer flex items-center gap-2 ${cls}">
            <span class="text-xl leading-none">${r.icon}</span>
            <span>${r.name}</span>
            <span class="px-2 py-0.5 rounded-lg text-xs font-black ${active ? 'bg-black/25' : 'bg-[var(--card)] border border-[var(--border)]'}">${r.count}隻</span>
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
    }

    function renderQuickTiers() {
      const tiers = getQuickTiers(state.activeRegion);
      els.quickTierGrid.innerHTML = tiers.map(tier => {
        const imgs = tier.pokemonIds.map((pid, i) => {
          const p = POKEMON_BY_ID.get(pid);
          if (!p) return '';
          const sizeCls = tier.pokemonIds.length > 1
            ? (i === 0 ? 'w-20 h-20 sm:w-24 sm:h-24 -mr-3' : 'w-16 h-16 sm:w-20 sm:h-20 mt-4')
            : 'w-24 h-24 sm:w-28 sm:h-28';
          return `<img src="${p.img}" alt="${p.name}" class="poke-img anim-float ${sizeCls} object-contain" />`;
        }).join('');

        return `
          <button type="button" data-quick-tier="${tier.id}"
            class="tier-card group text-left p-4 sm:p-5 rounded-2xl border-2 border-[var(--border)] bg-[var(--background)] cursor-pointer flex items-center justify-between gap-3 relative overflow-hidden"
            style="background-image: ${tier.cardBg};">
            <div class="space-y-2 min-w-0 flex-1 z-10">
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2.5 py-0.5 rounded-full text-xs sm:text-sm font-black tracking-wide" style="${tier.badgeStyle}">${tier.stars}</span>
                <span class="text-sm font-extrabold text-[var(--foreground)]/80">${tier.subtitle}</span>
              </div>
              <div class="text-2xl font-black tracking-tight">${tier.name}</div>
              <div class="text-sm font-black text-[var(--primary)]">${tier.spec}</div>
              <p class="text-sm font-semibold text-[var(--foreground)]/80 leading-relaxed">${tier.desc}</p>
              <div class="pt-1.5">
                <span class="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[var(--card)] border-2 border-[var(--border)] text-sm font-black group-hover:bg-[var(--primary)] group-hover:text-[var(--primary-foreground)] group-hover:border-[var(--primary)] transition shadow-xs">
                  <span class="text-base leading-none">▶</span>
                  <span>直接開玩</span>
                </span>
              </div>
            </div>
            <div class="flex items-center justify-center shrink-0 z-10">${imgs}</div>
          </button>`;
      }).join('');

      els.quickTierGrid.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          const tier = tiers.find(t => t.id === btn.dataset.quickTier);
          if (!tier) return;
          launchQuickTier(tier);
        });
      });
    }

    function launchQuickTier(tier) {
      state.entrySource = 'home';
      state.activeTier = tier;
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
      for (let i = 0; i < totalQ; i++) {
        state.challenge.currentQuestion = i + 1;
        const round = generateRoundItems(effectiveLeft, effectiveRight, state.lengthModeId);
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

      const score = ch.totalPairs > 0 ? Math.round((ch.perfectPairs / ch.totalPairs) * 100) : 0;
      const rank = getRankForScore(score);
      const elapsed = Date.now() - ch.startTime;

      showScreen('result', 'right');

      els.resultBallSvg.innerHTML = rank.svg;
      els.resultRankBadge.textContent = rank.name;
      els.resultRankBadge.setAttribute('style', rank.badgeStyle);
      const tierPrefix = state.activeTier ? `${state.activeTier.name}・` : `${DIFFICULTIES[state.difficultyIndex].label}・`;
      els.resultModeBadge.textContent = ch.isRetry
        ? `${tierPrefix}錯誤重考（${ch.totalQuestions} 題）`
        : `${tierPrefix}${ch.totalQuestions} 題挑戰`;
      els.resultScore.textContent = String(score);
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

      const wrongEntries = Array.from(ch.wrongMap.entries())
        .map(([id, count]) => ({ pokemon: POKEMON_BY_ID.get(id), count }))
        .filter(e => e.pokemon);

      if (wrongEntries.length > 0) {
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
        els.perfectBanner.classList.remove('hidden');
      }

      playFanfareSound();
      if (score >= 60) launchConfetti();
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

      els.starCount.textContent = String(state.stars);
      els.gameStarCount.textContent = String(state.stars);
      els.caughtBadge.textContent = `${state.caughtIds.size}/251`;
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
        state.caughtIds.add(leftId);

        if (state.appMode === 'challenge' && state.challenge.active) {
          state.challenge.totalPairs += 1;
          if (!state.roundErroredLeftIds.has(leftId)) {
            state.challenge.perfectPairs += 1;
          }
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
        els.clearSubtitle.textContent = `目前累積 ⭐ ${state.stars} 顆星星・圖鑑已收服 ${state.caughtIds.size} / 251 隻`;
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
    // 16. 關都＋城都 251 寶可夢圖鑑彈窗
    // =========================================================================
    function renderDexGrid() {
      const kantoCaught = Array.from(state.caughtIds).filter(id => Number(id) <= 151).length;
      const johtoCaught = Array.from(state.caughtIds).filter(id => Number(id) > 151).length;
      els.dexSummary.textContent = `點擊卡片可聽發音練習認字！已收服 ${state.caughtIds.size} / 251 隻（關都 ${kantoCaught}/151・城都 ${johtoCaught}/100）`;
      const q = state.dexQuery.trim();
      const filtered = POKEMON_LIST.filter(p => {
        if (state.dexRegion !== 'all' && p.region !== state.dexRegion) return false;
        if (state.dexFilterLen !== 'all' && p.len !== Number(state.dexFilterLen)) return false;
        if (q && !p.name.includes(q) && !p.code.includes(q) && !String(p.num).includes(q)) return false;
        return true;
      });

      if (filtered.length === 0) {
        els.dexGrid.innerHTML = `<div class="col-span-full py-10 text-center text-sm font-bold text-[var(--foreground)]/70">找不到符合「${q}」的寶可夢</div>`;
        return;
      }

      els.dexGrid.innerHTML = filtered.map(p => {
        const caught = state.caughtIds.has(p.id);
        const regTag = p.region === 'kanto' ? '關都' : '城都';
        return `
          <button type="button" data-dex-speak="${p.name}"
            class="relative flex flex-col items-center gap-1.5 p-2.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] hover:border-[var(--primary)] hover:scale-[1.02] transition cursor-pointer ${state.showZhuyin ? '' : 'hide-zhuyin'}"
            style="background-image: linear-gradient(180deg, ${p.bgTint}, transparent 65%);">
            <div class="w-full flex items-center justify-between text-xs font-mono font-bold text-[var(--foreground)]/70">
              <span>${p.code}</span>
              <span class="font-sans text-[11px] px-1.5 py-0.5 rounded-md bg-[var(--secondary)]">${caught ? '🔴 ' : ''}${regTag}</span>
            </div>
            <img src="${p.img}" alt="${p.name}" loading="lazy" class="poke-img w-20 h-20 object-contain" />
            <div class="flex items-center justify-center flex-wrap">${renderWordWithZhuyin(p, true)}</div>
          </button>`;
      }).join('');

      els.dexGrid.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          playSelectSound();
          speakText(btn.dataset.dexSpeak);
        });
      });
    }

    // =========================================================================
    // 16.5 家長鎖（Parental Gate：保護進階設定與靜音操作）
    // =========================================================================
    function closeParentalGate() {
      els.parentalGateModal.classList.add('hidden');
      els.parentalGateModal.classList.remove('flex');
    }

    function openParentalGate(reasonText, onUnlock) {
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

    els.btnOpenDex.addEventListener('click', () => {
      cancelAutoAdvance();
      playSelectSound();
      renderDexGrid();
      els.dexModal.classList.remove('hidden');
      els.dexModal.classList.add('flex');
    });

    els.btnCloseDex.addEventListener('click', () => {
      els.dexModal.classList.add('hidden');
      els.dexModal.classList.remove('flex');
    });

    els.dexModal.addEventListener('click', e => {
      if (e.target === els.dexModal) {
        els.dexModal.classList.add('hidden');
        els.dexModal.classList.remove('flex');
      }
    });

    els.dexSearch.addEventListener('input', e => { state.dexQuery = e.target.value; renderDexGrid(); });

    els.dexRegionTabs.querySelectorAll('.dex-region-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        state.dexRegion = btn.dataset.dexRegion;
        playSelectSound();
        els.dexRegionTabs.querySelectorAll('.dex-region-btn').forEach(b => {
          const active = b.dataset.dexRegion === state.dexRegion;
          b.className = `dex-region-btn shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-sm font-black border-2 cursor-pointer ${active ? 'border-[var(--primary)] bg-[var(--primary)] text-[var(--primary-foreground)]' : 'border-[var(--border)] bg-[var(--secondary)]'}`;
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

    // 啟動：預設顯示地區選擇＋四大寶可夢快速開玩首頁
    renderRegionTabs();
    renderQuickTiers();
    renderStep1UI();
    renderDifficultyCards();
    renderLengthCards();
    renderAutoDelayBtns();
    showScreen('home', 'right');
  </script>
</body>
</html>
"""

def main():
    raw_json = DATA_PATH.read_text(encoding="utf-8")
    html = HTML_TEMPLATE.replace("__POKEMON_JSON__", raw_json)
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Wrote {HTML_PATH} ({len(html)/1024:.1f} KB)")

if __name__ == "__main__":
    main()
