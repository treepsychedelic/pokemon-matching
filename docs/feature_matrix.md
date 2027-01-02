# 寶可夢國字連連看 — 核心功能路線表（Feature & Route Matrix）

> **維護規範**：本表涵蓋**正式版（`prod` → `index.html`）**所有核心功能。
> 每次新增、修改或刪除**非實驗性功能**時，**必須同步檢查並更新**：
> 1. 本功能路線表（`docs/feature_matrix.md`）
> 2. TLA+ 正式規格模型（`spec/PokemonMatching.tla` / `spec/PokemonMatching.cfg`）
> 3. 自動化 E2E 測試（`scripts/test_e2e.mjs` 與 `scripts/test_e2e_dev.mjs`）
> 4. 發布前執行 `bash scripts/verify_release.sh` 全數通過後才能推送上線。

---

## 0. 發行版本（Flavors）對照

| Flavor | 產出檔案與線上網址 | 實驗功能區 | 訓練家 ID 與個人紀錄 | 難度逐級解鎖 | 506 圖鑑 |
|---|---|---|---|---|---|
| **`prod`（主要正式版）** | `index.html`（`/`） | ❌ 無（已移除） | ✅ 有（Cookie＋localStorage、重整優先選擇頁） | ✅ 有（每地區滿 80 分／高級球以上逐級解鎖） | ✅ 三狀態區分（未捕獲前不標記已捕獲） |
| **`dev`（實驗開發版）** | `dev.html`（`/dev.html`） | ✅ 有（12 種實驗捕獲與戰鬥模式） | ❌ 無（直接進首頁、不寫入任何紀錄） | ❌ 不鎖（4 關全解鎖） | ✅ 506 隻全部彩圖解鎖 |

---

## 1. 核心畫面與狀態定義（Screens & Overlays）

| ID | 畫面 / 彈窗 | DOM 選擇器 | 全螢幕模式 | 可開啟的彈窗 | 說明 |
|---|---|---|---|---|---|
| `trainer` | 訓練家選擇與新增頁（啟動預設頁） | `#view-trainer` | 否（隱藏 `#app-header`） | `parental`（刪除訓練家時） | 重新整理網站時優先顯示；可選擇既有訓練家、輸入名字＋選頭像（12 隻歷代基礎御三家／12 款歷代本傳遊戲訓練家精靈圖）建立新訓練家，或經家長鎖刪除訓練家 |
| `home` | 首頁快速開玩 | `#view-home` | 否（顯示 `#app-header`） | `dex`, `profile`, `parental` | 選地區、切換預習開關、點擊四大難度直接開玩 |
| `setup` | 進階自訂精靈（3 步驟） | `#view-setup` | 否（顯示 `#app-header`） | `dex`, `profile` | 需通過家長鎖進入；自由練習 / 題數挑戰、連線數、字數、自動跳題 |
| `preview` | 考前全螢幕閃卡預習 | `#view-preview` | 是（隱藏 `#app-header`） | 無 | 逐張預習本回合寶可夢國字＋注音＋語音，支援上下張與跳過 |
| `game` | 全螢幕連連看答題舞台 | `#view-game` | 是（隱藏 `#app-header`） | `wrongCard`, `parental`（關聲音時） | 兩點點擊＋拖曳連線、答對自動跳題、答錯跳出錯誤選項寶可夢介紹卡；右上顯示已收集精靈球數 |
| `result` | 挑戰成績單與錯題複習 | `#view-result` | 否（顯示 `#app-header`） | `dex`, `profile`, `parental`（進自訂設定時） | 正式闖關贈送「分數等級與其以下所有球種」各 **1／2／3／4 顆**（套用難度關卡獎勵）；答錯重來完成後**不顯示分數**、給予鼓勵並贈送 **1 顆紀念球** |
| `dex`（彈窗） | 506 寶可夢國字圖鑑 | `#dex-modal` | 覆蓋層（鎖定 body 捲軸） | 互斥（關閉其他彈窗） | 分批渲染（40 隻/批）＋三種狀態區分與篩選：**🔒 從沒看過**（黑影＋`？？？`）、**👀 看過未捕獲**（遇見／預習／答對過，顯示淡色彩圖＋`？？？`隱藏名字直到未來收服）、**寶貝球圖示 已捕獲**（預留給未來捕獲功能，目前尚未有已捕獲狀態） |
| `profile`（彈窗） | 訓練家個人檔案 | `#trainer-profile-modal` | 覆蓋層（鎖定 body 捲軸） | 互斥（關閉其他彈窗） | 顯示 **5 種精靈球**（精靈球／超級球／高級球／大師球依分數等級與其以下球種皆獲得並套用難度 1～4 顆、紀念球錯題重來＋1 顆）、首次答對率、總答對數、最高連勝、打卡天數、各地區圖鑑三狀態進度、最常搞錯的國字與寶可夢、最熟練寶可夢、最近紀錄、「🔄 切換訓練家」與家長鎖保護的「🗑️ 刪除訓練家」 |
| `parental`（彈窗） | 家長鎖驗證 | `#parental-gate-modal` | 覆蓋層 | 互斥（關閉其他彈窗） | 簡單加法 3 選 1，保護「進階自訂設定」、「關閉聲音」與「刪除訓練家」 |
| `wrongCard`（彈窗） | 答錯寶可夢介紹閃卡 | `#wrong-card-modal` | 覆蓋層 | 互斥（關閉其他彈窗） | 答錯時顯示誤點寶可夢大圖與直式注音，**僅以語音**提示「真可惜，我不是ooo，我是xxx」（畫面不顯示正解文字，避免劇透） |

