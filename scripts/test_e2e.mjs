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
    // T00: 訓練家選擇頁啟動、建立訓練家（御三家＋歷代訓練家頭像）、個人檔案與切換
    // -----------------------------------------------------------------------
    await runTest('T00_TrainerSelectCreateAndProfile', async () => {
      const info = await evalJS(`
        // 啟動優先進入訓練家選擇頁，隱藏頂部 header
        const trainerVisible = !document.getElementById('view-trainer').classList.contains('hidden');
        const headerHidden = document.getElementById('app-header').classList.contains('hidden');
        const starterCount = document.querySelectorAll('#trainer-avatar-grid button[data-pick-type="pokemon"]').length;

        // 切換歷代訓練家頭像分頁
        document.getElementById('btn-avatar-tab-trainer').click();
        const classicCount = document.querySelectorAll('#trainer-avatar-grid button[data-pick-type="trainer"]').length;
        document.getElementById('btn-avatar-tab-pokemon').click();

        // 空名字不可建立
        document.getElementById('btn-confirm-create-trainer').click();
        const emptyErrShown = document.getElementById('trainer-name-error').textContent.includes('名字');

        // 建立第一位訓練家「小智」
        document.getElementById('trainer-name-input').value = '小智';
        document.getElementById('btn-confirm-create-trainer').click();

        const enteredHome = !document.getElementById('view-home').classList.contains('hidden');
        const headerVisible = !document.getElementById('app-header').classList.contains('hidden');
        const headerName = document.getElementById('header-trainer-name').textContent.trim();
        const hasPokeballSvg = !!document.querySelector('#btn-ball-counter svg');

        // 開啟個人檔案並切換訓練家
        document.getElementById('btn-open-profile').click();
        const profileOpened = !document.getElementById('trainer-profile-modal').classList.contains('hidden');
        const profileBodyLocked = document.body.style.overflow === 'hidden';
        document.getElementById('btn-switch-trainer').click();
        const backToTrainer = !document.getElementById('view-trainer').classList.contains('hidden');
        const listedTrainers = document.querySelectorAll('#trainer-cards-grid button[data-select-trainer]').length;

        // 建立第二位訓練家「小霞」（選歷代訓練家頭像）
        document.getElementById('btn-show-create-trainer').click();
        document.getElementById('btn-avatar-tab-trainer').click();
        document.querySelector('#trainer-avatar-grid button[data-pick-id="may"]')?.click();
        document.getElementById('trainer-name-input').value = '小霞';
        document.getElementById('btn-confirm-create-trainer').click();
        const secondName = document.getElementById('header-trainer-name').textContent.trim();

        // 切回第一位訓練家「小智」繼續後續測試
        document.getElementById('btn-open-profile').click();
        document.getElementById('btn-switch-trainer').click();
        const cards = [...document.querySelectorAll('#trainer-cards-grid button[data-select-trainer]')];
        cards[0].click();
        const switchedBackName = document.getElementById('header-trainer-name').textContent.trim();

        return {
          trainerVisible, headerHidden, starterCount, classicCount, emptyErrShown,
          enteredHome, headerVisible, headerName, hasPokeballSvg,
          profileOpened, profileBodyLocked, backToTrainer, listedTrainers,
          secondName, switchedBackName
        };
      `);
      assert(info.trainerVisible && info.headerHidden, `Should boot on trainer view with header hidden: ${JSON.stringify(info)}`);
      assert(info.starterCount === 12, `Expected 12 starter avatars, got ${info.starterCount}`);
      assert(info.classicCount === 12, `Expected 12 classic trainer avatars, got ${info.classicCount}`);
      assert(info.emptyErrShown, 'Empty trainer name should show validation message');
      assert(info.enteredHome && info.headerVisible && info.headerName === '小智' && info.hasPokeballSvg,
        `Entering home after create failed: ${JSON.stringify(info)}`);
      assert(info.profileOpened && info.profileBodyLocked && info.backToTrainer && info.listedTrainers === 1,
        `Profile / switch trainer failed: ${JSON.stringify(info)}`);
      assert(info.secondName === '小霞' && info.switchedBackName === '小智',
        `Multi-trainer switch failed: ${JSON.stringify(info)}`);
    });

    // -----------------------------------------------------------------------
    // T01: 首頁與五大地區切換（關都/城都/豐緣/帕底亞/全部）＋ 正式版絕不含實驗功能區
    // -----------------------------------------------------------------------
    await runTest('T01_HomeAndRegions', async () => {
      const info = await evalJS(`
        const homeVisible = !document.getElementById('view-home').classList.contains('hidden');
        const hasExperimentalSection = !!document.getElementById('experimental-lab-section');
        const regionBtns = [...document.querySelectorAll('#region-tabs button')];
        const tierCounts = [];
        for (const b of regionBtns) {
          b.click();
          tierCounts.push(document.querySelectorAll('#quick-tier-grid button').length);
        }
        regionBtns[0].click();
        return { homeVisible, hasExperimentalSection, regionCount: regionBtns.length, tierCounts };
      `);
      assert(info.homeVisible, 'Home view should be visible');
      assert(!info.hasExperimentalSection, 'Main prod flavor (index.html) must NOT contain #experimental-lab-section');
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
    // T03: 上方圖鑑彈窗（分批渲染防異常、未收服黑影隱藏名字、搜尋防劇透、捲軸鎖定）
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

        // 尚未答對前，卡片皆為黑影且隱藏名字（顯示 ？？？，不可出現妙蛙種子）
        const firstCard = grid.firstElementChild;
        const firstIsLocked = firstCard?.dataset.dexLocked === '1';
        const firstHidesName = firstCard?.textContent.includes('？？？') && !firstCard?.textContent.includes('妙蛙種子');
        const firstImgSilhouette = (firstCard?.querySelector('img')?.style.filter || '').includes('brightness(0)');
        firstCard?.click(); // 點擊未收服黑影不可報錯

        // 載入第二批
        btnLoadMore.click();
        const afterLoadMoreCards = grid.children.length;

        // 切換地區（帕底亞）與字數（3字）
        document.querySelector('.dex-region-btn[data-dex-region="paldea"]').click();
        const paldeaInitial = grid.children.length;
        document.querySelector('.dex-filter-btn[data-dex-len="3"]').click();
        const paldea3Initial = grid.children.length;

        // 切回全部與全部字數並測試搜尋防劇透（搜未收服名字不命中，搜編號 #025 可找到黑影）
        document.querySelector('.dex-region-btn[data-dex-region="all"]').click();
        document.querySelector('.dex-filter-btn[data-dex-len="all"]').click();
        const searchInput = document.getElementById('dex-search');
        searchInput.value = '皮卡丘';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
        const uncaughtNameSearchMatches = grid.querySelectorAll('button').length;

        searchInput.value = '#025';
        searchInput.dispatchEvent(new Event('input', { bubbles: true }));
        const codeSearchMatches = grid.querySelectorAll('button[data-dex-locked="1"]').length;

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
          firstIsLocked, firstHidesName, firstImgSilhouette,
          afterLoadMoreCards, paldeaInitial, paldea3Initial,
          uncaughtNameSearchMatches, codeSearchMatches,
          xssInjected, emptyMsg, closed, bodyUnlockedOnClose
        };
      `);
      assert(res.opened && res.bodyLockedOnOpen, 'Pokédex should open and lock body scroll');
      assert(res.initialCards === 40 && res.loadMoreVisible, `Expected 40 initial cards, got ${res.initialCards}`);
      assert(res.firstIsLocked && res.firstHidesName && res.firstImgSilhouette,
        `Uncaught Pokédex card must render silhouette and hide name: ${JSON.stringify(res)}`);
      assert(res.afterLoadMoreCards === 80, `Expected 80 cards after load-more, got ${res.afterLoadMoreCards}`);
      assert(res.paldeaInitial === 40 && res.paldea3Initial > 0 && res.paldea3Initial <= 40, 'Region/len filters failed');
      assert(res.uncaughtNameSearchMatches === 0, 'Searching uncaught Pokémon by Chinese name must not reveal it');
      assert(res.codeSearchMatches === 1, 'Searching uncaught Pokémon by #025 should find silhouette card');
      assert(!res.xssInjected && res.emptyMsg, 'Search empty state must safely escape HTML');
      assert(res.closed && res.bodyUnlockedOnClose, 'Closing Pokédex must hide modal and unlock body scroll');
    });

    // -----------------------------------------------------------------------
    // T04: 依序難度鎖定 → 通關第 1 關解鎖第 2 關 → 閃卡預習 → 全螢幕配對 → 答錯介紹卡
    // -----------------------------------------------------------------------
    await runTest('T04_QuickPlayPreviewAndGame', async () => {
      // 1. 新訓練家只有第 1 關解鎖，第 2~4 關鎖定；點擊傳說第 4 關不可進入遊戲
      const lockCheck = await evalJS(`
        const tiers = [...document.querySelectorAll('#quick-tier-grid button')];
        const lockedFlags = tiers.map(b => b.dataset.tierLocked);
        tiers[3].click(); // 嘗試跳級點傳說關卡
        const stayedHome = !document.getElementById('view-home').classList.contains('hidden');
        return { lockedFlags, stayedHome };
      `);
      assert(
        JSON.stringify(lockCheck.lockedFlags) === JSON.stringify(['0', '1', '1', '1']) && lockCheck.stayedHome,
        `Initial tier lock failed: ${JSON.stringify(lockCheck)}`
      );

      // 2. 通關第 1 關（先關閉預習快速完賽 10 題）以解鎖第 2 關
      await evalJS(`
        if (document.getElementById('preview-toggle-badge').textContent.trim() === '開') {
          document.getElementById('btn-toggle-preview').click();
        }
        document.querySelectorAll('#quick-tier-grid button')[0].click();
      `);
      await sleep(250);

      for (let q = 0; q < 10; q++) {
        await evalJS(`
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
        `);
        await sleep(360);
      }

      const unlockCheck = await evalJS(`
        const inResult = !document.getElementById('view-result').classList.contains('hidden');
        const bannerText = document.getElementById('tier-unlock-banner').textContent;
        const bannerVisible = !document.getElementById('tier-unlock-banner').classList.contains('hidden');
        document.getElementById('btn-result-home').click();
        const flagsAfterClear = [...document.querySelectorAll('#quick-tier-grid button')].map(b => b.dataset.tierLocked);
        // 切回預習開，準備測試第 2 關預習與答錯介紹卡
        if (document.getElementById('preview-toggle-badge').textContent.trim() === '關') {
          document.getElementById('btn-toggle-preview').click();
        }
        return { inResult, bannerVisible, bannerText, flagsAfterClear };
      `);
      assert(unlockCheck.inResult && unlockCheck.bannerVisible && unlockCheck.bannerText.includes('解鎖下一關'),
        `Tier unlock banner failed: ${JSON.stringify(unlockCheck)}`);
      assert(JSON.stringify(unlockCheck.flagsAfterClear) === JSON.stringify(['0', '0', '1', '1']),
        `Expected Tier 0 & 1 unlocked after clearing Tier 0, got ${JSON.stringify(unlockCheck.flagsAfterClear)}`);

      // 3. 進入剛解鎖的第 2 關（至少 2 個選項，方便測閃卡預習與答錯彈窗）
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

      await sleep(320);
      await evalJS(`document.getElementById('btn-preview-skip').click();`);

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

      await sleep(500);

      const wrongModalCheck = await evalJS(`
        const modal = document.getElementById('wrong-card-modal');
        const visible = !modal.classList.contains('hidden') && getComputedStyle(modal).display === 'flex';
        const modalText = modal.textContent;
        const hasSpeechBubble = !!document.getElementById('wrong-card-speech');
        const hasImg = !!document.getElementById('wrong-card-img').getAttribute('src');
        const hasZhuyin = document.getElementById('wrong-card-word').querySelectorAll('.char-unit').length > 0;
        document.getElementById('btn-wrong-card-speak').click();
        document.getElementById('btn-wrong-card-close').click();
        const closed = modal.classList.contains('hidden');
        return { visible, modalText, hasSpeechBubble, hasImg, hasZhuyin, closed };
      `);
      const targetName = await evalJS(`return document.querySelector('#left-card-' + ${JSON.stringify(wrongTrigger.leftId)} + ' img')?.getAttribute('alt') || '';`);
      assert(wrongModalCheck.visible, 'Wrong-option intro modal should open after wrong match');
      assert(!wrongModalCheck.hasSpeechBubble, 'Wrong-option modal should NOT render a speech text bubble');
      assert(targetName && !wrongModalCheck.modalText.includes(targetName),
        `Wrong-option modal must NOT leak target answer "${targetName}" in text: ${wrongModalCheck.modalText}`);
      assert(wrongModalCheck.hasImg && wrongModalCheck.hasZhuyin, 'Wrong modal should render image and Zhuyin');
      assert(wrongModalCheck.closed, 'Wrong modal should close on click');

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

        // 驗證圖鑑三種狀態：目前無捕獲機制，已捕獲應為 0 且使用寶貝球 SVG 圖示（非紅點）；見過／答對者為「👀 看過未捕獲」（淡色＋？？？隱藏名字）
        document.getElementById('btn-open-dex').click();
        const dexSummaryEl = document.getElementById('dex-summary');
        const dexSummaryText = dexSummaryEl.textContent;
        const summaryHasPokeballSvg = !!dexSummaryEl.querySelector('svg') && !dexSummaryText.includes('🔴');
        const caughtBtn = document.querySelector('.dex-status-btn[data-dex-status-filter="caught"]');
        const caughtBtnHasPokeballSvg = !!caughtBtn?.querySelector('svg') && !(caughtBtn?.textContent || '').includes('🔴');
        document.querySelector('.dex-status-btn[data-dex-status-filter="seen"]').click();
        const seenCards = [...document.querySelectorAll('#dex-grid button[data-dex-status="seen"]')];
        const seenCardOk = seenCards.length >= 1
          && seenCards[0].textContent.includes('？？？')
          && !(seenCards[0].querySelector('img')?.style.filter || '').includes('brightness(0)');
        if (seenCards[0]) seenCards[0].click(); // 點擊看過未捕獲卡片不可報錯
        caughtBtn.click();
        const caughtCardsCount = document.querySelectorAll('#dex-grid button[data-dex-status="caught"]').length;
        document.querySelector('.dex-status-btn[data-dex-status-filter="all"]').click();
        document.getElementById('btn-close-dex').click();

        return { clearVisible, backHome, bodyUnlocked, dexSummaryText, summaryHasPokeballSvg, caughtBtnHasPokeballSvg, seenCardOk, caughtCardsCount };
      `);
      assert(clearAndExit.clearVisible, 'Round clear bar should show after matching all pairs');
      assert(clearAndExit.backHome && clearAndExit.bodyUnlocked, 'Exiting quick game should return to home and unlock scroll');
      assert(clearAndExit.dexSummaryText.includes('已捕獲') && clearAndExit.dexSummaryText.includes('看過未捕獲') && clearAndExit.dexSummaryText.includes('從沒看過'),
        `Pokédex summary should show all 3 states: ${clearAndExit.dexSummaryText}`);
      assert(clearAndExit.summaryHasPokeballSvg && clearAndExit.caughtBtnHasPokeballSvg,
        `Caught badge/filter must use Pokéball SVG icon instead of red dot: ${JSON.stringify(clearAndExit)}`);
      assert(clearAndExit.seenCardOk && clearAndExit.caughtCardsCount === 0,
        `Pokédex should show seen-not-caught (hidden name) and 0 caught until catching exists: ${JSON.stringify(clearAndExit)}`);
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

        const choices = [...document.querySelectorAll('#parental-gate-choices button')];
        const wrongBtn = choices.find(b => Number(b.dataset.gateVal) !== ans);
        wrongBtn.click();
        const stillLocked = !document.getElementById('parental-gate-modal').classList.contains('hidden');

        const rightBtn = choices.find(b => Number(b.dataset.gateVal) === ans);
        rightBtn.click();
        const inSetup = !document.getElementById('view-setup').classList.contains('hidden');

        document.getElementById('card-mode-challenge').click();
        const cntInput = document.getElementById('challenge-count-input');
        cntInput.value = '2';
        cntInput.dispatchEvent(new Event('input', { bubbles: true }));
        document.getElementById('btn-step1-next').click();
        const diffBtns = [...document.querySelectorAll('#difficulty-cards button')];
        if (diffBtns[1]) diffBtns[1].click();
        document.getElementById('btn-step2-next').click();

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
    // T06: 完整 2 題挑戰結算 → 訓練家精靈球＋錯字統計＋圖鑑點亮 → 錯題重考 → 回首頁
    // -----------------------------------------------------------------------
    await runTest('T06_ChallengeResultAndRetry', async () => {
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
        const ballCountText = document.getElementById('star-count').textContent.trim();
        const retryVisible = !document.getElementById('btn-retry-wrong').classList.contains('hidden');
        const wrongCardsCount = document.getElementById('wrong-review-grid').children.length;

        // 檢查訓練家檔案已記錄 5 顆精靈球（T04 第1關滿分大師球含以下4種各1顆＝4顆 ＋ 本輪精靈球1顆＝5顆）與最常搞錯的國字
        document.getElementById('btn-open-profile').click();
        const profileText = document.getElementById('profile-body').textContent;
        const profileHasBallAndWrong = profileText.includes('共 5 顆') && profileText.includes('錯 ');
        document.getElementById('btn-close-profile').click();

        // 成績單頁開啟圖鑑，確認可正常開關
        document.getElementById('btn-open-dex').click();
        const dexOpenedOnResult = !document.getElementById('dex-modal').classList.contains('hidden');
        document.getElementById('btn-close-dex').click();
        const dexClosedOnResult = document.getElementById('dex-modal').classList.contains('hidden');

        // 開始錯誤重考（共 1 題）
        document.getElementById('btn-retry-wrong').click();
        const retryStarted = !document.getElementById('view-game').classList.contains('hidden');
        return {
          inResult, ballCountText, retryVisible, wrongCardsCount,
          profileHasBallAndWrong, dexOpenedOnResult, dexClosedOnResult,
          retryStarted
        };
      `);
      assert(resultCheck.inResult, 'Should transition to result screen after last question');
      assert(resultCheck.ballCountText === '5', `Expected 5 collected Pokéballs (4 cumulative from Tier-1 Master + 1 from Tier-1 Pokéball), got ${resultCheck.ballCountText}`);
      assert(resultCheck.profileHasBallAndWrong, `Profile should record 5 balls and wrong chars: ${JSON.stringify(resultCheck)}`);
      assert(resultCheck.retryVisible && resultCheck.wrongCardsCount >= 1,
        `Wrong review/retry should appear: ${JSON.stringify(resultCheck)}`);
      assert(resultCheck.dexOpenedOnResult && resultCheck.dexClosedOnResult,
        'Pokédex should open and close cleanly from result screen');
      assert(resultCheck.retryStarted, 'Retry wrong should start game');

      // 完成全部錯題重考，驗證：不評分、給予鼓勵、贈送 1 顆紀念球（5 -> 6）
      await sleep(350);
      const retryFinishCheck = await evalJS(`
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

        const inResultAgain = !document.getElementById('view-result').classList.contains('hidden');
        const scoreHidden = document.getElementById('result-score-wrap').classList.contains('hidden');
        const tiersHidden = document.getElementById('result-tiers-grid').classList.contains('hidden');
        const retryHeadlineVisible = !document.getElementById('result-retry-headline').classList.contains('hidden');
        const rewardText = document.getElementById('result-reward-pill').textContent;
        const ballCountAfterRetry = document.getElementById('star-count').textContent.trim();

        // 檢查個人檔案已有紀念球且總計 6 顆
        document.getElementById('btn-open-profile').click();
        const profileAfterRetry = document.getElementById('profile-body').textContent;
        const hasPremierInProfile = profileAfterRetry.includes('共 6 顆') && profileAfterRetry.includes('紀念球');
        document.getElementById('btn-close-profile').click();

        // 回到首頁並切換至第二位訓練家「小霞」，驗證兩位訓練家進度獨立並測試刪除訓練家
        document.getElementById('btn-result-home').click();
        const backHome = !document.getElementById('view-home').classList.contains('hidden');
        document.getElementById('btn-open-profile').click();
        document.getElementById('btn-switch-trainer').click();
        const secondTrainerCard = document.querySelectorAll('#trainer-cards-grid button[data-select-trainer]')[1];
        secondTrainerCard.click();
        const secondTrainerTierFlags = [...document.querySelectorAll('#quick-tier-grid button')].map(b => b.dataset.tierLocked);

        // 測試透過個人檔案＋家長鎖刪除第二位訓練家「小霞」
        document.getElementById('btn-open-profile').click();
        document.getElementById('btn-delete-trainer').click();
        const deleteGateOpened = !document.getElementById('parental-gate-modal').classList.contains('hidden');
        const qText = document.getElementById('parental-gate-question').textContent;
        const m = qText.match(/(\\d+)\\s*\\+\\s*(\\d+)/);
        const ans = Number(m[1]) + Number(m[2]);
        const rightBtn = [...document.querySelectorAll('#parental-gate-choices button')].find(b => Number(b.dataset.gateVal) === ans);
        rightBtn.click();
        const returnedToTrainerAfterDelete = !document.getElementById('view-trainer').classList.contains('hidden');
        const remainingTrainers = document.querySelectorAll('#trainer-cards-grid button[data-select-trainer]').length;

        return {
          inResultAgain, scoreHidden, tiersHidden, retryHeadlineVisible,
          rewardText, ballCountAfterRetry, hasPremierInProfile,
          backHome, secondTrainerTierFlags,
          deleteGateOpened, returnedToTrainerAfterDelete, remainingTrainers
        };
      `);
      assert(retryFinishCheck.inResultAgain && retryFinishCheck.scoreHidden && retryFinishCheck.tiersHidden && retryFinishCheck.retryHeadlineVisible,
        `Retry finish should hide numeric score/tiers and show encouragement: ${JSON.stringify(retryFinishCheck)}`);
      assert(retryFinishCheck.rewardText.includes('紀念球') && retryFinishCheck.ballCountAfterRetry === '6' && retryFinishCheck.hasPremierInProfile,
        `Retry finish should award 1 Premier Ball (5 -> 6): ${JSON.stringify(retryFinishCheck)}`);
      assert(retryFinishCheck.backHome, 'Should return to home cleanly');
      assert(JSON.stringify(retryFinishCheck.secondTrainerTierFlags) === JSON.stringify(['0', '1', '1', '1']),
        `Second trainer should still have Tier 1..3 locked independently, got ${JSON.stringify(retryFinishCheck.secondTrainerTierFlags)}`);
      assert(retryFinishCheck.deleteGateOpened && retryFinishCheck.returnedToTrainerAfterDelete && retryFinishCheck.remainingTrainers === 1,
        `Delete trainer via Parental Gate failed: ${JSON.stringify(retryFinishCheck)}`);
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
