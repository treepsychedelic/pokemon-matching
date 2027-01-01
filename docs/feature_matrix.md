# 寶可夢國字連連看 — 核心功能路線表（Feature & Route Matrix）

> **維護規範**：本表涵蓋所有**正式核心功能**（**排除實驗功能區 `#experimental-lab-section` 與 `#view-battle-lab`**）。
> 每次新增、修改或刪除**非實驗性功能**時，**必須同步檢查並更新**：
> 1. 本功能路線表（`docs/feature_matrix.md`）
> 2. TLA+ 正式規格模型（`spec/PokemonMatching.tla` / `spec/PokemonMatching.cfg`）
> 3. 自動化 E2E 測試（`scripts/test_e2e.mjs`）
> 4. 發布前執行 `bash scripts/verify_release.sh` 全數通過後才能推送上線。

---

## 1. 核心畫面與狀態定義（Screens & Overlays）

| ID | 畫面 / 彈窗 | DOM 選擇器 | 全螢幕模式 | 可開啟的彈窗 | 說明 |
|---|---|---|---|---|---|
| `home` | 首頁快速開玩 | `#view-home` | 否（顯示 `#app-header`） | `dex`, `parental` | 選地區、切換預習開關、點擊四大難度直接開玩 |
| `setup` | 進階自訂精靈（3 步驟） | `#view-setup` | 否（顯示 `#app-header`） | `dex` | 需通過家長鎖進入；自由練習 / 題數挑戰、連線數、字數、自動跳題 |
| `preview` | 考前全螢幕閃卡預習 | `#view-preview` | 是（隱藏 `#app-header`） | 無 | 逐張預習本回合寶可夢國字＋注音＋語音，支援上下張與跳過 |
| `game` | 全螢幕連連看答題舞台 | `#view-game` | 是（隱藏 `#app-header`） | `wrongCard`, `parental`（關聲音時） | 兩點點擊＋拖曳連線、答對自動跳題、答錯跳出錯誤選項寶可夢介紹卡 |
| `result` | 挑戰成績單與錯題複習 | `#view-result` | 否（顯示 `#app-header`） | `dex`, `parental`（進自訂設定時） | 精靈球四階評分、答錯複習卡片、錯題重考、再玩一次 |
| `dex`（彈窗） | 506 寶可夢國字圖鑑 | `#dex-modal` | 覆蓋層（鎖定 body 捲軸） | 互斥（關閉其他彈窗） | 分批渲染（40 隻/批）、地區分頁、字數篩選、關鍵字搜尋、點卡發音 |
| `parental`（彈窗） | 家長鎖驗證 | `#parental-gate-modal` | 覆蓋層 | 互斥（關閉其他彈窗） | 簡單加法 3 選 1，保護「進階自訂設定」與「關閉聲音」 |
| `wrongCard`（彈窗） | 答錯寶可夢介紹閃卡 | `#wrong-card-modal` | 覆蓋層 | 互斥（關閉其他彈窗） | 答錯時顯示誤點寶可夢大圖與直式注音，**僅以語音**提示「真可惜，我不是ooo，我是xxx」（畫面不顯示正解文字，避免劇透） |

> **排除項目**：首頁 `#experimental-lab-section` 及 `#view-battle-lab`（回合制戰鬥認字實驗區）屬實驗性質，不納入本路線表與發布閘門必測項目。

---

## 2. 狀態轉換與功能路線表（State Transitions）

