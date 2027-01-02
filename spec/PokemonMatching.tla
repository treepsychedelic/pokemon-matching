--------------------------- MODULE PokemonMatching ---------------------------
(*
 * 寶可夢國字連連看 — 核心互動狀態機 TLA+ 正式規格模型（排除實驗功能區）
 *
 * 對應文件：docs/feature_matrix.md
 * 每次新增或修改「非實驗性」功能時，必須同步檢查並更新本模型與 .cfg，
 * 並以 TLC 模型檢查器驗證所有安全不變量（Invariants）皆無反例。
 *)
EXTENDS Naturals

CONSTANTS
  MaxQuestions,    \* 挑戰模式最大題數（模型檢查時取小值如 2 以利全狀態空間遍歷）
  MaxDexBatches,   \* 圖鑑分批載入最大批數（如 3 代表分批漸進載入，避免一次渲染 506 張大圖）
  MaxTier          \* 快速開玩最高難度索引（實際為 3：0..3 共四關；模型檢查可設 2 或 3）

VARIABLES
  screen,          \* 目前核心畫面："trainer" | "home" | "setup" | "preview" | "game" | "result"
  hasTrainer,      \* 是否已選擇／建立目前訓練家：BOOLEAN
  unlockedTier,    \* 目前地區已解鎖最高難度索引：0..MaxTier（初始 0，通關 80 分／高級球以上逐級解鎖）
  activeTierIdx,   \* 目前挑戰的快速難度索引：0..MaxTier
  modal,           \* 目前彈窗："none" | "dex" | "profile" | "parental" | "wrongCard"（天生互斥）
  gateAction,      \* 家長鎖待解鎖動作："none" | "open_setup" | "mute_sound"
  entrySource,     \* 進入遊戲的來源："home" | "setup"
  appMode,         \* 模式："challenge" | "free"
  region,          \* 選擇地區："kanto" | "johto" | "hoenn" | "paldea" | "all"
  previewEnabled,  \* 是否啟用考前閃卡預習：BOOLEAN
  showZhuyin,      \* 注音顯示狀態：BOOLEAN（預設 TRUE）
  soundEnabled,    \* 全域聲音狀態：BOOLEAN（預設 TRUE，關閉需經家長鎖）
  bodyLocked,      \* body 捲軸鎖定狀態：BOOLEAN
  dexBatches,      \* 圖鑑已渲染批數：0..MaxDexBatches（0 表示未載入）
  currentQ,        \* 挑戰模式目前題號：0..MaxQuestions
  roundCleared,    \* 本回合是否已全部配對完成：BOOLEAN
  hasWrongItems    \* 本次挑戰是否有答錯題目（決定是否可錯題重考）：BOOLEAN

vars == <<
  screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
  previewEnabled, showZhuyin, soundEnabled, bodyLocked,
  dexBatches, currentQ, roundCleared, hasWrongItems
>>

Screens == {"trainer", "home", "setup", "preview", "game", "result"}
FullscreenScreens == {"preview", "game"}
HeaderScreens == {"home", "setup", "result"}
Modals == {"none", "dex", "profile", "parental", "wrongCard"}
ScrollLockModals == {"dex", "profile"}
GateActions == {"none", "open_setup", "mute_sound", "delete_trainer"}
Regions == {"kanto", "johto", "hoenn", "paldea", "all"}

\* ---------------------------------------------------------------------------
\* 初始狀態（重新整理網站時優先進入訓練家選擇頁）
\* ---------------------------------------------------------------------------
Init ==
  /\ screen = "trainer"
  /\ hasTrainer = FALSE
  /\ unlockedTier = 0
  /\ activeTierIdx = 0
  /\ modal = "none"
  /\ gateAction = "none"
  /\ entrySource = "home"
  /\ appMode = "challenge"
  /\ region = "kanto"
  /\ previewEnabled = TRUE
  /\ showZhuyin = TRUE
  /\ soundEnabled = TRUE
  /\ bodyLocked = FALSE
  /\ dexBatches = 0
  /\ currentQ = 0
  /\ roundCleared = FALSE
  /\ hasWrongItems = FALSE

