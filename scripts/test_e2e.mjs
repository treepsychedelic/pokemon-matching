#!/usr/bin/env node
/**
 * 寶可夢國字連連看 — 核心功能自動化 E2E 測試套件（排除實驗功能區）
 *
 * 對應文件：docs/feature_matrix.md & spec/PokemonMatching.tla
 * 使用真實無頭 Google Chrome (CDP) 驗證所有非實驗性核心路線，
 * 並強制斷言 0 個未捕獲例外 (Runtime.exceptionThrown) 與 0 個 console.error。
 */

import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const TARGET_HTML = process.argv[2] ? path.resolve(process.argv[2]) : path.join(ROOT, 'index.html');
const FILE_URL = `file://${TARGET_HTML}`;
const CHROME_BIN = process.env.CHROME_BIN || 'google-chrome';
const PORT = 9240 + Math.floor(Math.random() * 400);

function assert(cond, msg) {
  if (!cond) throw new Error(`Assertion failed: ${msg}`);
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

async function waitForDevTools(port, timeoutMs = 10000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json`);
      if (res.ok) {
        const list = await res.json();
        const page = list.find(t => t.type === 'page' && t.webSocketDebuggerUrl);
        if (page) return page;
      }
    } catch {}
    await sleep(150);
  }
  throw new Error('Timed out waiting for Chrome DevTools endpoint');
}

async function runSuite() {
  const chrome = spawn(CHROME_BIN, [
    '--headless=new',
    '--no-sandbox',
    '--disable-gpu',
    '--disable-dev-shm-usage',
    '--window-size=1280,800',
    `--remote-debugging-port=${PORT}`,
    FILE_URL
  ], { stdio: 'ignore' });

  const pageErrors = [];
  const consoleErrors = [];
  let ws;

  try {
    const page = await waitForDevTools(PORT);
    ws = new WebSocket(page.webSocketDebuggerUrl);
    let cid = 0;
    const pending = new Map();

    ws.onmessage = e => {
      const msg = JSON.parse(e.data);
      if (msg.id && pending.has(msg.id)) {
        pending.get(msg.id)(msg);
        pending.delete(msg.id);
      } else if (msg.method === 'Runtime.exceptionThrown') {
        const d = msg.params.exceptionDetails;
        pageErrors.push(d?.exception?.description || d?.text || JSON.stringify(d));
      } else if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') {
        consoleErrors.push(msg.params.args.map(a => a.value || a.description).join(' '));
      }
    };

    const send = (method, params = {}) => new Promise((resolve, reject) => {
      const id = ++cid;
      pending.set(id, msg => {
        if (msg.error) reject(new Error(`${method}: ${msg.error.message}`));
        else resolve(msg.result);
      });
      ws.send(JSON.stringify({ id, method, params }));
    });

    const evalJS = async expr => {
      const r = await send('Runtime.evaluate', {
        expression: `(() => { ${expr} })()`,
        returnByValue: true,
        awaitPromise: true
      });
      if (r.exceptionDetails) {
        throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
      }
      return r.result?.value;
    };

    await new Promise(r => (ws.onopen = r));
    await send('Runtime.enable');
    await sleep(600);

    const results = [];
    const runTest = async (name, fn) => {
      const t0 = Date.now();
      await fn();
      const ms = Date.now() - t0;
      results.push({ name, ms });
      console.log(`[PASS] ${name} (${ms}ms)`);
    };

    // -----------------------------------------------------------------------
    // T01: 首頁與五大地區切換（關都/城都/豐緣/帕底亞/全部）
    // -----------------------------------------------------------------------
    await runTest('T01_HomeAndRegions', async () => {
      const info = await evalJS(`
        const homeVisible = !document.getElementById('view-home').classList.contains('hidden');
        const regionBtns = [...document.querySelectorAll('#region-tabs button')];
        const tierCounts = [];
        for (const b of regionBtns) {
          b.click();
          tierCounts.push(document.querySelectorAll('#quick-tier-grid button').length);
        }
        // 切回關都
        regionBtns[0].click();
        return { homeVisible, regionCount: regionBtns.length, tierCounts };
      `);
      assert(info.homeVisible, 'Home view should be visible initially');
      assert(info.regionCount === 5, `Expected 5 region tabs, got ${info.regionCount}`);
      assert(info.tierCounts.every(c => c === 4), `Every region should have 4 quick tiers: ${info.tierCounts}`);
    });

    // -----------------------------------------------------------------------
    // T02: 全域控制（注音預設開、預習開關、聲音關閉需家長鎖）
    // -----------------------------------------------------------------------
    await runTest('T02_GlobalToggles', async () => {
      const res = await evalJS(`
        const zInit = document.getElementById('zhuyin-state').textContent.trim();
        document.getElementById('btn-toggle-zhuyin').click();
        const zOff = document.getElementById('zhuyin-state').textContent.trim();
        document.getElementById('btn-toggle-zhuyin').click();
        const zBack = document.getElementById('zhuyin-state').textContent.trim();

        const pInit = document.getElementById('preview-toggle-badge').textContent.trim();
        document.getElementById('btn-toggle-preview').click();
        const pOff = document.getElementById('preview-toggle-badge').textContent.trim();
        document.getElementById('btn-toggle-preview').click();
        const pBack = document.getElementById('preview-toggle-badge').textContent.trim();

        // 聲音預設開，點關閉必須跳出家長鎖
        document.getElementById('btn-toggle-sound').click();
        const gateOpened = !document.getElementById('parental-gate-modal').classList.contains('hidden');
        document.getElementById('btn-parental-cancel').click();
        const gateClosed = document.getElementById('parental-gate-modal').classList.contains('hidden');
        const soundStillOn = document.getElementById('sound-state').textContent.includes('開');

        return { zInit, zOff, zBack, pInit, pOff, pBack, gateOpened, gateClosed, soundStillOn };
      `);
      assert(res.zInit === '開' && res.zOff === '關' && res.zBack === '開', `Zhuyin toggle failed: ${JSON.stringify(res)}`);
      assert(res.pInit === '開' && res.pOff === '關' && res.pBack === '開', `Preview toggle failed: ${JSON.stringify(res)}`);
      assert(res.gateOpened && res.gateClosed && res.soundStillOn, `Sound parental gate guard failed: ${JSON.stringify(res)}`);
    });

    // -----------------------------------------------------------------------
    // T03: 上方圖鑑彈窗（分批渲染防異常、捲軸鎖定、地區/字數/搜尋、安全關閉）
    // -----------------------------------------------------------------------
    await runTest('T03_PokedexModal', async () => {
      const res = await evalJS(`
        document.getElementById('btn-open-dex').click();
        const modal = document.getElementById('dex-modal');
        const grid = document.getElementById('dex-grid');
        const loadMoreWrap = document.getElementById('dex-load-more-wrap');
        const btnLoadMore = document.getElementById('btn-dex-load-more');

        const opened = !modal.classList.contains('hidden') && getComputedStyle(modal).display === 'flex';
        const bodyLockedOnOpen = document.body.style.overflow === 'hidden';
        const initialCards = grid.children.length;
        const loadMoreVisible = !loadMoreWrap.classList.contains('hidden');

        // 載入第二批
        btnLoadMore.click();
        const afterLoadMoreCards = grid.children.length;

        // 切換地區（帕底亞）與字數（3字）
        const paldeaTab = document.querySelector('.dex-region-btn[data-dex-region="paldea"]');
        paldeaTab.click();
        const paldeaInitial = grid.children.length;

        const len3Btn = document.querySelector('.dex-filter-btn[data-dex-len="3"]');
        len3Btn.click();
        const paldea3Initial = grid.children.length;

        // 切回全部與全部字數並測試搜尋與 XSS 防護
        document.querySelector('.dex-region-btn[data-dex-region="all"]').click();
        document.querySelector('.dex-filter-btn[data-dex-len="all"]').click();
        const searchInput = document.getElementById('dex-search');
        searchInput.value = '皮卡丘';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
        const searchPikaCount = grid.children.length;

        // 點擊卡片聽發音（不可報錯）
        grid.querySelector('button[data-dex-speak]')?.click();

        // 測試無結果＋特殊字元安全跳脫
        searchInput.value = '<img src=x onerror=alert(1)>';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
        const xssInjected = !!grid.querySelector('img');
        const emptyMsg = grid.textContent.includes('找不到符合');

        // 清空搜尋並關閉圖鑑
        searchInput.value = '';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
        document.getElementById('btn-close-dex').click();
        const closed = modal.classList.contains('hidden');
        const bodyUnlockedOnClose = document.body.style.overflow === '';

        return {
          opened, bodyLockedOnOpen, initialCards, loadMoreVisible,
          afterLoadMoreCards, paldeaInitial, paldea3Initial,
          searchPikaCount, xssInjected, emptyMsg, closed, bodyUnlockedOnClose
        };
      `);
      assert(res.opened, 'Pokédex modal did not open');
      assert(res.bodyLockedOnOpen, 'Body scroll should be locked while Pokédex is open');
      assert(res.initialCards === 40, `Expected initial batched render of 40 cards, got ${res.initialCards}`);
      assert(res.loadMoreVisible, 'Load-more button should be visible for 506 Pokémon');
      assert(res.afterLoadMoreCards === 80, `Expected 80 cards after load-more, got ${res.afterLoadMoreCards}`);
      assert(res.paldeaInitial === 40, `Expected 40 initial Paldea cards, got ${res.paldeaInitial}`);
      assert(res.paldea3Initial > 0 && res.paldea3Initial <= 40, `Unexpected Paldea 3-char count: ${res.paldea3Initial}`);
      assert(res.searchPikaCount === 1, `Expected 1 result for 皮卡丘, got ${res.searchPikaCount}`);
      assert(!res.xssInjected && res.emptyMsg, 'Search empty state must safely escape HTML');
      assert(res.closed && res.bodyUnlockedOnClose, 'Closing Pokédex must hide modal and unlock body scroll');
    });

    // -----------------------------------------------------------------------
    // T04: 快速開玩 → 考前閃卡預習 → 全螢幕配對 → 答錯介紹卡 → 過關返回
    // -----------------------------------------------------------------------
    await runTest('T04_QuickPlayPreviewAndGame', async () => {
      // 點擊第二階難度（至少 2 個選項，方便測答錯彈窗）
      const previewInfo = await evalJS(`
        const tiers = [...document.querySelectorAll('#quick-tier-grid button')];
        tiers[1].click();
        const inPreview = !document.getElementById('view-preview').classList.contains('hidden');
        const appHidden = document.getElementById('app-container').classList.contains('hidden');
        const bodyLocked = document.body.style.overflow === 'hidden';
        const zhuyinOn = document.getElementById('zhuyin-state').textContent.trim() === '開';
        document.getElementById('btn-preview-next').click();
        return { inPreview, appHidden, bodyLocked, zhuyinOn };
      `);
      assert(previewInfo.inPreview && previewInfo.appHidden && previewInfo.bodyLocked && previewInfo.zhuyinOn,
        `Preview invariants failed: ${JSON.stringify(previewInfo)}`);

      // 等待 260ms 防連點鎖釋放後再點跳過進入正式答題
      await sleep(320);
      await evalJS(`document.getElementById('btn-preview-skip').click();`);

      // 等待轉場與題目渲染完成（最多 3 秒）
      let ready = false;
      for (let i = 0; i < 30; i++) {
        ready = await evalJS(`
          return !document.getElementById('view-game').classList.contains('hidden')
            && document.querySelectorAll('#left-column [id^="left-card-"]').length > 0;
        `);
        if (ready) break;
        await sleep(100);
      }
      assert(ready, 'Timed out waiting for fullscreen game board to render');

      // 確認進入 game 畫面，故意配錯一次觸發 #wrong-card-modal（模擬真實兩點點擊 pointerdown + pointerup）
      const wrongTrigger = await evalJS(`
        const tapCard = el => {
          const r = el.getBoundingClientRect();
          const cx = r.left + r.width / 2;
          const cy = r.top + r.height / 2;
          el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
          window.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
        };
        const inGame = !document.getElementById('view-game').classList.contains('hidden');
        const leftCards = [...document.querySelectorAll('#left-column [id^="left-card-"]')];
        const rightCards = [...document.querySelectorAll('#right-column [id^="right-card-"]')];
        const leftId = leftCards[0].id.replace('left-card-', '');
        const wrongRight = rightCards.find(c => c.id.replace('right-card-', '') !== leftId);
        tapCard(leftCards[0]);
        tapCard(wrongRight);
        return { inGame, leftId, wrongRightId: wrongRight.id.replace('right-card-', '') };
      `);
      assert(wrongTrigger.inGame, 'Should be in fullscreen game view');

      // 等待 380ms 晃動後跳出答錯介紹卡
      await sleep(500);

      const wrongModalCheck = await evalJS(`
        const modal = document.getElementById('wrong-card-modal');
        const visible = !modal.classList.contains('hidden') && getComputedStyle(modal).display === 'flex';
        const modalText = modal.textContent;
        const leftName = document.getElementById('left-card-' + ${JSON.stringify('')}) ? '' : '';
        const hasSpeechBubble = !!document.getElementById('wrong-card-speech');
        const hasImg = !!document.getElementById('wrong-card-img').getAttribute('src');
        const wrongAlt = document.getElementById('wrong-card-img').getAttribute('alt') || '';
        const hasZhuyin = document.getElementById('wrong-card-word').querySelectorAll('.char-unit').length > 0;
        const leftImgAlt = document.querySelector('#left-card-' + ${JSON.stringify('')} + ' img')?.getAttribute('alt') || '';
        document.getElementById('btn-wrong-card-speak').click();
        document.getElementById('btn-wrong-card-close').click();
        const closed = modal.classList.contains('hidden');
        return { visible, modalText, hasSpeechBubble, hasImg, wrongAlt, hasZhuyin, closed };
      `);
      const targetName = await evalJS(`return document.querySelector('#left-card-' + ${JSON.stringify(wrongTrigger.leftId)} + ' img')?.getAttribute('alt') || '';`);
      assert(wrongModalCheck.visible, 'Wrong-option intro modal should open after wrong match');
      assert(!wrongModalCheck.hasSpeechBubble, 'Wrong-option modal should NOT render a speech text bubble');
      assert(targetName && !wrongModalCheck.modalText.includes(targetName),
        `Wrong-option modal must NOT leak target answer "${targetName}" in text: ${wrongModalCheck.modalText}`);
      assert(wrongModalCheck.hasImg && wrongModalCheck.hasZhuyin, 'Wrong modal should render image and Zhuyin');
      assert(wrongModalCheck.closed, 'Wrong modal should close on click');

      // 配對完成本回合並返回首頁
      const clearAndExit = await evalJS(`
        const tapCard = el => {
          const r = el.getBoundingClientRect();
          const cx = r.left + r.width / 2;
          const cy = r.top + r.height / 2;
          el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
          window.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
        };
        const ids = [...document.querySelectorAll('#left-column [id^="left-card-"]')].map(c => c.id.replace('left-card-', ''));
        for (const id of ids) {
          const lc = document.getElementById('left-card-' + id);
          const rc = document.getElementById('right-card-' + id);
          if (lc && rc) { tapCard(lc); tapCard(rc); }
        }
        const clearVisible = !document.getElementById('round-clear-bar').classList.contains('hidden');
        document.getElementById('btn-back-setup').click();
        const backHome = !document.getElementById('view-home').classList.contains('hidden');
        const bodyUnlocked = document.body.style.overflow === '';
        return { clearVisible, backHome, bodyUnlocked };
      `);
      assert(clearAndExit.clearVisible, 'Round clear bar should show after matching all pairs');
      assert(clearAndExit.backHome && clearAndExit.bodyUnlocked, 'Exiting quick game should return to home and unlock scroll');
    });

    // -----------------------------------------------------------------------
    // T05: 家長鎖驗證 ＋ 進階自訂設定 3 步驟精靈
    // -----------------------------------------------------------------------
    await runTest('T05_ParentalGateAndCustomSetup', async () => {
      const res = await evalJS(`
        document.getElementById('btn-open-custom').click();
        const gateVisible = !document.getElementById('parental-gate-modal').classList.contains('hidden');
        const qText = document.getElementById('parental-gate-question').textContent;
        const m = qText.match(/(\\d+)\\s*\\+\\s*(\\d+)/);
        const ans = Number(m[1]) + Number(m[2]);

        // 先點錯一次確認不會解鎖
        const choices = [...document.querySelectorAll('#parental-gate-choices button')];
        const wrongBtn = choices.find(b => Number(b.dataset.gateVal) !== ans);
        wrongBtn.click();
        const stillLocked = !document.getElementById('parental-gate-modal').classList.contains('hidden');

        // 點正確答案進入 setup
        const rightBtn = choices.find(b => Number(b.dataset.gateVal) === ans);
        rightBtn.click();
        const inSetup = !document.getElementById('view-setup').classList.contains('hidden');

        // 設定題數挑戰 = 2 題，關閉預習，走完 3 步驟並開玩
        document.getElementById('card-mode-challenge').click();
        const cntInput = document.getElementById('challenge-count-input');
        cntInput.value = '2';
        cntInput.dispatchEvent(new Event('input', { bubbles: true }));
        document.getElementById('btn-step1-next').click();
        // 選 1對2（確保有多個選項可測答錯）
        const diffBtns = [...document.querySelectorAll('#difficulty-cards button')];
        if (diffBtns[1]) diffBtns[1].click();
        document.getElementById('btn-step2-next').click();

        // 關閉預習以便直接進 game 測 2 題完整結算
        if (document.getElementById('preview-toggle-badge').textContent.trim() === '開') {
          document.getElementById('btn-toggle-preview').click();
        }
        document.getElementById('btn-start-game').click();
        const inGame = !document.getElementById('view-game').classList.contains('hidden');
        return { gateVisible, stillLocked, inSetup, inGame };
      `);
      assert(res.gateVisible && res.stillLocked && res.inSetup && res.inGame,
        `Parental Gate / Custom Setup failed: ${JSON.stringify(res)}`);
    });

    // -----------------------------------------------------------------------
    // T06: 完整 2 題挑戰結算 → 成績單 → 成績單開啟圖鑑 → 錯題重考 → 回首頁
    // -----------------------------------------------------------------------
    await runTest('T06_ChallengeResultAndRetry', async () => {
      // 第 1 題故意答錯一次，關閉介紹卡後答對並進入第 2 題
      await evalJS(`
        const tapCard = el => {
          const r = el.getBoundingClientRect();
          const cx = r.left + r.width / 2;
          const cy = r.top + r.height / 2;
          el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
          window.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
        };
        const lc = document.querySelector('#left-column [id^="left-card-"]');
        const lid = lc.id.replace('left-card-', '');
        const wrongR = [...document.querySelectorAll('#right-column [id^="right-card-"]')].find(r => r.id.replace('right-card-', '') !== lid);
        tapCard(lc);
        tapCard(wrongR);
      `);
      await sleep(480);
      await evalJS(`
        const tapCard = el => {
          const r = el.getBoundingClientRect();
          const cx = r.left + r.width / 2;
          const cy = r.top + r.height / 2;
          el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
          window.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
        };
        document.getElementById('btn-wrong-card-close').click();
        const ids = [...document.querySelectorAll('#left-column [id^="left-card-"]')].map(c => c.id.replace('left-card-', ''));
        for (const id of ids) {
          tapCard(document.getElementById('left-card-' + id));
          tapCard(document.getElementById('right-card-' + id));
        }
        document.getElementById('btn-next-round').click();
      `);
      await sleep(450);

      // 第 2 題直接答對並進成績單
      const resultCheck = await evalJS(`
        const tapCard = el => {
          const r = el.getBoundingClientRect();
          const cx = r.left + r.width / 2;
          const cy = r.top + r.height / 2;
          el.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
          window.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 1, isPrimary: true }));
        };
        const ids = [...document.querySelectorAll('#left-column [id^="left-card-"]')].map(c => c.id.replace('left-card-', ''));
        for (const id of ids) {
          tapCard(document.getElementById('left-card-' + id));
          tapCard(document.getElementById('right-card-' + id));
        }
        document.getElementById('btn-next-round').click();
        const inResult = !document.getElementById('view-result').classList.contains('hidden');
        const scoreText = document.getElementById('result-score').textContent.trim();
        const rankText = document.getElementById('result-rank-badge').textContent.trim();
        const retryVisible = !document.getElementById('btn-retry-wrong').classList.contains('hidden');
        const wrongCardsCount = document.getElementById('wrong-review-grid').children.length;

        // 成績單頁開啟並關閉圖鑑
        document.getElementById('btn-open-dex').click();
        const dexOpenedOnResult = !document.getElementById('dex-modal').classList.contains('hidden');
        document.getElementById('btn-close-dex').click();
        const dexClosedOnResult = document.getElementById('dex-modal').classList.contains('hidden');

        // 測試錯題重考
        document.getElementById('btn-retry-wrong').click();
        const retryStarted = !document.getElementById('view-game').classList.contains('hidden');

        // 返回首頁
        document.getElementById('btn-back-setup').click();
        if (!document.getElementById('view-setup').classList.contains('hidden')) {
          document.getElementById('btn-setup-home').click();
        }
        const backHome = !document.getElementById('view-home').classList.contains('hidden');
        return {
          inResult, scoreText, rankText, retryVisible, wrongCardsCount,
          dexOpenedOnResult, dexClosedOnResult, retryStarted, backHome
        };
      `);
      assert(resultCheck.inResult, 'Should transition to result screen after last question');
      assert(resultCheck.retryVisible && resultCheck.wrongCardsCount >= 1,
        `Wrong review/retry should appear: ${JSON.stringify(resultCheck)}`);
      assert(resultCheck.dexOpenedOnResult && resultCheck.dexClosedOnResult,
        'Pokédex should open and close cleanly from result screen');
      assert(resultCheck.retryStarted && resultCheck.backHome,
        `Retry wrong / return home failed: ${JSON.stringify(resultCheck)}`);
    });

    assert(pageErrors.length === 0, `Uncaught page errors detected: ${pageErrors.join(' | ')}`);
    assert(consoleErrors.length === 0, `Console errors detected: ${consoleErrors.join(' | ')}`);

    console.log('========================================================');
    console.log(`E2E Suite Passed: ${results.length}/${results.length} tests, 0 page errors, 0 console errors.`);
  } finally {
    try { ws?.close(); } catch {}
    try { chrome.kill('SIGKILL'); } catch {}
  }
}

runSuite().catch(err => {
  console.error('[FAIL]', err.message || err);
  process.exit(1);
});
