---
name: kelly-decision-engine
description: Kelly-safe (P(ruin)=0), Expected Leverage, Cash Half-Life, Opportunity Cost, and Barbell 85/15 decision-ranking framework for founders, CTOs, and executives — eliminating double-counting, micro-task bias, and ruin exposure.
---

# Kelly Decision Engine — Expected Leverage Without Ruin

## 1. Core Invariants (Preventing Broken Priority Lists)

1. **Single Altitude:** Rank only **concrete, executable next moves** with a clear first step and Definition of Done. Never mix life values, annual visions, daily habits, and 15-minute actions in one table.
2. **Layer-0 Ruin & Hard-Deadline Veto (`P(ruin) = 0`):** Acute irreversible threats (safety/health emergency, production outage, legal/regulatory hard deadline, solvency cliff) execute in **Layer 0** BEFORE optimization for upside or excitement. Never let low excitement bury an existential deadline.
3. **Zero Double-Counting (4 Orthogonal Geometric Blocks):** Naive multiplication or unweighted sums across 10-15 correlated factors distort rankings exponentially. Group factors into **4 orthogonal geometric blocks** so each dimension carries balanced weight.
4. **Probability Is Strictly Multiplicative:** Success probability multiplies expected payoff; never add probability as points, and never award bonus points for `% complete` (sunk-cost fallacy).
5. **Kelly Cash & Risk Feasibility (`Executable Now`):** Any move whose cash or risk exposure exceeds the live Kelly-safe bankroll ceiling gets `kelly_ok = false` (`Score = 0`, routed to `KELLY-VETO -> Redesign cheaper`).
6. **Success-Side Harm (`SH`) & Attempt Harm (`AH`):** Explicitly penalize moves whose *success* would damage health, reputation, legal perimeter, or core business stability.
7. **Opportunity Cost Without Micro-Task Bias:** Never divide raw score by `duration` (which makes 5-minute trivia beat 2-hour breakthroughs). Instead, rank by total leverage and pack moves greedily into the real daily productive budget (`budget_hours`, e.g., `6.0h`) to surface `FIT` vs `DISPLACES_TOP`.

## 2. Step 0 — Anti-Tunnel 4-Horizon Candidate Scan

Strong scoring fails if fed only shallow inbox clutter. Before scoring, gather top candidates across **all 4 horizons**:
- **Horizon A — Immediate Cash & Bottleneck Relief (1-14 days):** Direct revenue collection, unblocking critical delivery, stopping cash leaks.
- **Horizon B — Asymmetric Network & Executive Doors:** Short high-leverage outreach to decision-makers, partners, or C-level opportunities while a natural window is open.
- **Horizon C — `1 -> N` Owned Compounding Assets:** Code, IP, reusable automation, evergreen distribution, or scalable product assets that compound without linear founder hours.
- **Horizon D — Second-Order Multi-Solve Moves:** Single low-friction actions that unlock 2-3 bottlenecks simultaneously.

Every candidate must satisfy `P(ruin) = 0`: fast, aggressive execution on **reversible** moves; disciplined verification on **large irreversible** commitments.

## 3. Hard Gates & Four Orthogonal Blocks

### Hard Gates
- **`acceptable` (`A` in `{0, 1}`):** Legal, ethical, non-ruinous, and reputation-safe. If `false` (or `reputation_or_bluff_risk = true`) -> `Score = 0`, route `REJECT/REDESIGN`.
- **`readiness` (`R` in `[0, 1]`):** `1.0` ready now; `0.5` key unknown -> route `PROBE (<=15m)`; `0.0` hard-blocked -> promote the unblocking prerequisite.
- **`kelly_ok` (`{0, 1}`):** Fits live cash and downside risk budget. If `false` -> `Score = 0`, route `KELLY-VETO -> Redesign cheaper`.

### Cash Half-Life Adjustment
Near-term cash with high collection certainty outranks distant speculative payoffs:

`cash_time_factor = collection_q * 2^(-ttc_days / 30)`
`fin_eff = fin * (0.5 + 0.5 * cash_time_factor)`

### Four Orthogonal Geometric Blocks (Factors Scored `1-10`)
- **`B1` (Upside & Domino):** `geom(imp, fin_eff, long_term, unlocks_best, multi_solve)`
- **`B2` (Kelly-Safe Executable Now):** `geom(unblocked, cheap, no_attempt_risk, clear_action, p_success, easy)`
- **`B3` (Executive Caliber & Energy):** `geom(strengths, passion)`
- **`B4` (Closing Time Window):** `urgent` (genuine decay of opportunity, not stale tracker due dates)

### Harm & Wealth Multipliers
- **`HarmFactor`:** `max(0.10, 1 - (p_harm_if_success * harm_severity * harm_irreversibility) / 30 - attempt_harm / 30)`
- **`WealthMult`:** `leak_mult * asset_mult * quality_mult * div_mult * barbell_mult`
  1. **Compounding Assets (`asset_type`):** `owned_asset` (`1.25x`), `repeatable` (`1.12x`), `one_off` (`1.00x`).
  2. **Structural Leak Guards:** `altruism_no_roi` (`0.25x` when helping others at a deficit with zero strategic return); `relation_above_base` (`0.30x` when placating others compromises core solvency/health); `reputation_or_bluff_risk` (`A = 0` hard reject).
  3. **Quality Floor vs Ship Speed:** `dumbing_down_risk` (`0.40x`, route `RAISE_QUALITY_FLOOR`) vs `anti_perfectionism_ship` (`1.10x` when shipping preserves quality and breaks paralysis).
  4. **Revenue Diversification:** `same_single_payer` (`1.00x`), `new_independent_payer` (`1.15x`), `independent_global_asset` (`1.20x`).
  5. **Barbell 85/15 Portfolio Cap:** Keep `>= 85%` of personal focus on near-term high-certainty compounding and `<= 15%` on long-horizon bets (`ttc_days > 60` or `is_long_bet = true`). Once `used_long_pct >= barbell_cap_pct`, additional long bets receive `0.50x` and route to `AI_BACKGROUND / DELEGATE`.

### Final Score
`Score = A * R * KellyOK * B1 * B2 * B3 * B4 * HarmFactor * WealthMult`

## 4. Deterministic Execution (Code, Never Mental Math)

Always compute scores deterministically using the `score_decisions` MCP tool rather than estimating products in prose.

After scoring:
1. Respect assigned routes: `P0-MINE`, `EXECUTE`, `PROBE (<=15m)`, `DELEGATE/AUTOMATE` (when `strengths <= 5` and moderate leverage), `AI_BACKGROUND`, `KELLY-VETO`, `RAISE_QUALITY_FLOOR`, `LEAK_CUT / REFRAME_ROI`, or `REJECT/REDESIGN`.
2. **Ammo-First Domino Sequencing:** If action `Y` supplies leverage/evidence for action `X` (e.g., running an audit before a negotiation call), schedule `Y` immediately ahead of `X`.
3. Output a concrete `<= 15 min` physical first step and Definition of Done for every `FIT` move in today's budget.

## 5. Weekly Calibration

Review the top 3-5 completed moves each week:
- **Brier Score:** `mean((p_forecast - outcome)^2)` on `p_success / 10` — lower means better probability calibration.
- **Cash Realization Ratio:** `actual_cash / forecasted_cash` — exposes chronic optimism bias.
- **Delegation Signal:** Recurring moves with `strengths <= 5` still consuming founder hours -> automate or delegate immediately.