\* ---------------------------------------------------------------------------
\* F-00A ~ F-00D：訓練家選擇／建立、個人檔案彈窗與切換訓練家
\* ---------------------------------------------------------------------------
CreateOrSelectTrainer ==
  /\ screen = "trainer"
  /\ modal = "none"
  /\ hasTrainer' = TRUE
  /\ screen' = "home"
  /\ bodyLocked' = FALSE
  /\ UNCHANGED <<unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

OpenProfile ==
  /\ screen \in HeaderScreens
  /\ hasTrainer = TRUE
  /\ modal = "none"
  /\ modal' = "profile"
  /\ gateAction' = "none"
  /\ bodyLocked' = TRUE
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

CloseProfile ==
  /\ modal = "profile"
  /\ modal' = "none"
  /\ bodyLocked' = (screen \in FullscreenScreens)
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

SwitchTrainer ==
  /\ modal = "profile"
  /\ modal' = "none"
  /\ screen' = "trainer"
  /\ bodyLocked' = FALSE
  /\ currentQ' = 0
  /\ roundCleared' = FALSE
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* F-01 ~ F-04：首頁與全域控制（地區、預習開關、注音、聲音＋家長鎖）
\* ---------------------------------------------------------------------------
SelectRegion(r) ==
  /\ screen = "home"
  /\ modal = "none"
  /\ r \in Regions
  /\ region' = r
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

TogglePreview ==
  /\ screen = "home"
  /\ modal = "none"
  /\ previewEnabled' = ~previewEnabled
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

ToggleZhuyin ==
  /\ modal = "none"
  /\ screen \in {"home", "setup", "game", "result"}
  /\ showZhuyin' = ~showZhuyin
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

RequestMute ==
  /\ modal = "none"
  /\ screen \in {"home", "setup", "game", "result"}
  /\ soundEnabled = TRUE
  /\ modal' = "parental"
  /\ gateAction' = "mute_sound"
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

UnmuteSound ==
  /\ modal = "none"
  /\ screen \in {"home", "setup", "game", "result"}
  /\ soundEnabled = FALSE
  /\ soundEnabled' = TRUE
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* F-05：上方圖鑑彈窗（僅在有 Header 的畫面可開啟，分批渲染並鎖定 body 捲軸）
\* ---------------------------------------------------------------------------
OpenDex ==
  /\ screen \in HeaderScreens
  /\ hasTrainer = TRUE
  /\ modal = "none"
  /\ modal' = "dex"
  /\ gateAction' = "none"
  /\ bodyLocked' = TRUE
  /\ dexBatches' = 1
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 currentQ, roundCleared, hasWrongItems>>

DexLoadMore ==
  /\ modal = "dex"
  /\ dexBatches < MaxDexBatches
  /\ dexBatches' = dexBatches + 1
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 currentQ, roundCleared, hasWrongItems>>

DexFilterReset ==
  /\ modal = "dex"
  /\ dexBatches' = 1
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 currentQ, roundCleared, hasWrongItems>>

CloseDex ==
  /\ modal = "dex"
  /\ modal' = "none"
  /\ bodyLocked' = (screen \in FullscreenScreens)
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* F-14, F-00E：家長鎖（進入進階自訂設定 / 關閉聲音 / 刪除訓練家）
\* ---------------------------------------------------------------------------
RequestCustomSetup ==
  /\ screen \in {"home", "result"}
  /\ modal = "none"
  /\ modal' = "parental"
  /\ gateAction' = "open_setup"
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

RequestDeleteTrainer ==
  /\ ((screen = "trainer" /\ modal = "none") \/ (modal = "profile"))
  /\ modal' = "parental"
  /\ gateAction' = "delete_trainer"
  /\ bodyLocked' = (screen \in FullscreenScreens)
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

