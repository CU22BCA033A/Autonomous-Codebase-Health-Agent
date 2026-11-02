# Claude instructions

## Design tooling (use on all UI work)

- **Impeccable** (`.claude/skills/impeccable`, v4.8.0): use the `/impeccable` skill for any frontend
  design, critique, audit or polish. Run `npx impeccable detect web/` to scan for UI anti-patterns.
  Update with `npx impeccable update`.
- **Mobbin MCP** (`.mcp.json` → `https://api.mobbin.com/mcp`): look up real-app UI patterns and
  screens for reference before designing new screens. Requires OAuth via `/mcp` on first use.
- **Watermelon UI MCP** (`.mcp.json` → `https://mcp.watermelon.sh/mcp`): source React/Tailwind
  components, blocks and dashboards from ui.watermelon.sh
  (repo: https://github.com/WatermelonCorp/watermelon-platform). Prefer these over hand-rolling
  common components.
