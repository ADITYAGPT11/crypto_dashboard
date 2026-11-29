---
name: visual-brief
description: >-
  How to answer every change request in this repo: a small visual first (mockup, before/after
  or diagram), then at most 5 short bullets. Use for ANY request to change, add, remove, fix or
  redesign something, and for the final summary after the change. The owner hates long text.
---

# visual-brief

The owner reads pictures, not paragraphs.

## Before coding (only when the change is visual or the plan is not obvious)

1. One visual, max ~15 lines:
   - UI change → ASCII mockup, **Before → After**.
   - Logic / data change → small flow diagram (`A → B → C`) or a table.
2. Max 3 bullets: what changes. Then build it (don't wait unless something is unclear).

```
Before                      After
┌─────────────────────┐     ┌─────────────────────┐
│ [BTC-USDT ▾]        │  →  │ 🔍 BTC-USDT          │
│ plain dropdown      │     │ search · exchanges  │
└─────────────────────┘     └─────────────────────┘
```

## After coding

1. **Screenshot** for UI changes (run the app, Playwright, `deviceScaleFactor: 2`) and send it.
2. Summary, max 5 bullets, max ~12 words each:
   - ✅ what was done
   - ⚠️ anything not done / not verified (always say it)
3. Optional: one line "Next:" suggestion.

## Rules

- No paragraphs. No bullet over one line. No repeating the request back.
- Numbers and names over adjectives ("3 files", "224 tests pass").
- Tables beat lists when comparing.
- Bad news first and plain: "Tests fail: 2" beats burying it.