| 編號 | 起始畫面 | 觸發操作（DOM / 事件） | 前置條件 | 目標畫面 / 彈窗 | 預期副作用與不變量 | 對應 TLA+ Action | 對應 E2E 測試 |
|---|---|---|---|---|---|---|---|
| F-01 | `home` | 點擊地區分頁（`#region-tabs button`） | 無彈窗開啟 | `home` | 切換 `activeRegion`（關都/城都/豐緣/帕底亞/全部）並更新 4 張難度代表寶可夢 | `SelectRegion` | `T01_HomeAndRegions` |
| F-02 | `home` | 點擊考前閃卡預習開關（`#btn-toggle-preview`） | 無彈窗開啟 | `home` | 切換 `previewEnabled`（開 ⇄ 關） | `TogglePreview` | `T02_GlobalToggles` |
| F-03 | `home`/`setup`/`result` | 點擊上方「注音」鈕（`#btn-toggle-zhuyin`） | 無彈窗開啟 | 原畫面 | 切換 `showZhuyin`（預設開），同步遊戲 HUD、圖鑑與答錯閃卡 | `ToggleZhuyin` | `T02_GlobalToggles` |
| F-04 | `home`/`setup`/`result`/`game` | 點擊「聲音」鈕（`#btn-toggle-sound` / `#btn-game-sound`） | 若目前聲音為開，需經家長鎖；若為關則直接開啟 | `parental` 或原畫面 | 關聲音必經 `parental` 驗證，防止幼兒誤關；開聲音直接生效 | `RequestMute` / `UnmuteSound` | `T02_GlobalToggles`, `T05_ParentalGate` |
| F-05 | `home`/`setup`/`result` | 點擊上方「📖 圖鑑」鈕（`#btn-open-dex`） | 非全螢幕畫面 | `dex`（彈窗） | 開啟圖鑑、鎖定 `body` 捲軸、首批渲染 ≤40 隻、支援地區/字數/搜尋/載入更多/點卡發音、關閉後還原 `body` 捲軸 | `OpenDex` / `CloseDex` | `T03_PokedexModal` |
| F-06 | `home` | 點擊任一快速難度卡（`#quick-tier-grid button`） | `previewEnabled = true` | `preview` | 依所選地區與難度生成 10 題不重複題庫，先進入全螢幕閃卡預習（強制開注音） | `StartQuickTier` | `T04_QuickPlayPreviewAndGame` |
| F-07 | `home` | 點擊任一快速難度卡（`#quick-tier-grid button`） | `previewEnabled = false` | `game` | 直接進入全螢幕連連看答題（隱藏上方標題列與設定列） | `StartQuickTier` | `T04_QuickPlayPreviewAndGame` |
| F-08 | `preview` | 點擊「上一張 / 下一張 / 跳過」（`#btn-preview-prev`, `#btn-preview-next`, `#btn-preview-skip`） | `screen = preview` | `preview` 或 `game` | 翻卡朗讀名字；最後一張或跳過即進入 `game` 正式作答 | `PreviewNext` / `SkipPreview` | `T04_QuickPlayPreviewAndGame` |
| F-09 | `preview` | 點擊左上「✕」（`#btn-preview-exit`） | `screen = preview` | `home` 或 `setup` | 取消挑戰並回到入口畫面，恢復頁面捲軸 | `ExitPreview` | `T04_QuickPlayPreviewAndGame` |
| F-10 | `game` | 兩點配對正確（`leftId === rightId`） | `modal = none` | `game` | 畫出連線、記為已收服、朗讀名字；全數配對完成觸發過關鼓勵條與自動跳題倒數 | `MatchCorrect` | `T04_QuickPlayPreviewAndGame` |
| F-11 | `game` | 兩點配對錯誤（`leftId !== rightId`） | `modal = none` | `wrongCard`（彈窗） | 記錄錯題、輕微晃動後跳出誤點寶可夢介紹閃卡，語音提示「真可惜，我不是ooo，我是xxx」；點「我知道了」關閉繼續答題 | `MatchWrong` / `CloseWrongCard` | `T04_QuickPlayPreviewAndGame` |
| F-12 | `game` | 點擊「下一題 / 看成績單」（`#btn-next-round`） | `roundCleared = true` | `game` 或 `result` | 尚有題數則出下一題；最後一題完成進入 `result` 結算四階精靈球 | `NextQuestion` / `FinishChallenge` | `T04_QuickPlayPreviewAndGame` |
| F-13 | `game` | 點擊左上返回鈕（`#btn-back-setup`） | `screen = game` | `home` 或 `setup` | 取消自動跳題與彈窗，回到來源畫面 | `ExitGame` | `T04_QuickPlayPreviewAndGame` |
| F-14 | `home` / `result` | 點擊「⚙️ 進階自訂設定」（`#btn-open-custom` / `#btn-result-setup`） | 無彈窗開啟 | `parental` → `setup` | 必須通過家長鎖加法驗證才能進入 3 步驟自訂精靈 | `RequestCustomSetup` / `SolveParentalGate` | `T05_ParentalGateAndCustomSetup` |
| F-15 | `setup` | 切換 3 步驟並點「開始遊戲」（`#btn-start-game`） | `screen = setup` | `preview` 或 `game` | 支援自由練習與自訂題數挑戰（1～50 題）、連線數與字數篩選 | `LaunchCustomGame` | `T05_ParentalGateAndCustomSetup` |
| F-16 | `result` | 點擊「錯題重考 / 再玩一次 / 回首頁」（`#btn-retry-wrong`, `#btn-play-again`, `#btn-result-home`） | `screen = result` | `preview` / `game` / `home` | 有錯題時可針對錯題重考；無錯題顯示滿分零失誤賀卡 | `RetryWrong` / `PlayAgain` / `ReturnHome` | `T06_ChallengeResultAndRetry` |

---

## 3. 核心安全不變量（Invariants）

1. **彈窗互斥（Modal Exclusivity）**：任一時刻最多只能有一個彈窗開啟（`dex`, `parental`, `wrongCard` 三者互斥）。
2. **圖鑑與全螢幕隔離（Dex Screen Safety）**：全螢幕模式（`preview`, `game`）中無法開啟圖鑑；切換畫面（`showScreen`）必定自動關閉所有彈窗。
3. **答錯閃卡範圍限制（WrongCard Game-Only）**：`wrongCard` 僅允許在 `screen = game` 且回合尚未過關時出現。
4. **家長鎖保護（Parental Gate Enforcement）**：未通過家長驗證不可直接從 `home`/`result` 進入 `setup`，也不可關閉全域聲音（`soundEnabled: true -> false`）。
5. **零未捕獲例外（Zero Runtime Errors）**：所有核心路線操作期間 `console.error` 與 `pageerror` 皆必須為 0。
6. **圖鑑分批渲染上限（Dex Batch Bound）**：開啟圖鑑時初始 DOM 卡片數 ≤ `DEX_PAGE_SIZE (40)`，防止行動裝置一次解碼 506 張大圖造成網頁異常。