SolveParentalGate ==
  /\ modal = "parental"
  /\ modal' = "none"
  /\ gateAction' = "none"
  /\ IF gateAction = "open_setup" THEN
       /\ screen' = "setup"
       /\ hasTrainer' = hasTrainer
       /\ unlockedTier' = unlockedTier
       /\ bodyLocked' = FALSE
       /\ soundEnabled' = soundEnabled
       /\ currentQ' = currentQ
       /\ roundCleared' = roundCleared
     ELSE IF gateAction = "delete_trainer" THEN
       /\ screen' = "trainer"
       /\ hasTrainer' = FALSE
       /\ unlockedTier' = 0
       /\ bodyLocked' = FALSE
       /\ soundEnabled' = soundEnabled
       /\ currentQ' = 0
       /\ roundCleared' = FALSE
     ELSE \* mute_sound
       /\ screen' = screen
       /\ hasTrainer' = hasTrainer
       /\ unlockedTier' = unlockedTier
       /\ bodyLocked' = bodyLocked
       /\ soundEnabled' = FALSE
       /\ currentQ' = currentQ
       /\ roundCleared' = roundCleared
  /\ UNCHANGED <<activeTierIdx, entrySource, appMode, region, previewEnabled, showZhuyin,
                 dexBatches, hasWrongItems>>

CancelParentalGate ==
  /\ modal = "parental"
  /\ modal' = "none"
  /\ gateAction' = "none"
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* F-06 ~ F-09, F-15：啟動遊戲（依序解鎖快速開玩 / 進階自訂）與考前閃卡預習
\* ---------------------------------------------------------------------------
StartQuickTier(t) ==
  /\ screen = "home"
  /\ modal = "none"
  /\ t \in 0..unlockedTier
  /\ entrySource' = "home"
  /\ activeTierIdx' = t
  /\ appMode' = "challenge"
  /\ currentQ' = 1
  /\ roundCleared' = FALSE
  /\ hasWrongItems' = FALSE
  /\ bodyLocked' = TRUE
  /\ IF previewEnabled THEN
       /\ screen' = "preview"
       /\ showZhuyin' = TRUE
     ELSE
       /\ screen' = "game"
       /\ showZhuyin' = showZhuyin
  /\ UNCHANGED <<hasTrainer, unlockedTier, modal, gateAction, region, previewEnabled, soundEnabled, dexBatches>>

LaunchCustomGame(mode) ==
  /\ screen = "setup"
  /\ modal = "none"
  /\ mode \in {"free", "challenge"}
  /\ entrySource' = "setup"
  /\ appMode' = mode
  /\ currentQ' = IF mode = "challenge" THEN 1 ELSE 0
  /\ roundCleared' = FALSE
  /\ hasWrongItems' = FALSE
  /\ bodyLocked' = TRUE
  /\ IF mode = "challenge" /\ previewEnabled THEN
       /\ screen' = "preview"
       /\ showZhuyin' = TRUE
     ELSE
       /\ screen' = "game"
       /\ showZhuyin' = showZhuyin
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, region, previewEnabled, soundEnabled, dexBatches>>

BackToHomeFromSetup ==
  /\ screen = "setup"
  /\ modal = "none"
  /\ screen' = "home"
  /\ bodyLocked' = FALSE
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

FinishOrSkipPreview ==
  /\ screen = "preview"
  /\ modal = "none"
  /\ screen' = "game"
  /\ bodyLocked' = TRUE
  /\ roundCleared' = FALSE
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

ExitPreview ==
  /\ screen = "preview"
  /\ modal = "none"
  /\ screen' = entrySource
  /\ bodyLocked' = FALSE
  /\ showZhuyin' = TRUE
  /\ currentQ' = 0
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, soundEnabled, dexBatches,
                 roundCleared, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* F-10 ~ F-13：全螢幕配對答題、答錯介紹閃卡與過關結算（通關解鎖下一難度）
