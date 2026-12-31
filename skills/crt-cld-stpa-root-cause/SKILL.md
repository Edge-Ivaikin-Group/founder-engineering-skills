---
name: crt-cld-stpa-root-cause
description: Socio-technical, product, and SRE/AI root-cause and leverage analysis using Goldratt Current Reality Trees (CRT), System Dynamics Causal Loop Diagrams (CLD), MIT STAMP/STPA control-loop safety analysis, and Assumption-Gated Opportunity Solution Trees (OST) with strict structural invariant validation.
---

# CRT + CLD + STAMP/STPA + Assumption-Gated OST

## 0. Step 0 — Scope Gate ("Shot First, Ballistics Second")

Never use analytical frameworks as a substitute for fast external action or apply heavy rigor to trivial micro-steps.

1. Run full systems RCA **only** on:
   - Recurring systemic failures (`>= 2x`), OR
   - High-stakes / irreversible systems (capital, legal/compliance, production SRE, security, AI-agent safety, core architecture).
2. **Mandatory Micro-Scope Refusal:** If asked to run CRT/CLD/STPA on a `$0`, fully reversible micro-artifact (such as phrasing a 4-line status update), refuse to fake rigor on the wording itself. Either ship immediately or elevate scope explicitly to the real underlying system it represents (e.g., an inbound lead qualification or release approval loop).

## 1. When To Trigger

Trigger automatically on requests for:
- Legacy flat RCA (`5 Whys`, `Ishikawa`, `fishbone`, `root cause analysis`, `RCA`, recurring outage or bug diagnosis).
- Systems or leverage analysis (`CRT`, `Current Reality Tree`, `CLD`, `Causal Loop Diagram`, `Theory of Constraints`, `STAMP`, `STPA`, `OST`, `Opportunity Solution Tree`).

When asked for `5 Whys` or `Ishikawa`, note briefly why flat linear chains miss joint-sufficiency `AND`-gates and feedback loops, then deliver **CRT + CLD** (+ **STPA** and/or **OST** per the routing matrix below).

## 2. Pre-Flight Grounding (Evidence Before Causal Arrows)

Never draw causal arrows from memory or unverified summaries:
1. Inspect primary sources first (logs, traces, configs, database/API state, metrics, commit history).
2. Tag every Undesirable Effect (**UDE**) and root claim as **`[FACT]`** (directly observed with cited source) or **`[HYPOTHESIS]`** (unverified — must be tested before treating as root cause).
3. Reject defensive narrow-scoping excuses (e.g., claiming a broken check only applied to one directory): trace why the global invariant lacked enforcement.

## 3. Method Routing Matrix

| Layer | When Required | What It Catches That Flat RCA Misses |
|---|---|---|
| **Goldratt CRT** | Always | Joint sufficiency (**`AND`-gates**: `IF A AND B, THEN C`), eliminating partial fixes; converges to **ONE** Core Constraint driving `>= 70%` of UDEs. |
| **System Dynamics CLD** | Always | Closed **Reinforcing (`R`)** and **Balancing (`B`)** feedback loops, time delays (`||`), and system archetypes (*Fixes That Fail*, *Shifting the Burden*, *Limits to Growth*). |
| **MIT STAMP / STPA** | SRE, infra, security, compliance, or AI-agent control loops | Incidents where **every component returned `exit 0`** due to flawed controller process models or missing feedback; enforces all **4 UCA guidewords**. |
| **Assumption-Gated OST** | Product, growth, GTM, or operational execution | Premature engineering; forces **>= 2 solutions per pain**, explicit **Riskiest Assumption**, and **sequential 24-72h binary Pass/Kill gate tests**. |

## 4. Structural Invariants (Declare Before Generating)

Open every analysis by stating the enforced invariants:

1. **Scope Gate:** Real system-level failure or high-stakes architecture; micro-overkill explicitly refused.
2. **CRT:** Present-tense `[FACT]` UDEs with sources; sufficiency-tested `IF ... THEN ...` links with explicit **`AND`-gates**; acyclic tree; converges to **ONE** Core Constraint and **ONE** Single Leverage Injection.
3. **CLD:** Measurable **stock/rate noun** variables only (no bare imperative verbs); explicit `+`/`-` polarity and `||` delays; every loop genuinely closed and parity-verified (**even/zero `-` = Reinforcing `R`**, **odd `-` = Balancing `B`**); archetype named.
4. **STPA *(when applicable)*:** Strict traceability `Losses (L) <- Hazards (H) <- UCAs across ALL 4 guidewords (Not Providing / Providing / Too Early-Late-Wrong Order / Stopped Too Soon-Applied Too Long) <- Process-Model & Feedback Flaws -> Mechanical Code/Config Controls`.
5. **OST *(when applicable)*:** Exactly **ONE** measurable Outcome -> pain-based Opportunities (never disguised features) -> **>= 2 Solutions per Opportunity** -> named **Riskiest Assumption** + **sequential 24-72h Gate Tests** with binary Pass/Kill thresholds (never build Gate 2 before Gate 1 passes).

