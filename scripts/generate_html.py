import json

from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "pokemon_151_full.json"
HTML_PATH = ROOT / "index.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>寶可夢國字連連看（初代 001–151 全收錄）</title>
  <meta name="description" content="專為小朋友設計的初代 151 隻寶可夢國字連連看互動學習遊戲，支援自由練習與題數挑戰計分（精靈球到大師球分級）、錯題複習與錯誤重考、同字數選項分級與直式注音。" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    * {
      box-sizing: border-box;
      -webkit-tap-highlight-color: transparent;
    }

    body {
      margin: 0;
      padding: 0;
      user-select: none;
      -webkit-user-select: none;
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
      font-size: clamp(1.5rem, 4vw, 2.3rem);
      font-weight: 800;
      line-height: 1.1;
      letter-spacing: 0.02em;
    }

    .char-glyph-sm {
      font-size: clamp(1.2rem, 3.2vw, 1.85rem);
      font-weight: 800;
      line-height: 1.1;
    }

    .zhuyin-col {
      display: inline-flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      font-size: 12px;
      line-height: 1.02;
      font-weight: 700;
      color: var(--muted-foreground);
      position: relative;
      min-width: 13px;
      padding-right: 6px;
    }

    .zhuyin-neutral {
      font-size: 12px;
      line-height: 0.7;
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
      right: -7px;
      bottom: 1px;
      font-size: 12px;
      line-height: 1;
    }

    .hide-zhuyin .zhuyin-col {
      display: none;
    }

    /* 卡片互動與動畫 */
    .match-card {
      transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1),
                  box-shadow 0.18s ease,
                  border-color 0.18s ease,
                  background-color 0.18s ease;
      touch-action: none;
    }

    .match-card:hover:not(.is-matched) {
      transform: translateY(-2px);
    }

    .match-card.is-selected {
      transform: scale(1.03);
      box-shadow: 0 0 0 3px var(--primary);
      border-color: var(--primary);
    }

    .match-card.is-hover-target {
      transform: scale(1.04);
      box-shadow: 0 0 0 3px var(--accent);
      border-color: var(--accent);
    }

    .match-card.is-matched {
      opacity: 0.92;
      border-color: var(--success);
    }

    .match-card.is-wrong {
      animation: shake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97) both;
      border-color: var(--error);
      box-shadow: 0 0 0 3px var(--error);
    }

    @keyframes shake {
      10%, 90% { transform: translateX(-3px); }
      20%, 80% { transform: translateX(5px); }
      30%, 50%, 70% { transform: translateX(-6px); }
      40%, 60% { transform: translateX(6px); }
    }

    @keyframes popIn {
      0% { transform: scale(0.92); opacity: 0; }
      70% { transform: scale(1.03); opacity: 1; }
      100% { transform: scale(1); opacity: 1; }
    }

    .animate-pop {
      animation: popIn 0.28s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    /* 連接點 */
    .anchor-dot {
      width: 18px;
      height: 18px;
      border-radius: 9999px;
      border: 3px solid var(--border);
      background: var(--card);
      transition: transform 0.15s ease, background-color 0.15s ease, border-color 0.15s ease;
      flex-shrink: 0;
    }

    .match-card.is-selected .anchor-dot,
    .match-card.is-hover-target .anchor-dot {
      transform: scale(1.25);
      border-color: var(--primary);
      background: var(--primary);
    }

    .match-card.is-matched .anchor-dot {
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
      filter: drop-shadow(0 3px 4px rgba(0, 0, 0, 0.12));
      pointer-events: none;
    }
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] antialiased min-h-screen">
  <!-- 慶祝彩帶畫布 -->
  <canvas id="confetti-canvas" class="fixed inset-0 pointer-events-none z-50"></canvas>

  <div class="max-w-5xl mx-auto px-3 sm:px-6 py-4 sm:py-6 space-y-4">
    <!-- 頂部標題與控制列 -->
    <header class="bg-[var(--card)] border border-[var(--border)] rounded-2xl p-3.5 sm:p-4 flex flex-wrap items-center justify-between gap-3 shadow-sm">
      <div class="flex items-center gap-3 min-w-0">
        <div class="w-11 h-11 rounded-xl bg-[var(--secondary)] border border-[var(--border)] flex items-center justify-center shrink-0" aria-hidden="true">
          <svg viewBox="0 0 40 40" class="w-8 h-8">
            <circle cx="20" cy="20" r="17" fill="#ef4444" stroke="#1f2937" stroke-width="2.5"/>
            <path d="M3 20 A17 17 0 0 0 37 20 Z" fill="#ffffff" stroke="#1f2937" stroke-width="2.5"/>
            <line x1="3" y1="20" x2="37" y2="20" stroke="#1f2937" stroke-width="3"/>
            <circle cx="20" cy="20" r="5.5" fill="#ffffff" stroke="#1f2937" stroke-width="2.5"/>
            <circle cx="20" cy="20" r="2.2" fill="#e5e7eb"/>
          </svg>
        </div>
        <div class="min-w-0">
          <h1 class="text-lg sm:text-xl font-extrabold tracking-tight truncate">寶可夢國字連連看 <span class="text-xs font-bold px-2 py-0.5 rounded-full bg-[var(--secondary)] border border-[var(--border)] align-middle ml-1">初代 151</span></h1>
          <p class="text-xs text-[var(--muted-foreground)] truncate">收錄 #001 妙蛙種子～#151 夢幻・支援自由練習與題數挑戰計分！</p>
        </div>
      </div>

      <!-- 工具按鈕群 -->
      <div class="flex flex-wrap items-center gap-2">
        <div class="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-[var(--secondary)] border border-[var(--border)] text-sm font-bold" title="累積星星數">
          <span aria-hidden="true">⭐</span>
          <span id="star-count" class="tabular-nums">0</span>
        </div>

        <button id="btn-toggle-zhuyin" type="button"
          class="px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs sm:text-sm font-bold transition cursor-pointer flex items-center gap-1.5">
          <span>注音</span>
          <span id="zhuyin-state" class="px-1.5 py-0.5 rounded-md bg-[var(--primary)] text-[var(--primary-foreground)] text-xs">開</span>
        </button>

        <button id="btn-toggle-sound" type="button"
          class="px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs sm:text-sm font-bold transition cursor-pointer flex items-center gap-1.5">
          <span id="sound-icon" aria-hidden="true">🔊</span>
          <span id="sound-state" class="hidden sm:inline">聲音開</span>
        </button>

        <button id="btn-open-dex" type="button"
          class="px-3 py-1.5 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-xs sm:text-sm font-bold transition cursor-pointer flex items-center gap-1.5">
          <span aria-hidden="true">📖</span>
          <span>151圖鑑</span>
          <span id="caught-badge" class="px-1.5 py-0.5 rounded-md bg-black/20 text-xs tabular-nums">0/151</span>
        </button>
      </div>
    </header>

    <!-- 互動模式切換 + 題數挑戰設定列 -->
    <section aria-label="互動模式選擇" class="bg-[var(--card)] border border-[var(--border)] rounded-2xl p-3 sm:p-3.5 shadow-sm space-y-3">
      <div class="flex flex-wrap items-center justify-between gap-2.5">
        <div class="flex items-center gap-2">
          <button id="btn-mode-free" type="button"
            class="px-3.5 py-2 rounded-xl border text-xs sm:text-sm font-extrabold transition cursor-pointer flex items-center gap-1.5 bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]">
            <span>🎮</span>
            <span>自由練習</span>
          </button>
          <button id="btn-mode-challenge" type="button"
            class="px-3.5 py-2 rounded-xl border text-xs sm:text-sm font-extrabold transition cursor-pointer flex items-center gap-1.5 bg-[var(--secondary)] text-[var(--foreground)] border-[var(--border)] hover:opacity-90">
            <span>🏆</span>
            <span>題數挑戰</span>
          </button>
        </div>

        <!-- 四級球獎盃圖例 -->
        <div class="hidden md:flex items-center gap-2 text-xs text-[var(--muted-foreground)] font-semibold">
          <span>計分等級：</span>
          <span class="px-2 py-0.5 rounded-md bg-[var(--secondary)] border border-[var(--border)]">🔴 精靈球</span>
          <span class="px-2 py-0.5 rounded-md bg-[var(--secondary)] border border-[var(--border)]">🔵 超級球</span>
          <span class="px-2 py-0.5 rounded-md bg-[var(--secondary)] border border-[var(--border)]">🟡 高級球</span>
          <span class="px-2 py-0.5 rounded-md bg-[var(--secondary)] border border-[var(--border)]">🟣 大師球</span>
        </div>
      </div>

      <!-- 題數挑戰專屬設定列（切換到題數挑戰時顯示） -->
      <div id="challenge-setup-bar" class="hidden pt-2.5 border-t border-[var(--card-border)] flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap items-center gap-2">
          <label for="challenge-count-input" class="text-xs sm:text-sm font-bold">挑戰題數：</label>
          <input id="challenge-count-input" type="number" min="1" max="50" value="10"
            class="w-20 px-2.5 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--background)] text-sm font-extrabold text-center tabular-nums focus:outline-none focus:ring-2 focus:ring-[var(--primary)]" />
          <span class="text-xs text-[var(--muted-foreground)]">題（1–50）</span>

          <div class="flex items-center gap-1.5 ml-1">
            <button type="button" data-preset-count="5" class="preset-count-btn px-2.5 py-1 rounded-lg border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs font-bold cursor-pointer">5題</button>
            <button type="button" data-preset-count="10" class="preset-count-btn px-2.5 py-1 rounded-lg border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs font-bold cursor-pointer">10題</button>
            <button type="button" data-preset-count="15" class="preset-count-btn px-2.5 py-1 rounded-lg border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs font-bold cursor-pointer">15題</button>
            <button type="button" data-preset-count="20" class="preset-count-btn px-2.5 py-1 rounded-lg border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs font-bold cursor-pointer">20題</button>
          </div>
        </div>

        <button id="btn-start-challenge" type="button"
          class="px-4 py-2 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-xs sm:text-sm font-extrabold transition cursor-pointer shadow-sm flex items-center gap-1.5">
          <span>🚀</span>
          <span id="btn-start-challenge-label">開始挑戰</span>
        </button>
      </div>
    </section>

    <!-- 雙層難度設定區 -->
    <section aria-label="難度與出題設定" class="bg-[var(--card)] border border-[var(--border)] rounded-2xl p-3 sm:p-3.5 shadow-sm space-y-3">
      <div class="space-y-1.5">
        <div class="flex items-center justify-between gap-2 px-1">
          <span class="text-xs font-bold text-[var(--muted-foreground)]">① 連線數量</span>
          <span id="mode-desc" class="text-xs font-semibold text-[var(--primary)] truncate"></span>
        </div>
        <div id="difficulty-tabs" class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-0.5" role="tablist"></div>
      </div>

      <div class="pt-2.5 border-t border-[var(--card-border)] space-y-1.5">
        <div class="flex items-center justify-between gap-2 px-1">
          <span class="text-xs font-bold text-[var(--muted-foreground)]">② 選項字數難度</span>
          <span id="length-desc" class="text-xs font-semibold text-[var(--muted-foreground)] truncate"></span>
        </div>
        <div id="length-tabs" class="flex items-center gap-2 overflow-x-auto no-scrollbar pb-0.5" role="tablist"></div>
      </div>
    </section>

    <!-- 遊戲主舞台 -->
    <main class="bg-[var(--card)] border border-[var(--border)] rounded-2xl p-3.5 sm:p-6 shadow-sm space-y-4 relative overflow-hidden">
      <!-- 題數挑戰進度條（僅在挑戰進行中顯示） -->
      <div id="challenge-progress-wrap" class="hidden space-y-1.5">
        <div class="flex flex-wrap items-center justify-between gap-2 text-xs font-bold">
          <div class="flex items-center gap-2">
            <span id="challenge-mode-tag" class="px-2 py-0.5 rounded-md bg-[var(--primary)] text-[var(--primary-foreground)]">🏆 題數挑戰中</span>
            <span id="challenge-counter" class="tabular-nums">第 1 / 10 題</span>
          </div>
          <div class="flex items-center gap-3 text-[var(--muted-foreground)] tabular-nums">
            <span id="challenge-live-accuracy">一次答對：0 / 0</span>
            <span id="challenge-live-mistakes">失誤：0</span>
          </div>
        </div>
        <div class="w-full h-2.5 rounded-full bg-[var(--secondary)] overflow-hidden border border-[var(--border)]">
          <div id="challenge-progress-bar" class="h-full bg-[var(--primary)] transition-all duration-300" style="width: 0%"></div>
        </div>
      </div>

      <!-- 狀態列 -->
      <div class="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[var(--card-border)]">
        <div class="flex flex-wrap items-center gap-2">
          <span id="round-badge" class="px-2.5 py-1 rounded-lg bg-[var(--secondary)] border border-[var(--border)] text-xs font-bold tabular-nums">第 1 題</span>
          <span id="rule-pill" class="px-2.5 py-1 rounded-lg bg-[var(--secondary)] border border-[var(--border)] text-xs font-bold text-[var(--primary)]">同為 3 個字</span>
          <span id="progress-text" class="text-xs sm:text-sm font-semibold text-[var(--muted-foreground)]">已配對 0 / 1</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="text-xs text-[var(--muted-foreground)] hidden md:inline">💡 拖曳連線或點左再點右</span>
          <button id="btn-new-round" type="button"
            class="px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-xs font-bold transition cursor-pointer">
            🔄 換一題
          </button>
        </div>
      </div>

      <!-- 連連看配對區 -->
      <div id="game-stage" class="relative py-2">
        <svg id="lines-svg" class="absolute inset-0 w-full h-full pointer-events-none z-10 overflow-visible"></svg>

        <div class="grid grid-cols-2 gap-6 sm:gap-16 md:gap-24 items-center relative z-20">
          <div id="left-column" class="flex flex-col gap-3 sm:gap-4 justify-center"></div>
          <div id="right-column" class="flex flex-col gap-3 sm:gap-4 justify-center"></div>
        </div>
      </div>

      <!-- 單題過關鼓勵條 -->
      <div id="round-clear-bar" class="hidden pt-4 border-t border-[var(--card-border)]">
        <div class="rounded-2xl bg-[var(--secondary)] border border-[var(--border)] p-4 flex flex-wrap items-center justify-between gap-3 animate-pop">
          <div class="flex items-center gap-3">
            <span class="text-3xl" aria-hidden="true">🎉</span>
            <div>
              <div id="clear-title" class="text-base sm:text-lg font-extrabold">太棒了！全部連對了！</div>
              <div id="clear-subtitle" class="text-xs sm:text-sm text-[var(--muted-foreground)]">獲得 1 顆星星，繼續挑戰下一題吧！</div>
            </div>
          </div>
          <div class="flex items-center gap-2">
            <button id="btn-next-level" type="button"
              class="hidden px-4 py-2.5 rounded-xl border border-[var(--border)] bg-[var(--card)] hover:opacity-90 text-sm font-bold transition cursor-pointer">
              ⬆️ 挑戰更難模式
            </button>
            <button id="btn-next-round" type="button"
              class="px-5 py-2.5 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm font-extrabold transition cursor-pointer shadow-sm">
              下一題 ➡️
            </button>
          </div>
        </div>
      </div>

      <!-- 題數挑戰結算成績單（含精靈球四級評等 + 答錯複習 + 錯誤重考） -->
      <div id="challenge-result-panel" class="hidden space-y-5 animate-pop">
        <!-- 分數與精靈球等級卡 -->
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

        <!-- 操作按鈕群 -->
        <div class="flex flex-wrap items-center justify-center sm:justify-between gap-2.5 pt-1">
          <div class="flex flex-wrap items-center justify-center gap-2">
            <button id="btn-retry-wrong" type="button"
              class="hidden px-4 py-2.5 rounded-xl bg-[var(--error)] text-white hover:opacity-90 text-sm font-extrabold transition cursor-pointer shadow-sm flex items-center gap-1.5">
              <span>🔁</span>
              <span id="btn-retry-wrong-label">錯誤重考（0 隻）</span>
            </button>
            <button id="btn-play-again" type="button"
              class="px-5 py-2.5 rounded-xl bg-[var(--primary)] text-[var(--primary-foreground)] hover:opacity-90 text-sm font-extrabold transition cursor-pointer shadow-sm">
              🚀 再挑戰一次
            </button>
          </div>
          <button id="btn-back-free" type="button"
            class="px-4 py-2.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-sm font-bold transition cursor-pointer">
            🎮 回到自由練習
          </button>
        </div>

        <!-- 答錯複習字卡區 -->
        <div id="wrong-review-section" class="hidden pt-4 border-t border-[var(--card-border)] space-y-3">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 class="text-base font-extrabold">📝 答錯寶可夢複習字卡</h2>
              <p class="text-xs text-[var(--muted-foreground)]">點擊卡片可反覆聽發音、記住國字，準備好就可以按上方「錯誤重考」！</p>
            </div>
            <span id="wrong-count-pill" class="px-2.5 py-1 rounded-lg bg-[var(--secondary)] border border-[var(--border)] text-xs font-bold">共 0 隻</span>
          </div>
          <div id="wrong-review-grid" class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3"></div>
        </div>

        <!-- 滿分零錯題賀卡 -->
        <div id="perfect-banner" class="hidden rounded-2xl border border-[var(--border)] bg-[var(--background)] p-4 text-center text-sm font-bold text-[var(--success)]">
          🌟 零失誤完美通關！沒有任何答錯的寶可夢，太佩服你了！
        </div>
      </div>
    </main>
  </div>

  <!-- 初代 151 寶可夢圖鑑複習彈窗 -->
  <div id="dex-modal" class="fixed inset-0 z-50 hidden items-center justify-center p-3 sm:p-6 bg-black/50">
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-2xl w-full max-w-5xl max-h-[90vh] flex flex-col shadow-xl overflow-hidden animate-pop">
      <div class="p-4 border-b border-[var(--border)] flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 class="text-lg font-extrabold">📖 初代 151 寶可夢國字圖鑑</h2>
          <p id="dex-summary" class="text-xs text-[var(--muted-foreground)]">點擊卡片可聽發音練習認字！已收服 0 / 151 隻</p>
        </div>
        <button id="btn-close-dex" type="button"
          class="px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--secondary)] hover:opacity-90 text-sm font-bold cursor-pointer">
          ✕ 關閉
        </button>
      </div>

      <div class="px-4 py-3 border-b border-[var(--card-border)] flex flex-wrap items-center gap-2 bg-[var(--background)]">
        <input id="dex-search" type="search" placeholder="搜尋編號或國字（例：025、龍、伊布）"
          class="flex-1 min-w-[180px] px-3 py-1.5 rounded-xl border border-[var(--border)] bg-[var(--card)] text-sm text-[var(--foreground)] placeholder:text-[var(--placeholder)] focus:outline-none focus:ring-2 focus:ring-[var(--primary)]" />
        <div id="dex-filters" class="flex items-center gap-1.5 overflow-x-auto no-scrollbar">
          <button type="button" data-dex-len="all" class="dex-filter-btn px-2.5 py-1.5 rounded-lg text-xs font-bold border border-[var(--border)] bg-[var(--primary)] text-[var(--primary-foreground)] cursor-pointer shrink-0">全部 (151)</button>
          <button type="button" data-dex-len="2" class="dex-filter-btn px-2.5 py-1.5 rounded-lg text-xs font-bold border border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">2字 (27)</button>
          <button type="button" data-dex-len="3" class="dex-filter-btn px-2.5 py-1.5 rounded-lg text-xs font-bold border border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">3字 (101)</button>
          <button type="button" data-dex-len="4" class="dex-filter-btn px-2.5 py-1.5 rounded-lg text-xs font-bold border border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">4字 (21)</button>
          <button type="button" data-dex-len="5" class="dex-filter-btn px-2.5 py-1.5 rounded-lg text-xs font-bold border border-[var(--border)] bg-[var(--secondary)] cursor-pointer shrink-0">5字 (2)</button>
        </div>
      </div>

      <div id="dex-grid" class="p-4 overflow-y-auto grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-3"></div>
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
        code: '#' + String(num).padStart(3, '0'),
        name,
        len: name.length,
        chars,
        bgTint: COLOR_TINTS[color] || COLOR_TINTS.gray,
        img
      };
    });

    const POKEMON_BY_ID = new Map(POKEMON_LIST.map(p => [p.id, p]));
    const POKEMON_BY_LEN = new Map();
    for (const p of POKEMON_LIST) {
      if (!POKEMON_BY_LEN.has(p.len)) POKEMON_BY_LEN.set(p.len, []);
      POKEMON_BY_LEN.get(p.len).push(p);
    }

    // 預先建立「同字數＋含相同國字」群組
    const SIMILAR_GROUPS = [];
    for (const len of [2, 3, 4]) {
      const list = POKEMON_BY_LEN.get(len) || [];
      const charMap = new Map();
      for (const p of list) {
        for (const ch of new Set(Array.from(p.name))) {
          if (!charMap.has(ch)) charMap.set(ch, []);
          charMap.get(ch).push(p);
        }
      }
      for (const [ch, members] of charMap.entries()) {
        if (members.length >= 2) SIMILAR_GROUPS.push({ len, sharedChar: ch, members });
      }
    }

    // =========================================================================
    // 2. 四個精靈球分數等級與原創 SVG 圖示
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
            <!-- 兩側粉紅凸起 -->
            <ellipse cx="24" cy="30" rx="11" ry="8" transform="rotate(-32 24 30)" fill="#ec4899" stroke="#1f2937" stroke-width="3"/>
            <ellipse cx="76" cy="30" rx="11" ry="8" transform="rotate(32 76 30)" fill="#ec4899" stroke="#1f2937" stroke-width="3"/>
            <!-- 白色 M 字 -->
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
            <!-- 黃色 H 條紋 -->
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
            <!-- 紅色斜條 -->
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

    function getRankForScore(score) {
      return BALL_RANKS.find(r => score >= r.minScore) || BALL_RANKS[BALL_RANKS.length - 1];
    }

    // =========================================================================
    // 3. 難度設定
    // =========================================================================
    const DIFFICULTIES = [
      { id: '1v1', label: '1對1', tag: '基礎', left: 1, right: 1, desc: '基礎入門：1 隻寶可夢配 1 個名字' },
      { id: '1v2', label: '1對2', tag: '二選一', left: 1, right: 2, desc: '二選一練習：從 2 個名字中找出正確的' },
      { id: '1v3', label: '1對3', tag: '三選一', left: 1, right: 3, desc: '三選一辨識：從 3 個名字中找出正確的' },
      { id: '2v2', label: '2對2', tag: '雙配對', left: 2, right: 2, desc: '雙倍連連看：把 2 隻寶可夢各自連到正確名字' },
      { id: '2v3', label: '2對3', tag: '含干擾', left: 2, right: 3, desc: '干擾挑戰：2 隻寶可夢配 3 個名字（多 1 個干擾項）' },
      { id: '3v3', label: '3對3', tag: '高手', left: 3, right: 3, desc: '高手連連看：一次完成 3 組寶可夢配對' },
      { id: '4v4', label: '4對4', tag: '大師', left: 4, right: 4, desc: '大師挑戰：一次完成 4 組寶可夢大配對！' }
    ];

    const LENGTH_MODES = [
      { id: 'same', label: '🎯 同字數選項', tag: '推薦', desc: '每題所有選項字數完全相同（例如都是 3 個字），不能用數的猜答案！' },
      { id: 'len3', label: '3️⃣ 專攻三字', tag: '101隻', desc: '只出 3 個字的寶可夢（皮卡丘、傑尼龜、小火龍等 101 隻）' },
      { id: 'len2', label: '2️⃣ 專攻二字', tag: '27隻', desc: '只出 2 個字的寶可夢（伊布、胖丁、耿鬼、超夢等 27 隻）' },
      { id: 'len4', label: '4️⃣ 專攻四字', tag: '21隻', desc: '只出 4 個字的寶可夢（妙蛙種子、拉普拉斯、化石翼龍等 21 隻）' },
      { id: 'similar', label: '🔥 同字又撞字', tag: '魔王', desc: '字數相同且含有相同國字（如小火龍／火恐龍／噴火龍），考驗真功夫！' },
      { id: 'mix', label: '🎲 混合字數', tag: '輕鬆', desc: '全 151 隻隨機出題，不限制字數' }
    ];

    const LINE_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6'];

    // =========================================================================
    // 4. 應用程式狀態
    // =========================================================================
    const state = {
      appMode: 'free', // 'free' | 'challenge'
      difficultyIndex: 2, // 預設 1對3
      lengthModeId: 'same',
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
      roundErroredLeftIds: new Set(), // 本題曾連錯的左側寶可夢 ID
      selectedSide: null,
      selectedId: null,
      isDragging: false,
      dragStartSide: null,
      dragStartId: null,
      dragPointer: { x: 0, y: 0 },
      hoverTarget: null,
      roundCleared: false,
      dexFilterLen: 'all',
      dexQuery: '',
      // 題數挑戰專屬狀態
      challenge: {
        active: false,
        finished: false,
        isRetry: false,
        totalQuestions: 10,
        currentQuestion: 1,
        totalPairs: 0,
        perfectPairs: 0,
        mistakeCount: 0,
        wrongMap: new Map(), // pokemonId -> missCount
        retryQueue: [], // 錯誤重考時的待考寶可夢陣列
        startTime: 0
      }
    };

    // =========================================================================
    // 5. 音效與語音朗讀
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

    const playSelectSound = () => playTone(520, 0.08, 'sine', 0, 0.1);
    const playCorrectSound = () => {
      playTone(523.25, 0.14, 'triangle', 0, 0.16);
      playTone(659.25, 0.16, 'triangle', 0.09, 0.16);
      playTone(783.99, 0.22, 'triangle', 0.18, 0.16);
    };
    const playWrongSound = () => {
      playTone(240, 0.16, 'sawtooth', 0, 0.09);
      playTone(190, 0.22, 'sawtooth', 0.11, 0.09);
    };
    const playFanfareSound = () => {
      [523.25, 659.25, 783.99, 1046.5].forEach((n, i) => playTone(n, 0.24, 'triangle', i * 0.1, 0.16));
    };

    function speakText(text) {
      if (!state.soundEnabled || !('speechSynthesis' in window)) return;
      try {
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = 'zh-TW';
        utter.rate = 0.9;
        utter.pitch = 1.08;
        window.speechSynthesis.speak(utter);
      } catch (e) {}
    }

    // =========================================================================
    // 6. 工具函式：洗牌、智慧抽題（含錯誤重考出題）與注音渲染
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

    function generateRoundItems(leftCount, rightCount, modeId) {
      // 錯誤重考模式：從錯題佇列抽題，並盡量搭配「同字數」干擾項！
      if (state.appMode === 'challenge' && state.challenge.isRetry && state.challenge.retryQueue.length > 0) {
        const qIdx = state.challenge.currentQuestion - 1;
        const target = state.challenge.retryQueue[qIdx % state.challenge.retryQueue.length];
        const neededDistractors = Math.max(0, rightCount - 1);
        const sameLenPool = (POKEMON_BY_LEN.get(target.len) || POKEMON_LIST);
        const exclude = new Set([target.id]);
        let distractors = pickFromPool(sameLenPool, neededDistractors, exclude);
        if (distractors.length < neededDistractors) {
          distractors.forEach(d => exclude.add(d.id));
          distractors = [...distractors, ...pickFromPool(POKEMON_LIST, neededDistractors - distractors.length, exclude)];
        }
        return {
          leftPicked: [target],
          rightPicked: shuffle([target, ...distractors]),
          label: `錯誤重考（${target.len} 個字）`
        };
      }

      const needed = rightCount;

      if (modeId === 'mix') {
        const picked = pickFromPool(POKEMON_LIST, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: '混合字數（全 151 隻）' };
      }

      if (modeId === 'len2' || modeId === 'len3' || modeId === 'len4') {
        const targetLen = Number(modeId.slice(3));
        const pool = POKEMON_BY_LEN.get(targetLen) || [];
        const picked = pickFromPool(pool, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `同為 ${targetLen} 個字` };
      }

      if (modeId === 'similar') {
        const eligible = SIMILAR_GROUPS.filter(g => g.members.length >= needed);
        if (eligible.length > 0) {
          const grp = eligible[Math.floor(Math.random() * eligible.length)];
          const picked = pickFromPool(grp.members, needed);
          return {
            leftPicked: picked.slice(0, leftCount),
            rightPicked: shuffle(picked),
            label: `撞字挑戰：${grp.len} 個字・都有「${grp.sharedChar}」`
          };
        }
        const fallback = SIMILAR_GROUPS[Math.floor(Math.random() * SIMILAR_GROUPS.length)];
        const picked = pickFromPool(fallback.members, needed);
        return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `同為 ${fallback.len} 個字` };
      }

      const candidates = [2, 3, 4].filter(l => (POKEMON_BY_LEN.get(l) || []).length >= needed);
      const weighted = [];
      for (const l of candidates) {
        const cnt = POKEMON_BY_LEN.get(l).length;
        for (let i = 0; i < cnt; i++) weighted.push(l);
      }
      const chosenLen = weighted[Math.floor(Math.random() * weighted.length)] || 3;
      const picked = pickFromPool(POKEMON_BY_LEN.get(chosenLen), needed);
      return { leftPicked: picked.slice(0, leftCount), rightPicked: shuffle(picked), label: `本題皆為 ${chosenLen} 個字` };
    }

    function renderWordWithZhuyin(pokemon, compact = false) {
      const glyphCls = (compact || pokemon.len >= 4) ? 'char-glyph-sm' : 'char-glyph';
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
      const m = String(Math.floor(sec / 60)).padStart(2, '0');
      const s = String(sec % 60).padStart(2, '0');
      return `${m}:${s}`;
    }

    // =========================================================================
    // 7. DOM 參照與分頁渲染
    // =========================================================================
    const els = {
      btnModeFree: document.getElementById('btn-mode-free'),
      btnModeChallenge: document.getElementById('btn-mode-challenge'),
      challengeSetupBar: document.getElementById('challenge-setup-bar'),
      challengeCountInput: document.getElementById('challenge-count-input'),
      btnStartChallenge: document.getElementById('btn-start-challenge'),
      btnStartChallengeLabel: document.getElementById('btn-start-challenge-label'),
      challengeProgressWrap: document.getElementById('challenge-progress-wrap'),
      challengeModeTag: document.getElementById('challenge-mode-tag'),
      challengeCounter: document.getElementById('challenge-counter'),
      challengeLiveAccuracy: document.getElementById('challenge-live-accuracy'),
      challengeLiveMistakes: document.getElementById('challenge-live-mistakes'),
      challengeProgressBar: document.getElementById('challenge-progress-bar'),
      difficultyTabs: document.getElementById('difficulty-tabs'),
      lengthTabs: document.getElementById('length-tabs'),
      modeDesc: document.getElementById('mode-desc'),
      lengthDesc: document.getElementById('length-desc'),
      roundBadge: document.getElementById('round-badge'),
      rulePill: document.getElementById('rule-pill'),
      progressText: document.getElementById('progress-text'),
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
      btnNextLevel: document.getElementById('btn-next-level'),
      btnNewRound: document.getElementById('btn-new-round'),
      challengeResultPanel: document.getElementById('challenge-result-panel'),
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
      btnBackFree: document.getElementById('btn-back-free'),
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
      dexModal: document.getElementById('dex-modal'),
      dexGrid: document.getElementById('dex-grid'),
      dexSummary: document.getElementById('dex-summary'),
      dexSearch: document.getElementById('dex-search'),
      dexFilters: document.getElementById('dex-filters')
    };

    function updateAppModeUI() {
      const isChallenge = state.appMode === 'challenge';
      els.btnModeFree.className = `px-3.5 py-2 rounded-xl border text-xs sm:text-sm font-extrabold transition cursor-pointer flex items-center gap-1.5 ${!isChallenge ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]' : 'bg-[var(--secondary)] text-[var(--foreground)] border-[var(--border)] hover:opacity-90'}`;
      els.btnModeChallenge.className = `px-3.5 py-2 rounded-xl border text-xs sm:text-sm font-extrabold transition cursor-pointer flex items-center gap-1.5 ${isChallenge ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)]' : 'bg-[var(--secondary)] text-[var(--foreground)] border-[var(--border)] hover:opacity-90'}`;
      els.challengeSetupBar.classList.toggle('hidden', !isChallenge);
      els.btnNewRound.classList.toggle('hidden', isChallenge && state.challenge.active);
      els.btnStartChallengeLabel.textContent = (isChallenge && state.challenge.active) ? '重新開始挑戰' : '開始挑戰';
    }

    function renderDifficultyTabs() {
      els.difficultyTabs.innerHTML = DIFFICULTIES.map((d, idx) => {
        const active = idx === state.difficultyIndex;
        const activeCls = active
          ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] shadow-sm'
          : 'bg-[var(--secondary)] text-[var(--foreground)] border-[var(--border)] hover:opacity-90';
        return `
          <button type="button" role="tab" aria-selected="${active}" data-diff-idx="${idx}"
            class="shrink-0 px-3 py-1.5 rounded-xl border text-xs sm:text-sm font-extrabold transition cursor-pointer flex items-center gap-1.5 ${activeCls}">
            <span>${d.label}</span>
            <span class="text-xs opacity-80 font-semibold">${d.tag}</span>
          </button>`;
      }).join('');

      els.modeDesc.textContent = DIFFICULTIES[state.difficultyIndex].desc;

      els.difficultyTabs.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          const idx = Number(btn.dataset.diffIdx);
          if (idx !== state.difficultyIndex) {
            state.difficultyIndex = idx;
            playSelectSound();
            renderDifficultyTabs();
            if (state.appMode === 'challenge' && state.challenge.active) {
              startChallenge(state.challenge.totalQuestions, false);
            } else {
              state.roundNumber = 1;
              startNewRound();
            }
          }
        });
      });
    }

    function renderLengthTabs() {
      els.lengthTabs.innerHTML = LENGTH_MODES.map(m => {
        const active = m.id === state.lengthModeId;
        const activeCls = active
          ? 'bg-[var(--primary)] text-[var(--primary-foreground)] border-[var(--primary)] shadow-sm'
          : 'bg-[var(--secondary)] text-[var(--foreground)] border-[var(--border)] hover:opacity-90';
        return `
          <button type="button" role="tab" aria-selected="${active}" data-len-mode="${m.id}"
            class="shrink-0 px-3 py-1.5 rounded-xl border text-xs font-extrabold transition cursor-pointer flex items-center gap-1.5 ${activeCls}">
            <span>${m.label}</span>
            <span class="text-xs opacity-80 font-semibold">${m.tag}</span>
          </button>`;
      }).join('');

      const cur = LENGTH_MODES.find(m => m.id === state.lengthModeId);
      els.lengthDesc.textContent = cur ? cur.desc : '';

      els.lengthTabs.querySelectorAll('button').forEach(btn => {
        btn.addEventListener('click', () => {
          const id = btn.dataset.lenMode;
          if (id !== state.lengthModeId) {
            state.lengthModeId = id;
            playSelectSound();
            renderLengthTabs();
            if (state.appMode === 'challenge' && state.challenge.active) {
              startChallenge(state.challenge.totalQuestions, false);
            } else {
              state.roundNumber = 1;
              startNewRound();
            }
          }
        });
      });
    }

    // =========================================================================
    // 8. 題數挑戰流程（開始、結算、錯誤重考）
    // =========================================================================
    function startChallenge(questionCount, isRetry = false, retryList = []) {
      const clamped = Math.max(1, Math.min(50, Number(questionCount) || 10));
      state.appMode = 'challenge';
      if (!isRetry) els.challengeCountInput.value = String(clamped);

      state.challenge = {
        active: true,
        finished: false,
        isRetry,
        totalQuestions: isRetry ? retryList.length : clamped,
        currentQuestion: 1,
        totalPairs: 0,
        perfectPairs: 0,
        mistakeCount: 0,
        wrongMap: new Map(),
        retryQueue: isRetry ? shuffle(retryList) : [],
        startTime: Date.now()
      };

      els.challengeResultPanel.classList.add('hidden');
      els.gameStage.classList.remove('hidden');
      els.challengeProgressWrap.classList.remove('hidden');
      updateAppModeUI();
      startNewRound();
    }

    function finishChallenge() {
      const ch = state.challenge;
      ch.active = false;
      ch.finished = true;

      const score = ch.totalPairs > 0 ? Math.round((ch.perfectPairs / ch.totalPairs) * 100) : 0;
      const rank = getRankForScore(score);
      const elapsed = Date.now() - ch.startTime;

      els.gameStage.classList.add('hidden');
      els.roundClearBar.classList.add('hidden');
      els.challengeProgressWrap.classList.add('hidden');
      els.challengeResultPanel.classList.remove('hidden');
      updateAppModeUI();

      // 顯示精靈球等級與分數
      els.resultBallSvg.innerHTML = rank.svg;
      els.resultRankBadge.textContent = rank.name;
      els.resultRankBadge.setAttribute('style', rank.badgeStyle);
      els.resultModeBadge.textContent = ch.isRetry
        ? `錯誤重考・共 ${ch.totalQuestions} 題`
        : `${DIFFICULTIES[state.difficultyIndex].label}・${ch.totalQuestions} 題挑戰`;
      els.resultScore.textContent = String(score);
      els.resultMessage.textContent = rank.message;
      els.statPerfect.textContent = `一次連對：${ch.perfectPairs} / ${ch.totalPairs}`;
      els.statMistakes.textContent = `失誤次數：${ch.mistakeCount}`;
      els.statTime.textContent = `花費時間：${formatDuration(elapsed)}`;

      // 高亮目前得到的精靈球等級卡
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

      // 答錯複習與錯誤重考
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
    // 9. 開始單題與渲染配對板
    // =========================================================================
    function startNewRound() {
      const diff = DIFFICULTIES[state.difficultyIndex];
      const effectiveRight = (state.appMode === 'challenge' && state.challenge.isRetry)
        ? Math.max(2, Math.min(3, diff.right)) // 錯誤重考至少提供 2~3 個同字數選項讓小朋友辨識
        : diff.right;
      const effectiveLeft = (state.appMode === 'challenge' && state.challenge.isRetry) ? 1 : diff.left;

      const { leftPicked, rightPicked, label } = generateRoundItems(effectiveLeft, effectiveRight, state.lengthModeId);

      for (const p of leftPicked) state.recentIds.push(p.id);
      if (state.recentIds.length > 40) state.recentIds = state.recentIds.slice(-40);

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
      els.challengeResultPanel.classList.add('hidden');
      els.gameStage.classList.remove('hidden');

      updateStatusUI();
      renderBoard();
      requestAnimationFrame(drawAllLines);
    }

    function updateStatusUI() {
      const isCh = state.appMode === 'challenge' && state.challenge.active;
      if (isCh) {
        const ch = state.challenge;
        els.challengeProgressWrap.classList.remove('hidden');
        els.challengeModeTag.textContent = ch.isRetry ? '🔁 錯誤重考中' : '🏆 題數挑戰中';
        els.challengeCounter.textContent = `第 ${ch.currentQuestion} / ${ch.totalQuestions} 題`;
        els.challengeLiveAccuracy.textContent = `一次連對：${ch.perfectPairs} / ${ch.totalPairs}`;
        els.challengeLiveMistakes.textContent = `失誤：${ch.mistakeCount}`;
        const pct = Math.round(((ch.currentQuestion - 1 + (state.roundCleared ? 1 : 0)) / ch.totalQuestions) * 100);
        els.challengeProgressBar.style.width = `${pct}%`;
        els.roundBadge.textContent = `第 ${ch.currentQuestion} / ${ch.totalQuestions} 題`;
      } else {
        els.challengeProgressWrap.classList.add('hidden');
        els.roundBadge.textContent = `第 ${state.roundNumber} 題`;
      }

      els.rulePill.textContent = state.roundRuleLabel;
      els.progressText.textContent = `已配對 ${state.matches.size} / ${state.leftItems.length}`;
      els.starCount.textContent = String(state.stars);
      els.caughtBadge.textContent = `${state.caughtIds.size}/151`;
    }

    function renderBoard() {
      els.leftColumn.innerHTML = state.leftItems.map(p => {
        const isMatched = state.matches.has(p.id);
        const isSelected = state.selectedSide === 'left' && state.selectedId === p.id;
        return `
          <div id="left-card-${p.id}" data-side="left" data-id="${p.id}"
            class="match-card relative flex items-center justify-between gap-2 sm:gap-3 p-2.5 sm:p-3 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] cursor-pointer select-none ${isMatched ? 'is-matched' : ''} ${isSelected ? 'is-selected' : ''}"
            style="background-image: linear-gradient(135deg, ${p.bgTint}, transparent 72%);">
            <span class="absolute top-1.5 left-2.5 text-xs font-mono font-bold text-[var(--muted-foreground)] opacity-75">${p.code}</span>
            <div class="flex items-center justify-center flex-1 py-1">
              <img src="${p.img}" alt="寶可夢 ${p.code}" class="poke-img w-20 h-20 sm:w-24 sm:h-24 object-contain" draggable="false" />
            </div>
            <div class="flex items-center gap-1.5 shrink-0">
              ${isMatched ? '<span class="text-base sm:text-lg" aria-label="配對成功">✅</span>' : ''}
              <div class="anchor-dot" data-anchor="left-${p.id}"></div>
            </div>
          </div>`;
      }).join('');

      els.rightColumn.innerHTML = state.rightItems.map(p => {
        const isMatched = Array.from(state.matches.values()).some(m => m.rightId === p.id);
        const isSelected = state.selectedSide === 'right' && state.selectedId === p.id;
        return `
          <div id="right-card-${p.id}" data-side="right" data-id="${p.id}"
            class="match-card relative flex items-center justify-between gap-1.5 sm:gap-3 p-2.5 sm:p-3.5 rounded-2xl border-2 border-[var(--border)] bg-[var(--card)] cursor-pointer select-none min-h-[88px] sm:min-h-[112px] ${isMatched ? 'is-matched' : ''} ${isSelected ? 'is-selected' : ''} ${state.showZhuyin ? '' : 'hide-zhuyin'}">
            <div class="anchor-dot" data-anchor="right-${p.id}"></div>
            <div class="flex-1 flex items-center justify-center flex-wrap py-1">
              ${renderWordWithZhuyin(p)}
            </div>
            <button type="button" data-speak="${p.name}" title="聽發音"
              class="speak-btn w-8 h-8 sm:w-9 sm:h-9 rounded-full bg-[var(--secondary)] border border-[var(--border)] hover:opacity-85 flex items-center justify-center text-sm shrink-0 cursor-pointer"
              aria-label="朗讀 ${p.name}">
              🔊
            </button>
          </div>`;
      }).join('');

      bindCardEvents();
    }

    // =========================================================================
    // 10. 拖曳連線 & 點擊連線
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
      if (!state.selectedSide) {
        state.selectedSide = side;
        state.selectedId = id;
        playSelectSound();
        if (side === 'right') {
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
        if (side === 'right') {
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
    // 11. 配對判定與計分記錄
    // =========================================================================
    function attemptMatch(leftId, rightId) {
      state.selectedSide = null;
      state.selectedId = null;

      if (leftId === rightId) {
        const color = LINE_COLORS[state.matches.size % LINE_COLORS.length];
        state.matches.set(leftId, { rightId, color });
        state.caughtIds.add(leftId);

        // 題數挑戰計分：記錄該寶可夢是否一次連對
        if (state.appMode === 'challenge' && state.challenge.active) {
          state.challenge.totalPairs += 1;
          if (!state.roundErroredLeftIds.has(leftId)) {
            state.challenge.perfectPairs += 1;
          }
        }

        playCorrectSound();
        const pokemon = POKEMON_BY_ID.get(leftId);
        if (pokemon) setTimeout(() => speakText(pokemon.name), 180);

        updateStatusUI();
        renderBoard();
        requestAnimationFrame(drawAllLines);

        if (state.matches.size === state.leftItems.length) {
          onRoundCleared();
        }
      } else {
        // 連錯：標記該寶可夢為本題失誤，並記錄到答錯清單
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

      // 題數挑戰模式：判斷是否最後一題
      if (state.appMode === 'challenge' && state.challenge.active) {
        const ch = state.challenge;
        const isLast = ch.currentQuestion >= ch.totalQuestions;
        els.btnNextLevel.classList.add('hidden');
        els.btnNextRound.textContent = isLast ? '🏆 查看成績單' : '下一題 ➡️';
        els.clearTitle.textContent = isLast ? '挑戰完成！快來看看獲得哪種精靈球！' : '完成這題囉！';
        els.clearSubtitle.textContent = `目前進度 ${ch.currentQuestion} / ${ch.totalQuestions} 題・一次連對 ${ch.perfectPairs} / ${ch.totalPairs}`;
        els.roundClearBar.classList.remove('hidden');
        if (!isLast) setTimeout(playFanfareSound, 260);
        return;
      }

      // 自由練習模式
      setTimeout(() => {
        playFanfareSound();
        launchConfetti();
      }, 320);

      const praises = [
        '太棒了！全部連對了！',
        '好厲害喔！寶可夢大師！',
        '答對了！你好會認國字！',
        '超強的！又收服寶可夢囉！'
      ];
      els.clearTitle.textContent = praises[(state.roundNumber - 1) % praises.length];
      els.clearSubtitle.textContent = `目前累積 ⭐ ${state.stars} 顆星星・圖鑑已收服 ${state.caughtIds.size} / 151 隻`;
      els.btnNextRound.textContent = '下一題 ➡️';

      if (state.difficultyIndex < DIFFICULTIES.length - 1) {
        const nextDiff = DIFFICULTIES[state.difficultyIndex + 1];
        els.btnNextLevel.textContent = `⬆️ 試試 ${nextDiff.label}`;
        els.btnNextLevel.classList.remove('hidden');
      } else {
        els.btnNextLevel.classList.add('hidden');
      }

      els.roundClearBar.classList.remove('hidden');
    }

    // =========================================================================
    // 12. SVG 貝茲曲線繪製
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
      state.matches.forEach((info, leftId) => {
        const p1 = getAnchorCenter('left', leftId);
        const p2 = getAnchorCenter('right', info.rightId);
        if (!p1 || !p2) return;
        const d = makeCurvePath(p1, p2);
        parts.push(`<path d="${d}" stroke="${info.color}" stroke-width="5" class="connection-line" opacity="0.9"/>`);
        parts.push(`<circle cx="${p1.x}" cy="${p1.y}" r="5" fill="${info.color}"/>`);
        parts.push(`<circle cx="${p2.x}" cy="${p2.y}" r="5" fill="${info.color}"/>`);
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
          parts.push(`<path d="${d}" stroke="${primaryColor}" stroke-width="4.5" class="drag-line"/>`);
        }
      }

      els.linesSvg.innerHTML = parts.join('');
    }

    window.addEventListener('resize', () => requestAnimationFrame(drawAllLines));
    window.addEventListener('themechange', () => requestAnimationFrame(drawAllLines));

    // =========================================================================
    // 13. 慶祝彩帶動畫
    // =========================================================================
    const confettiCanvas = document.getElementById('confetti-canvas');
    const confettiCtx = confettiCanvas.getContext('2d');
    let confettiParticles = [];
    let confettiRaf = null;

    function launchConfetti() {
      confettiCanvas.width = window.innerWidth;
      confettiCanvas.height = window.innerHeight;
      const colors = ['#facc15', '#38bdf8', '#fb923c', '#22c55e', '#f472b6', '#a855f7'];
      confettiParticles = Array.from({ length: 75 }, () => ({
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
    // 14. 初代 151 寶可夢圖鑑彈窗
    // =========================================================================
    function renderDexGrid() {
      els.dexSummary.textContent = `點擊卡片可聽發音練習認字！已收服 ${state.caughtIds.size} / 151 隻`;
      const q = state.dexQuery.trim();
      const filtered = POKEMON_LIST.filter(p => {
        if (state.dexFilterLen !== 'all' && p.len !== Number(state.dexFilterLen)) return false;
        if (q && !p.name.includes(q) && !p.code.includes(q) && !String(p.num).includes(q)) return false;
        return true;
      });

      if (filtered.length === 0) {
        els.dexGrid.innerHTML = `<div class="col-span-full py-10 text-center text-sm text-[var(--muted-foreground)]">找不到符合「${q}」的寶可夢</div>`;
        return;
      }

      els.dexGrid.innerHTML = filtered.map(p => {
        const caught = state.caughtIds.has(p.id);
        return `
          <button type="button" data-dex-speak="${p.name}"
            class="relative flex flex-col items-center gap-1.5 p-2.5 rounded-2xl border border-[var(--border)] bg-[var(--card)] hover:scale-[1.02] transition cursor-pointer ${state.showZhuyin ? '' : 'hide-zhuyin'}"
            style="background-image: linear-gradient(180deg, ${p.bgTint}, transparent 65%);">
            <div class="w-full flex items-center justify-between text-xs font-mono text-[var(--muted-foreground)]">
              <span>${p.code}</span>
              <span title="${caught ? '已在遊戲中連對收服' : '尚未收服'}">${caught ? '🔴' : ''}</span>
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
    // 15. 事件綁定與啟動
    // =========================================================================
    els.btnModeFree.addEventListener('click', () => {
      if (state.appMode === 'free') return;
      state.appMode = 'free';
      state.challenge.active = false;
      state.challenge.finished = false;
      playSelectSound();
      updateAppModeUI();
      startNewRound();
    });

    els.btnModeChallenge.addEventListener('click', () => {
      if (state.appMode === 'challenge') return;
      state.appMode = 'challenge';
      playSelectSound();
      startChallenge(els.challengeCountInput.value, false);
    });

    document.querySelectorAll('.preset-count-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const cnt = Number(btn.dataset.presetCount);
        els.challengeCountInput.value = String(cnt);
        playSelectSound();
        startChallenge(cnt, false);
      });
    });

    els.btnStartChallenge.addEventListener('click', () => {
      playSelectSound();
      startChallenge(els.challengeCountInput.value, false);
    });

    els.btnPlayAgain.addEventListener('click', () => {
      playSelectSound();
      startChallenge(els.challengeCountInput.value, false);
    });

    els.btnBackFree.addEventListener('click', () => {
      state.appMode = 'free';
      state.challenge.active = false;
      state.challenge.finished = false;
      playSelectSound();
      updateAppModeUI();
      startNewRound();
    });

    els.btnNextRound.addEventListener('click', () => {
      playSelectSound();
      if (state.appMode === 'challenge' && state.challenge.active) {
        if (state.challenge.currentQuestion >= state.challenge.totalQuestions) {
          finishChallenge();
        } else {
          state.challenge.currentQuestion += 1;
          startNewRound();
        }
      } else {
        state.roundNumber += 1;
        startNewRound();
      }
    });

    els.btnNextLevel.addEventListener('click', () => {
      if (state.difficultyIndex < DIFFICULTIES.length - 1) {
        state.difficultyIndex += 1;
        state.roundNumber = 1;
        playSelectSound();
        renderDifficultyTabs();
        startNewRound();
      }
    });

    els.btnNewRound.addEventListener('click', () => {
      playSelectSound();
      startNewRound();
    });

    els.btnToggleZhuyin.addEventListener('click', () => {
      state.showZhuyin = !state.showZhuyin;
      els.zhuyinState.textContent = state.showZhuyin ? '開' : '關';
      playSelectSound();
      renderBoard();
      requestAnimationFrame(drawAllLines);
      // 同步更新成績單中的答錯字卡注音顯示
      els.wrongReviewGrid.querySelectorAll('button').forEach(b => {
        b.classList.toggle('hide-zhuyin', !state.showZhuyin);
      });
    });

    els.btnToggleSound.addEventListener('click', () => {
      state.soundEnabled = !state.soundEnabled;
      els.soundIcon.textContent = state.soundEnabled ? '🔊' : '🔇';
      els.soundState.textContent = state.soundEnabled ? '聲音開' : '靜音';
      if (state.soundEnabled) playSelectSound();
    });

    els.btnOpenDex.addEventListener('click', () => {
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

    els.dexSearch.addEventListener('input', e => {
      state.dexQuery = e.target.value;
      renderDexGrid();
    });

    els.dexFilters.querySelectorAll('.dex-filter-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        state.dexFilterLen = btn.dataset.dexLen;
        els.dexFilters.querySelectorAll('.dex-filter-btn').forEach(b => {
          const active = b.dataset.dexLen === state.dexFilterLen;
          b.className = `dex-filter-btn px-2.5 py-1.5 rounded-lg text-xs font-bold border border-[var(--border)] cursor-pointer shrink-0 ${active ? 'bg-[var(--primary)] text-[var(--primary-foreground)]' : 'bg-[var(--secondary)]'}`;
        });
        renderDexGrid();
      });
    });

    // 啟動！
    updateAppModeUI();
    renderDifficultyTabs();
    renderLengthTabs();
    startNewRound();
  </script>
</body>
</html>
"""

def main():
    raw_json = open(DATA_PATH, encoding="utf-8").read()
    html = HTML_TEMPLATE.replace("__POKEMON_JSON__", raw_json)
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Wrote {HTML_PATH} ({len(html)/1024:.1f} KB)")

if __name__ == "__main__":
    main()