> **排除項目**：首頁 `#experimental-lab-section` 及 `#view-battle-lab`（回合制戰鬥與草叢投球捕獲實驗區）屬實驗性質，僅存在於 `dev.html`，不納入正式版發布閘門必測項目。

---

## 2. 狀態轉換與功能路線表（State Transitions）

| 編號 | 起始畫面 | 觸發操作（DOM / 事件） | 前置條件 | 目標畫面 / 彈窗 | 預期副作用與不變量 | 對應 TLA+ Action | 對應 E2E 測試 |
|---|---|---|---|---|---|---|---|
| F-00A | `trainer` | 輸入名字＋選頭像並點「建立訓練家並出發」（`#btn-confirm-create-trainer`） | 名字非空 | `home` | 建立訓練家寫入 Cookie＋localStorage，切換至 `home` 並顯示頂部訓練家膠囊與精靈球數 | `CreateOrSelectTrainer` | `T00_TrainerSelectCreateAndProfile` |
| F-00B | `trainer` | 點擊既有訓練家卡片（`[data-select-trainer]`） | 已有訓練家 | `home` | 載入該訓練家的收服圖鑑、精靈球數與答題統計並進入 `home` | `CreateOrSelectTrainer` | `T00_TrainerSelectCreateAndProfile` |
| F-00C | `home`/`setup`/`result` | 點擊上方訓練家按鈕（`#btn-open-profile`）或精靈球計數（`#btn-ball-counter`） | `hasTrainer = true` | `profile`（彈窗） | 開啟訓練家檔案、鎖定 `body` 捲軸；關閉後還原捲軸 | `OpenProfile` / `CloseProfile` | `T00_TrainerSelectCreateAndProfile` |
| F-00D | `profile`（彈窗） | 點擊「🔄 切換訓練家」（`#btn-switch-trainer`） | `modal = profile` | `trainer` | 關閉檔案彈窗並返回訓練家選擇頁，隱藏 `#app-header` | `SwitchTrainer` | `T00_TrainerSelectCreateAndProfile` |
| F-00E | `trainer` / `profile` | 點擊刪除訓練家鈕（`[data-delete-trainer]` / `#btn-delete-trainer`） | 必須通過家長鎖驗證 | `parental` → `trainer` | 通過家長驗證後永久刪除該訓練家 Cookie 與統計資料；若刪除的是目前訓練家則退回 `trainer` 畫面 | `RequestDeleteTrainer` / `SolveParentalGate` | `T06_ChallengeResultAndRetry` |
| F-01 | `home` | 點擊地區分頁（`#region-tabs button`） | 無彈窗開啟 | `home` | 切換 `activeRegion`（關都/城都/豐緣/帕底亞/全部）並更新 4 張難度代表寶可夢 | `SelectRegion` | `T01_HomeAndRegions` |
| F-02 | `home` | 點擊考前閃卡預習開關（`#btn-toggle-preview`） | 無彈窗開啟 | `home` | 切換 `previewEnabled`（開 ⇄ 關） | `TogglePreview` | `T02_GlobalToggles` |
| F-03 | `home`/`setup`/`result` | 點擊上方「注音」鈕（`#btn-toggle-zhuyin`） | 無彈窗開啟 | 原畫面 | 切換 `showZhuyin`（預設開），同步遊戲 HUD、圖鑑與答錯閃卡 | `ToggleZhuyin` | `T02_GlobalToggles` |
| F-04 | `home`/`setup`/`result`/`game` | 點擊「聲音」鈕（`#btn-toggle-sound` / `#btn-game-sound`） | 若目前聲音為開，需經家長鎖；若為關則直接開啟 | `parental` 或原畫面 | 關聲音必經 `parental` 驗證，防止幼兒誤關；開聲音直接生效 | `RequestMute` / `UnmuteSound` | `T02_GlobalToggles`, `T05_ParentalGate` |
| F-05 | `home`/`setup`/`result` | 點擊上方「📖 圖鑑」鈕（`#btn-open-dex`） | 非全螢幕畫面 | `dex`（彈窗） | 開啟圖鑑、鎖定 `body` 捲軸、首批渲染 ≤40 隻；未收服顯示黑影＋`？？？`且名字搜尋不洩漏；已收服顯示彩圖＋注音可點卡發音 | `OpenDex` / `CloseDex` | `T03_PokedexModal` |
| F-06 | `home` | 點擊已解鎖的快速難度卡（`#quick-tier-grid button[data-tier-locked="0"]`） | `tierIdx <= unlockedTier[region]` 且 `previewEnabled = true` | `preview` | 依所選地區與難度生成 10 題不重複題庫，先進入全螢幕閃卡預習（強制開注音）；點擊未解鎖關卡（`data-tier-locked="1"`）僅輕微晃動＋語音引導，不進入遊戲 | `StartQuickTier` | `T04_QuickPlayPreviewAndGame` |
| F-07 | `home` | 點擊已解鎖的快速難度卡（`#quick-tier-grid button[data-tier-locked="0"]`） | `tierIdx <= unlockedTier[region]` 且 `previewEnabled = false` | `game` | 直接進入全螢幕連連看答題（隱藏上方標題列與設定列） | `StartQuickTier` | `T04_QuickPlayPreviewAndGame` |
| F-08 | `preview` | 點擊「上一張 / 下一張 / 跳過」（`#btn-preview-prev`, `#btn-preview-next`, `#btn-preview-skip`） | `screen = preview` | `preview` 或 `game` | 翻卡朗讀名字；最後一張或跳過即進入 `game` 正式作答 | `FinishOrSkipPreview` | `T04_QuickPlayPreviewAndGame` |
| F-09 | `preview` | 點擊左上「✕」（`#btn-preview-exit`） | `screen = preview` | `home` 或 `setup` | 取消挑戰並回到入口畫面，恢復頁面捲軸 | `ExitPreview` | `T04_QuickPlayPreviewAndGame` |
| F-10 | `game` | 兩點配對正確（`leftId === rightId`） | `modal = none` | `game` | 畫出連線、標記為「看過未捕獲」（不標記已捕獲）、記錄連勝與熟練度、朗讀名字；全數配對完成觸發過關鼓勵條 | `ClearRound` | `T04_QuickPlayPreviewAndGame` |
| F-11 | `game` | 兩點配對錯誤（`leftId !== rightId`） | `modal = none` | `wrongCard`（彈窗） | 記錄錯題與最常搞錯的國字、晃動後跳出誤點寶可夢介紹閃卡，僅以語音提示「真可惜，我不是ooo，我是xxx」 | `MatchWrong` / `CloseWrongCard` | `T04_QuickPlayPreviewAndGame` |
| F-12 | `game` | 點擊「下一題 / 看成績單」（`#btn-next-round`） | `roundCleared = true` | `game` 或 `result` | 尚有題數則出下一題；最後一題完成進入 `result`，正式闖關贈送「分數等級與其以下所有球種」各 **1／2／3／4 顆**（套用難度獎勵）並於 ≥80 分（高級球以上）解鎖下一關；答錯重來全部完成則**不計分給予鼓勵＋贈送 1 顆紀念球** | `NextRound` | `T04_QuickPlayPreviewAndGame`, `T06_ChallengeResultAndRetry` |
| F-13 | `game` | 點擊左上返回鈕（`#btn-back-setup`） | `screen = game` | `home` 或 `setup` | 取消自動跳題與彈窗，回到來源畫面 | `ExitGame` | `T04_QuickPlayPreviewAndGame` |
| F-14 | `home` / `result` | 點擊「⚙️ 進階自訂設定」（`#btn-open-custom` / `#btn-result-setup`） | 無彈窗開啟 | `parental` → `setup` | 必須通過家長鎖加法驗證才能進入 3 步驟自訂精靈 | `RequestCustomSetup` / `SolveParentalGate` | `T05_ParentalGateAndCustomSetup` |
| F-15 | `setup` | 切換 3 步驟並點「開始遊戲」（`#btn-start-game`） | `screen = setup` | `preview` 或 `game` | 支援自由練習與自訂題數挑戰（1～50 題）、連線數與字數篩選 | `LaunchCustomGame` | `T05_ParentalGateAndCustomSetup` |
| F-16 | `result` | 點擊「錯題重考 / 再玩一次 / 回首頁」（`#btn-retry-wrong`, `#btn-play-again`, `#btn-result-home`） | `screen = result` | `preview` / `game` / `home` | 有錯題時可針對錯題重考，全數做完不評分、給予鼓勵並贈送 1 顆紀念球 | `RetryWrong` / `PlayAgain` / `ReturnHome` | `T06_ChallengeResultAndRetry` |

