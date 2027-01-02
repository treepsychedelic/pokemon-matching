# AGENTS.md — 寶可夢國字連連看

## Project Commands
- Build both flavors (`index.html` [prod] + `dev.html` [dev]): `python3 scripts/generate_html.py`
- Run Kids UI deterministic audit: `node scripts/audit_kids_ui.mjs index.html`
- Run TLA+ model check (TLC): `java -XX:+UseParallelGC -cp "${TLA2TOOLS_JAR:-$HOME/.cache/tlaplus/tla2tools.jar}" tlc2.TLC -cleanup -workers auto -config spec/PokemonMatching.cfg spec/PokemonMatching.tla`
- Run core E2E tests (`prod` flavor): `node scripts/test_e2e.mjs index.html`
- Run dev flavor smoke tests (`dev` flavor): `node scripts/test_e2e_dev.mjs dev.html`
- **Full Pre-Release Verification Gate (MANDATORY before every push/release)**: `bash scripts/verify_release.sh`

## Flavors & Deployment
- **`prod` (`index.html`)**：主要正式版，**不包含實驗性功能**，具備訓練家 ID／個人紀錄、逐級難度解鎖、圖鑑未收服黑影。發布於 GitHub Pages 根路徑 `/`。
- **`dev` (`dev.html`)**：實驗開發版，**唯一包含實驗性功能區的版本**，無訓練家 ID、無紀錄、不鎖難度、全部 506 圖鑑與關卡全解鎖。每次部署必須同步產出並推送至 GitHub Pages `/dev.html`。

## Release & Feature Maintenance Rules (MANDATORY)
1. **每次發布／推送前必須全部驗證通過**：執行 `bash scripts/verify_release.sh`，確認雙 Flavor Build、JS 語法、Kids UI 稽核（8/8）、TLA+ 模型檢查（0 錯誤、無死鎖）、正式版 E2E（0 error）與實驗版 Smoke E2E（0 error）全部通過後，才能 `git commit` / `git push`。
2. **每次新增或修改「非實驗性功能」時，必須同步檢查與更新**：
   - 功能路線表：`docs/feature_matrix.md`
   - TLA+ 正式模型：`spec/PokemonMatching.tla` 與 `spec/PokemonMatching.cfg`
   - 自動化 E2E 測試：`scripts/test_e2e.mjs`（必要時同步更新 `scripts/test_e2e_dev.mjs`）
3. **實驗性功能範圍**：實驗性功能僅限 `dev` flavor（`dev.html`），不得出現在 `prod` flavor（`index.html`）。

## Scoped UI/UX Guidelines
- For any UI, layout, touch, audio, or interaction changes, read and follow `.agents/skills/building-kids-ui/SKILL.md` and pass `bash scripts/verify_release.sh` before finishing.
