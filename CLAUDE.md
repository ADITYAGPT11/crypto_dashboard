# CLAUDE.md: start here

> **Mission:** an intelligent, research-driven trading system that issues **high-confidence trade
> confirmations** backed by deep research, historical backtesting, forward testing, mathematical
> edge, statistical probability, technical analysis, news impact and risk management.
>
> **Today it is:** a React app (crypto only): **Dashboard** (overview, market table, scanner),
> **Chart** with the **🧭 Setup Desk** (the one tool: selected pattern, double confirmation, what
> was measured on this chart, levels, multi-venue flow, options walls, data check) and **Order
> Flow** (ATAS-style footprint, M10), plus the **GreenMTM engine** (`backend/`, Python) that owns
> every rule: patterns, zones, order blocks, the "4/6" checklist, the follow-through and the
> verification record (1 ATR its way first vs every candle), pooled over 10 coins × 2 years with
> a year split, FDR and costs (`research/`), and the **forward log** of every double confirmation
> as it happens, with Telegram alerts (`forward/`; 24/7 via `docker compose`), and the **Strategy
> Optimizer** (`/optimize`, M11: EMA-cross grid, portfolio sim, robustness, 3D/heatmap;
> `optimize/`) with the **Strategy Lab** on top of it (`/lab`, M12: any rule as a JSON spec,
> trial ledger, luck line / PBO / SPA verdicts; `strategy/`). No trade plan. Read
> `docs/context/STATUS.md` first.

## How to reply (owner's rule)

Use the `visual-brief` skill for **every** change request: a small visual (mockup, before/after
or diagram) and at most 5 one-line bullets. No long paragraphs. Screenshot UI changes.

## Find code fast

Query the code graph before grepping: `graphify query "<question>"`, `graphify explain "X"`,
`graphify path "A" "B"`. Rebuild after code changes: `npm run graph`.

## Context map: read in this order, only as deep as the task needs

| File                            | Read it when                                    | Keep it updated when                                  |
| ------------------------------- | ----------------------------------------------- | ----------------------------------------------------- |
| `docs/context/STATUS.md`        | always, first                                   | anything ships, breaks, or is found broken            |
| `docs/context/PROJECT_MAP.md`   | touching code                                   | files/modules/events are added, moved or removed      |
| `docs/context/ARCHITECTURE.md`  | adding a service, folder or package             | the running structure or stack changes                |
| `docs/context/ROADMAP.md`       | planning new work                               | a phase starts, finishes or changes scope             |
| `docs/context/DECISIONS.md`     | "why is it like this?"                          | a non-obvious choice is made (append, never rewrite)  |
| `docs/product/README.md`        | product questions, principles                   | product principles or module list change              |
| `docs/product/COMPETITORS.md`   | deciding what to build next vs paid tools       | a competitor, price or rebuild priority changes       |
| `docs/product/modules/M10-*.md` | working on order flow                           | its scope, status or acceptance criteria change       |
| `docs/product/modules/M12-*.md` | working on the Strategy Lab                     | its scope, status or acceptance criteria change       |
| `docs/product/patterns.md`      | touching a detector, location or checklist rule | any rule or threshold changes (new `RULESET_VERSION`) |
| `docs/context/TOOLING.md`       | adding a dependency, skill or MCP               | a tool is adopted, rejected or dropped                |

Prefer these files over re-reading the whole repo. If a file disagrees with the code, the code
wins: fix the file in the same change.

## Commands (Vite+ `vp` is the toolchain, not plain Vite)

```bash
npm ci              # install (Node 22.5+, needed for node:sqlite in the backend)
npm start           # all of it: web :3000 + GreenMTM engine :8000 (scripts/start.mjs)
npm run dev         # dev server on http://localhost:3000
npm test            # Vitest unit tests (vp test)
npm run check       # format + lint + typecheck (vp check); `npx vp check --fix` to fix
npm run build       # tsc -b + production build
npm run api         # GreenMTM engine on :8000 (uv; downloads candles on demand)
npm run api:check   # ruff format + lint, pyright strict, pytest (backend/)
npm run api:types   # regenerate src/api/schema.ts after changing backend/src/greenmtm/api/schemas.py
npm run graph       # rebuild the Graphify code graph (graphify-out/)
```

