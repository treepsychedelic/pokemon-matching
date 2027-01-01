# AGENTS.md — 寶可夢國字連連看

## Project Commands
- Build standalone app (`index.html`): `python3 scripts/generate_html.py`
- Run Kids UI deterministic audit: `node scripts/audit_kids_ui.mjs index.html`
- Run TLA+ model check (TLC): `java -XX:+UseParallelGC -cp "${TLA2TOOLS_JAR:-$HOME/.cache/tlaplus/tla2tools.jar}" tlc2.TLC -cleanup -workers auto -config spec/PokemonMatching.cfg spec/PokemonMatching.tla`
- Run core E2E tests (excludes experimental features): `node scripts/test_e2e.mjs index.html`
- **Full Pre-Release Verification Gate (MANDATORY before every push/release)**: `bash scripts/verify_release.sh`

## Release & Feature Maintenance Rules (MANDATORY)
1. **每次發布／推送前必須全部驗證通過**：執行 `bash scripts/verify_release.sh`，確認 Build、JS 語法、Kids UI 稽核（8/8）、TLA+ 模型檢查（0 錯誤、無死鎖）與核心 E2E 自動化測試（0 page error、0 console error）全部通過後，才能 `git commit` / `git push`。
2. **每次新增或修改「非實驗性功能」時，必須同步檢查與更新**：
   - 功能路線表：`docs/feature_matrix.md`（確認新增／異動的畫面、按鈕、路線與不變量皆已登記）
   - TLA+ 正式模型：`spec/PokemonMatching.tla` 與 `spec/PokemonMatching.cfg`（確認狀態變數、Action 與 Safety Invariants 同步調整並通過 TLC 檢查）
   - 自動化 E2E 測試：`scripts/test_e2e.mjs`（補上對應測試案例）
3. **實驗性功能範圍**：首頁 `#experimental-lab-section` 與 `#view-battle-lab` 屬實驗性功能，不納入核心發布閘門測試；若未來升級為正式功能，須比照第 2 點納入路線表、TLA+ 與 E2E 測試。

## Scoped UI/UX Guidelines
- For any UI, layout, touch, audio, or interaction changes, read and follow `.agents/skills/building-kids-ui/SKILL.md` and pass `bash scripts/verify_release.sh` before finishing.
