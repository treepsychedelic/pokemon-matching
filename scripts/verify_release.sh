#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "========================================================"
echo "  寶可夢國字連連看 — 發布前全項目驗證閘門 (Pre-Release Gate)"
echo "========================================================"

echo ""
echo "[1/6] 重新建置雙版本：index.html [prod] 與 dev.html [dev] ..."
python3 scripts/generate_html.py

echo ""
echo "[2/6] 檢查 index.html 與 dev.html 內嵌 JavaScript 語法 ..."
node -e '
const fs = require("fs");
for (const file of ["index.html", "dev.html"]) {
  const html = fs.readFileSync(file, "utf8");
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);
  if (scripts.length === 0) throw new Error(`No inline scripts found in ${file}`);
  scripts.forEach(s => new Function(s));
  console.log(`JS syntax OK: ${file} (${scripts.length} inline scripts)`);
}
'

echo ""
echo "[3/6] 執行 Kids UI 規則自動化稽核 (index.html) ..."
node scripts/audit_kids_ui.mjs index.html

echo ""
echo "[4/6] 執行 TLA+ 正式模型檢查 (TLC) ..."
TLA_JAR="${TLA2TOOLS_JAR:-$HOME/.cache/tlaplus/tla2tools.jar}"
if [ ! -f "$TLA_JAR" ]; then
  echo "下載 tla2tools.jar 至 $TLA_JAR ..."
  mkdir -p "$(dirname "$TLA_JAR")"
  curl -fsSL -L "https://github.com/tlaplus/tlaplus/releases/latest/download/tla2tools.jar" -o "$TLA_JAR"
fi
java -XX:+UseParallelGC -cp "$TLA_JAR" tlc2.TLC -cleanup -workers auto -config spec/PokemonMatching.cfg spec/PokemonMatching.tla

echo ""
echo "[5/6] 執行正式版 (index.html) 無頭 Chrome E2E 自動化測試 ..."
node scripts/test_e2e.mjs index.html

echo ""
echo "[6/6] 執行實驗版 (dev.html) 無頭 Chrome E2E 自動化測試 ..."
node scripts/test_e2e_dev.mjs dev.html

echo ""
echo "========================================================"
echo "  ✅ 所有發布前驗證項目全部通過（prod + dev）！"
echo "========================================================"