Skills (`.claude/skills/`): `visual-brief` (reply style), `double-confirm` (crypto: pattern
4+/6, then a close beyond the signal candle on 1.5× volume; reads the engine). Crypto only.
UI tokens and dark palette: `src/styles/tokens.css` (`--t-*`); chart column: TradingView dark.

**Done means:** `npm run check` clean, `npm test` green, `npm run build` passes,
`npm run api:check` green, and STATUS updated.

## Guardrails (non-negotiable)

1. **No trade execution** or order placement. The system confirms; a human trades.
2. **Free-first:** public exchange APIs only; no paid services, market-data API keys or
   execution endpoints without explicit owner approval. Respect exchange terms and rate limits.
3. **Honest numbers:** never claim to predict price or guarantee an edge. Every confidence figure
   must be measured (backtest + forward test) and shown with its uncertainty. Label observations
   vs estimates; visible orders can be spoofed and owners can't be identified.
4. **Secrets stay server-side** and out of git (Telegram tokens etc.).
5. **Reuse before building:** before adding a dependency or copying code, check licence,
   maintenance and security, and record the decision in `docs/context/TOOLING.md` → Reuse audit.
   No licence means reference only.

## Conventions (follow the existing code)

- **Canonical symbol** outside adapters is `BASE-QUOTE` (e.g. `BTC-USDT`); adapters convert at
  the boundary and never leak exchange-native fields.
- **Market type** `"SPOT" | "FUT"`; **exchange id** `"BINANCE" | "OKX" | "DELTA"`.
- **Funding rate** in _percent_, times in **ms**, intervals in **seconds**.
- All sockets go through `BaseWebSocketClient`; adapters re-send subscriptions on every `open`,
  and one exchange failing must never block the others.
- New shared data flow = singleton service (`getInstance()`/`resetInstance()`) with
  `subscribe()` returning an unsubscribe fn + a small hook in `custom-hooks/`
  (pattern: `useLivePrice.ts`). Don't push tick data through parent React state.
- New pure logic goes in `src/utils/<name>.ts` with tests in `src/utils/__tests__/`.
- **Every pattern, level and checklist rule lives in `backend/src/greenmtm/analysis/`** (Python),
  called through `engine.analyze` by the chart API. Never re-implement a detector
  in TypeScript. New detectors: thresholds in ATR, swings only after `known_at`, bullish rule +
  mirrored twin, and they must pass `tests/test_invariants.py`. Bump `RULESET_VERSION` on any
  rule change and regenerate the golden snapshot.
- The chart draws **one pattern at a time** (the selected row). Don't add multi-pattern overlays.
- **Verify what the UI shows:** anything presented as a signal gets a record in
  `analysis/verify.py` (or its own record module) and a row in the Desk's "Verified" table, and
  every data source shown gets a row in the Desk's data check (`utils/setupDesk.ts`).
- Analysis must never look ahead: detectors confirm a pattern only with candles that existed at
  that time. The checklist score is an observation, never shown as a probability; any future
  statistic must show n, a Wilson 95% range and a break-even comparison.
- New pages share `src/styles/_page.scss` mixins and `--t-*` tokens from `src/styles/tokens.css`.
- New components: folder + `index.ts` + `Component.module.scss`. Don't copy the global-`.scss`
  pattern in `components/dashboard/*`.
- TypeScript strict; no `any`; `import type` for types. No `console.*` in UI components.
- Small, modular changes; don't rewrite working modules without a clear reason.

## Context hygiene (how we keep this fast)

1. Context files are **maps, not copies**: point to `file:line`, don't paste code.
2. Delete stale lines instead of adding "update:" notes. Dead context is worse than none.
3. Every PR that changes behaviour updates `STATUS.md` (and `PROJECT_MAP.md` if structure moved).
4. Unscheduled ideas go in `ROADMAP.md → Parking lot`, not in code comments.
5. One context system only: this file + `docs/`. Don't create parallel agent docs.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:

- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
