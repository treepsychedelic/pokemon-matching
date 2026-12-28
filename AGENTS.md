# AGENTS.md — 寶可夢國字連連看

## Project Commands
- Build standalone app (`index.html`): `python3 scripts/generate_html.py`
- Run Kids UI deterministic audit: `node scripts/audit_kids_ui.mjs`
- Rebuild 251 Pokémon Zhuyin dataset: `python3 scripts/build_all_251.py`

## Scoped UI/UX Guidelines
- For any UI, layout, touch, audio, or interaction changes, read and follow `.agents/skills/building-kids-ui/SKILL.md` and run `node scripts/audit_kids_ui.mjs` before finishing.