---

## 3. 核心安全不變量（Invariants）

1. **訓練家前置不變量（Trainer Required Before Play）**：重整啟動必先進入 `trainer` 畫面；未選定訓練家前不可進入 `home` / `setup` / `preview` / `game` / `result`。
2. **依序解鎖不變量（Progressive Tier Lock）**：快速開玩永遠僅允許進入 `tierIdx <= unlockedTier[region]` 的關卡；新訓練家各地區初始皆為第 1 關（`0`），需達 80 分以上（高級球以上）通關才逐級解鎖下一關，避免跳級直衝傳說難度。
3. **彈窗互斥（Modal Exclusivity）**：任一時刻最多只能有一個彈窗開啟（`dex`, `profile`, `parental`, `wrongCard` 四者互斥）。
4. **圖鑑與檔案全螢幕隔離（Header-Only Modals）**：`dex` 與 `profile` 僅能在有頂部工具列的畫面（`home`, `setup`, `result`）開啟；切換畫面（`showScreen`）必定自動關閉所有彈窗。
5. **答錯閃卡範圍與防劇透（WrongCard Game-Only & No Spoiler）**：`wrongCard` 僅允許在 `screen = game` 且回合尚未過關時出現，且畫面不顯示正解國字。
6. **圖鑑未收服保密（Silhouette Confidentiality）**：未成功答對過的寶可夢在圖鑑中僅顯示黑影與 `？？？`，且搜尋未收服名字不會命中。
7. **家長鎖保護（Parental Gate Enforcement）**：未通過家長驗證不可直接從 `home`/`result` 進入 `setup`，也不可關閉全域聲音（`soundEnabled: true -> false`）。
8. **零未捕獲例外（Zero Runtime Errors）**：所有核心路線操作期間 `console.error` 與 `pageerror` 皆必須為 0。
9. **圖鑑分批渲染上限（Dex Batch Bound）**：開啟圖鑑時初始 DOM 卡片數 ≤ `DEX_PAGE_SIZE (40)`。