\* ---------------------------------------------------------------------------
MatchWrong ==
  /\ screen = "game"
  /\ modal = "none"
  /\ roundCleared = FALSE
  /\ modal' = "wrongCard"
  /\ hasWrongItems' = TRUE
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared>>

CloseWrongCard ==
  /\ modal = "wrongCard"
  /\ modal' = "none"
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

ClearRound ==
  /\ screen = "game"
  /\ modal = "none"
  /\ roundCleared = FALSE
  /\ roundCleared' = TRUE
  /\ UNCHANGED <<screen, hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, bodyLocked,
                 dexBatches, currentQ, hasWrongItems>>

NextRound ==
  /\ screen = "game"
  /\ modal = "none"
  /\ roundCleared = TRUE
  /\ IF appMode = "free" THEN
       /\ screen' = "game"
       /\ currentQ' = 0
       /\ roundCleared' = FALSE
       /\ bodyLocked' = TRUE
       /\ unlockedTier' = unlockedTier
     ELSE IF currentQ < MaxQuestions THEN
       /\ screen' = "game"
       /\ currentQ' = currentQ + 1
       /\ roundCleared' = FALSE
       /\ bodyLocked' = TRUE
       /\ unlockedTier' = unlockedTier
     ELSE
       /\ screen' = "result"
       /\ currentQ' = MaxQuestions
       /\ roundCleared' = FALSE
       /\ bodyLocked' = FALSE
       /\ unlockedTier' = IF (entrySource = "home" /\ activeTierIdx = unlockedTier /\ unlockedTier < MaxTier)
                          THEN unlockedTier + 1
                          ELSE unlockedTier
  /\ UNCHANGED <<hasTrainer, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled, dexBatches,
                 hasWrongItems>>

ExitGame ==
  /\ screen = "game"
  /\ modal = "none"
  /\ screen' = entrySource
  /\ bodyLocked' = FALSE
  /\ roundCleared' = FALSE
  /\ currentQ' = 0
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* F-16：成績單畫面（錯題重考 / 再玩一次 / 回首頁）
\* ---------------------------------------------------------------------------
RetryWrong ==
  /\ screen = "result"
  /\ modal = "none"
  /\ hasWrongItems = TRUE
  /\ appMode' = "challenge"
  /\ currentQ' = 1
  /\ roundCleared' = FALSE
  /\ hasWrongItems' = FALSE
  /\ bodyLocked' = TRUE
  /\ screen' = IF previewEnabled THEN "preview" ELSE "game"
  /\ showZhuyin' = IF previewEnabled THEN TRUE ELSE showZhuyin
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, region,
                 previewEnabled, soundEnabled, dexBatches>>

PlayAgain ==
  /\ screen = "result"
  /\ modal = "none"
  /\ appMode' = "challenge"
  /\ currentQ' = 1
  /\ roundCleared' = FALSE
  /\ hasWrongItems' = FALSE
  /\ bodyLocked' = TRUE
  /\ screen' = IF previewEnabled THEN "preview" ELSE "game"
  /\ showZhuyin' = IF previewEnabled THEN TRUE ELSE showZhuyin
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, region,
                 previewEnabled, soundEnabled, dexBatches>>

ReturnHome ==
  /\ screen = "result"
  /\ modal = "none"
  /\ screen' = "home"
  /\ bodyLocked' = FALSE
  /\ UNCHANGED <<hasTrainer, unlockedTier, activeTierIdx, modal, gateAction, entrySource, appMode, region,
                 previewEnabled, showZhuyin, soundEnabled,
                 dexBatches, currentQ, roundCleared, hasWrongItems>>