## 5. Execution Blueprint

### Phase 1 — Goldratt Current Reality Tree (CRT)
1. List 3-6 observable, dated `[FACT]` UDEs.
2. Test every arrow `A -> C` for sufficiency: *"Does `A` alone guarantee `C`?"* If not, add co-cause `B` via an explicit **`AND (A + B)`** gate.
3. Trace downward to **ONE Core Constraint** driving `>= 70%` of UDEs and specify **ONE Single Leverage Injection** that does not violate higher-order safety, cash, or compliance constraints.

### Phase 2 — System Dynamics Causal Loop Diagram (CLD)
1. Name every node as a directional stock or rate noun (e.g., *Defect Escape Rate*, *Review Queue Depth*, *Context Noise* — never bare verbs like *Fix Bug*).
2. Sign every edge `(+)` or `(-)` and mark meaningful lags `(||)`.
3. Verify every loop is **genuinely closed** (final edge returns to the starting node) and verify sign parity (`even '-' = R`, `odd '-' = B`). Name the archetype and specify which edge the Leverage Injection breaks or reverses.

### Phase 3 — MIT STAMP / STPA *(SRE, Infra, Security, AI-Agent Loops)*
1. Separate **Losses (`L1..n`)** from **Hazards (`H1..n`)** with explicit `H -> L` links.
2. Map the **Control Structure**: `Supervisor -> Controller (Process Model + Algorithm) -> Safety Interlocks -> Controlled Process <- Feedback Channels`.
3. Evaluate **ALL 4 UCA Guidewords** for every critical Control Action:
   - `not_providing`: Not providing the control action causes a hazard.
   - `providing`: Providing the control action causes a hazard.
   - `timing_order`: Provided too early, too late, or out of sequence.
   - `duration`: Stopped too soon or applied too long.
4. Identify the **Process-Model Flaw** or **Missing Feedback Channel** (especially when every script exited `0`) and specify a **mechanical code/config safety control** — never a prose-only reminder.

### Phase 4 — Assumption-Gated Opportunity Solution Tree (OST)
1. **Outcome:** Exactly 1 measurable target with metric and horizon.
2. **Opportunities:** Unmet pains or friction points — never disguised solutions (*bad: "Build sync daemon"*; *good: "Reviewers cannot see the last outbound payload before approving"*).
3. **Solutions:** At least 2 distinct options per Opportunity (include a `$0`/low-effort baseline alongside any engineered build).
4. **Gate Tests:** Name the **Riskiest Assumption** and define sequential 24-72h falsifiable tests with binary **PASS / KILL** criteria.

## 6. Deterministic Validation & Repair Table

When the `validate_rca_invariants` MCP tool is available, run it on your structured CRT/CLD/STPA/OST payload before final delivery. Always include a final validation table and repair any `FAIL` row before responding:

| Layer | Invariant Checked | Proof / Evidence | Status |
|---|---|---|---|
| **Scope Gate** | System-level scope confirmed; no micro-overkill | System boundary named | PASS |
| **Grounding** | UDEs backed by primary-source `[FACT]` tags | Sources cited | PASS |
| **CRT** | Explicit `AND`-gates; 1 Core Constraint; 1 Leverage Injection | Gates & constraint listed | PASS |
| **CLD** | Stock/rate nouns; closed loops; `-` parity (`even=R`, `odd=B`) | Edge signs counted | PASS |
| **STPA** | `L <- H <-` all 4 UCA guidewords `<-` Process-Model flaw `->` code control | UCAs & control cited | PASS / N/A |
| **OST** | 1 Outcome; pain Opportunities; >=2 Solutions; binary Pass/Kill gate | Gate 1 criteria cited | PASS / N/A |
| **Repair Log** | Violations caught and fixed prior to delivery | Repairs or `None` | PASS |
