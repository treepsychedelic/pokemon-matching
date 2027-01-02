#!/usr/bin/env node
/**
 * 寶可夢國字連連看 — DEV 實驗版（dev.html）自動化驗證腳本
 *
 * 驗證 dev flavor 規格：
 * 1. 直接進入首頁（不顯示訓練家選擇頁、不顯示個人檔案鈕、顯示 DEV 實驗版徽章）
 * 2. 包含實驗功能區（#experimental-lab-section）與 11 種實驗模式
 * 3. 不鎖難度：4 關皆為解鎖狀態，可直接開啟最高難度傳說關卡
 * 4. 圖鑑全解鎖：506 隻皆為彩圖＋國字注音（無黑影），搜尋名字直接命中
 * 5. 無個人紀錄：不寫入 Cookie 與 localStorage，且 0 page/console errors
 */

import { spawn } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const TARGET_HTML = process.argv[2] ? path.resolve(process.argv[2]) : path.join(ROOT, 'dev.html');
const FILE_URL = `file://${TARGET_HTML}`;
const CHROME_BIN = process.env.CHROME_BIN || 'google-chrome';
const PORT = 9340 + Math.floor(Math.random() * 300);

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

async function runDevSuite() {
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

    const res = await evalJS(`
      const homeVisible = !document.getElementById('view-home').classList.contains('hidden');
      const trainerHidden = document.getElementById('view-trainer').classList.contains('hidden');
      const profileHidden = document.getElementById('btn-open-profile').classList.contains('hidden');
      const ballCounterHidden = document.getElementById('btn-ball-counter').classList.contains('hidden');
      const devBadgeVisible = !document.getElementById('dev-flavor-badge').classList.contains('hidden');
      const caughtBadge = document.getElementById('caught-badge').textContent.trim();

      // 實驗功能區存在且有模式卡片
      const labSectionVisible = !!document.getElementById('experimental-lab-section');
      const labModeCount = document.querySelectorAll('#lab-modes-grid button').length;

      // 所有 4 個快速難度皆解鎖
      const lockedFlags = [...document.querySelectorAll('#quick-tier-grid button')].map(b => b.dataset.tierLocked);

      // 圖鑑全解鎖（無黑影、搜尋名字直接命中）
      document.getElementById('btn-open-dex').click();
      const lockedDexCards = document.querySelectorAll('#dex-grid button[data-dex-locked="1"]').length;
      const unlockedDexCards = document.querySelectorAll('#dex-grid button[data-dex-speak]').length;
      const searchInput = document.getElementById('dex-search');
      searchInput.value = '皮卡丘';
      searchInput.dispatchEvent(new Event('input', { bubbles: true }));
      const pikaFound = document.querySelectorAll('#dex-grid button[data-dex-speak="皮卡丘"]').length;
      searchInput.value = '';
      searchInput.dispatchEvent(new Event('input', { bubbles: true }));
      document.getElementById('btn-close-dex').click();

      // 驗證實驗模式「🎯 寶可夢GO投球」可正常開啟、餵莓果、切大師球並投球
      document.querySelector('#lab-modes-grid button[data-lab-mode="pogo_catch"]')?.click();
      const enteredPogo = !document.getElementById('view-battle-lab').classList.contains('hidden');
      const hasPogoCanvas = !!document.getElementById('pogo-canvas');
      document.getElementById('btn-pogo-berry')?.click();
      document.querySelector('[data-pogo-ball="masterball"]')?.click();
      document.getElementById('btn-pogo-tap-throw')?.click();
      document.getElementById('btn-lab-exit')?.click();

      return {
        homeVisible, trainerHidden, profileHidden, ballCounterHidden, devBadgeVisible, caughtBadge,
        labSectionVisible, labModeCount, lockedFlags,
        lockedDexCards, unlockedDexCards, pikaFound,
        enteredPogo, hasPogoCanvas
      };
    `);

    await sleep(340);

    const res2 = await evalJS(`
      // 驗證保留的「🌿 草叢投球捕獲」亦可正常開啟與互動
      document.querySelector('#lab-modes-grid button[data-lab-mode="safari_catch"]')?.click();
      const enteredSafari = !document.getElementById('view-battle-lab').classList.contains('hidden');
      const safariBushes = document.querySelectorAll('[data-safari-bush]').length;
      document.querySelector('[data-safari-bush="0"]')?.click();
      const hasCatchRing = !!document.getElementById('safari-catch-ring');
      document.querySelector('[data-safari-ball="masterball"]')?.click();
      document.getElementById('btn-safari-throw')?.click();
      document.getElementById('btn-lab-exit')?.click();
      return { enteredSafari, safariBushes, hasCatchRing };
    `);

    await sleep(340);

    const res3 = await evalJS(`
      // 直接點擊傳說第 4 關（不鎖難度）可進入預習或遊戲
      document.querySelectorAll('#quick-tier-grid button')[3].click();
      const enteredLegend = !document.getElementById('view-preview').classList.contains('hidden')
        || !document.getElementById('view-game').classList.contains('hidden');

      // 確認不寫入任何訓練家紀錄
      const lsKeys = Object.keys(localStorage).filter(k => k.startsWith('pm_'));
      const hasTrainerCookie = (document.cookie || '').includes('pm_trainers_index');
      return { enteredLegend, lsKeys, hasTrainerCookie };
    `);

    assert(res.homeVisible && res.trainerHidden && res.profileHidden && res.ballCounterHidden && res.devBadgeVisible,
      `Dev boot/header state failed: ${JSON.stringify(res)}`);
    assert(res.caughtBadge === '506/506', `Expected caughtBadge 506/506, got ${res.caughtBadge}`);
    assert(res.labSectionVisible && res.labModeCount >= 13, `Expected >=13 experimental lab modes in dev flavor: ${JSON.stringify(res)}`);
    assert(res.enteredPogo && res.hasPogoCanvas, `Pokémon GO Canvas mode check failed: ${JSON.stringify(res)}`);
    assert(res2.enteredSafari && res2.safariBushes === 3 && res2.hasCatchRing,
      `Safari Catch Proposal 1 lab check failed: ${JSON.stringify(res2)}`);
    assert(JSON.stringify(res.lockedFlags) === JSON.stringify(['0', '0', '0', '0']),
      `All 4 tiers should be unlocked in dev flavor, got ${JSON.stringify(res.lockedFlags)}`);
    assert(res.lockedDexCards === 0 && res.unlockedDexCards === 40 && res.pikaFound === 1,
      `Dev Pokédex should be fully unlocked: ${JSON.stringify(res)}`);
    assert(res3.enteredLegend, 'Should be able to enter Tier 4 legendary stage directly in dev flavor');
    assert(res3.lsKeys.length === 0 && !res3.hasTrainerCookie,
      `Dev flavor must not write persistence data: ls=${res3.lsKeys}, cookie=${res3.hasTrainerCookie}`);
    assert(pageErrors.length === 0, `Uncaught page errors: ${pageErrors.join(' | ')}`);
    assert(consoleErrors.length === 0, `Console errors: ${consoleErrors.join(' | ')}`);

    console.log('[PASS] DEV_Flavor_FullUnlockAndLabCheck (all assertions passed, 0 errors)');
  } finally {
    try { ws?.close(); } catch {}
    try { chrome.kill('SIGKILL'); } catch {}
  }
}

runDevSuite().catch(err => {
  console.error('[FAIL]', err.message || err);
  process.exit(1);
});