\* ---------------------------------------------------------------------------
\* 狀態轉換總關係
\* ---------------------------------------------------------------------------
Next ==
  \/ CreateOrSelectTrainer
  \/ OpenProfile
  \/ CloseProfile
  \/ SwitchTrainer
  \/ \E r \in Regions : SelectRegion(r)
  \/ TogglePreview
  \/ ToggleZhuyin
  \/ RequestMute
  \/ UnmuteSound
  \/ OpenDex
  \/ DexLoadMore
  \/ DexFilterReset
  \/ CloseDex
  \/ RequestCustomSetup
  \/ RequestDeleteTrainer
  \/ SolveParentalGate
  \/ CancelParentalGate
  \/ \E t \in 0..MaxTier : StartQuickTier(t)
  \/ \E m \in {"free", "challenge"} : LaunchCustomGame(m)
  \/ BackToHomeFromSetup
  \/ FinishOrSkipPreview
  \/ ExitPreview
  \/ MatchWrong
  \/ CloseWrongCard
  \/ ClearRound
  \/ NextRound
  \/ ExitGame
  \/ RetryWrong
  \/ PlayAgain
  \/ ReturnHome

Spec == Init /\ [][Next]_vars

\* ---------------------------------------------------------------------------
\* 核心安全不變量（Safety Invariants）
\* ---------------------------------------------------------------------------
TypeOK ==
  /\ screen \in Screens
  /\ hasTrainer \in BOOLEAN
  /\ unlockedTier \in 0..MaxTier
  /\ activeTierIdx \in 0..MaxTier
  /\ modal \in Modals
  /\ gateAction \in GateActions
  /\ entrySource \in {"home", "setup"}
  /\ appMode \in {"challenge", "free"}
  /\ region \in Regions
  /\ previewEnabled \in BOOLEAN
  /\ showZhuyin \in BOOLEAN
  /\ soundEnabled \in BOOLEAN
  /\ bodyLocked \in BOOLEAN
  /\ dexBatches \in 0..MaxDexBatches
  /\ currentQ \in 0..MaxQuestions
  /\ roundCleared \in BOOLEAN
  /\ hasWrongItems \in BOOLEAN

\* 不變量 1：離開訓練家選擇頁前必定已選定訓練家
InvTrainerSelectedBeforePlay ==
  (screen # "trainer") => (hasTrainer = TRUE)

\* 不變量 2：快速開玩絕不可跳級進入未解鎖的難度關卡
InvActiveTierUnlocked ==
  (screen \in {"preview", "game"} /\ entrySource = "home") => (activeTierIdx <= unlockedTier)

\* 不變量 3：圖鑑彈窗絕不可在訓練家頁或全螢幕模式（preview / game）出現
InvDexOnlyOnHeaderScreens ==
  (modal = "dex") => (screen \in HeaderScreens /\ hasTrainer = TRUE)

\* 不變量 4：訓練家檔案彈窗僅能在有 Header 且已登入訓練家時出現
InvProfileOnlyOnHeaderScreens ==
  (modal = "profile") => (screen \in HeaderScreens /\ hasTrainer = TRUE)

\* 不變量 5：答錯介紹閃卡僅能於 game 畫面且該回合尚未結束時出現
InvWrongCardOnlyInActiveGame ==
  (modal = "wrongCard") => (screen = "game" /\ roundCleared = FALSE)

\* 不變量 6：家長鎖彈窗開啟時必有合法的待解鎖目標；關閉時必為 none
InvGateActionConsistent ==
  (modal = "parental") <=> (gateAction # "none")

\* 不變量 7：body 捲軸鎖定規則（全螢幕畫面或圖鑑／檔案開啟時必鎖定，其餘必釋放）
InvBodyScrollLockConsistent ==
  bodyLocked <=> (screen \in FullscreenScreens \/ modal \in ScrollLockModals)

\* 不變量 8：圖鑑開啟時分批數量必定落在 1..MaxDexBatches（不一次塞爆）
InvDexBatchBounded ==
  (modal = "dex") => (dexBatches >= 1 /\ dexBatches <= MaxDexBatches)

\* 不變量 9：考前預習畫面必定保持注音開啟
InvPreviewZhuyinOn ==
  (screen = "preview") => (showZhuyin = TRUE)

=============================================================================
