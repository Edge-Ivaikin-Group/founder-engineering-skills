---
name: method-validator
description: Invariant-first analytical framework validator that stops LLMs from shipping surface-level 5 Whys, Premortem, SWOT, Fishbone, OKRs, Decision Matrix, RICE/ICE/WSJF, RACI, Cynefin, Theory of Constraints, and formal diagram notations without verifying their underlying structural logic.
---

# Method Validator — Invariants Before Form

## 1. Why This Skill Exists

Autoregressive models generate **locally fluent surface form** by default: numbered lists, `"Why?"` prefixes, 2x2 grids, S/W/O/T headings, and score tables are heavily represented in training data. A framework's **structural invariant** — the logical rule that makes the framework actually work — is NOT enforced automatically by formatting.

Without explicit invariant checking, agents ship confident-looking artifacts that violate the method's core logic, creating false certainty for both author and reader.

## 2. When To Trigger

Trigger automatically whenever producing ANY named analytical framework or formal visual notation:
- `5 Whys`, `Root Cause Analysis (RCA)`, `CRT / CLD / STAMP-STPA / OST`
- `SWOT`, `Fishbone / Ishikawa`, `Premortem`
- `OKRs`, `Decision Matrix`, `RICE`, `ICE`, `WSJF`, `KANO`
- `RACI`, `Cynefin`, `Theory of Constraints`, `Force-Field`, `Wardley Map`, `Gap Analysis`
- `Decision Tree / Idea Maze`
- Formal visual notations: `BPMN 2.0`, `UML (Activity / Sequence / Class / State)`, `SIPOC`, `ER / ERD`, `C4`

If a user requests a named framework not listed here, state its structural invariants explicitly before generating.

## 3. Mandatory Four-Step Workflow

### Step 1 — Declare Invariants
Open the response with an explicit, concise statement of the method's structural invariant(s):

> *"5 Whys requires each step to state what caused the immediately preceding step — a single causal chain, never parallel justifications for the original symptom. Generating now, then validating each link."*

### Step 2 — Generate
Produce the analysis in the requested framework format.

### Step 3 — Validate
Audit every element of your output against every declared invariant in an explicit verification table:

| Element | Claim / Item | Invariant Check | Status |
|---|---|---|---|
| ... | ... | ... | PASS / FAIL |

### Step 4 — Repair or Refuse
- If a check fails due to a drafting error (e.g., an external threat miscategorized as an internal weakness in SWOT), **repair the artifact before delivery** and log the repair.
- If the failure is structural — the method genuinely does not fit the problem — **refuse to fake the framework**, explain why, and switch to an appropriate method.
- Never ship an unvalidated or hand-waved violation.

## 4. Core Structural Invariants Reference

| Method | Structural Invariant | Most Common LLM Violation |
|---|---|---|
| **5 Whys** | Each "Why" answers *what caused the prior step*; single unbroken causal chain. | 5 parallel reasons explaining the original symptom. |
| **SWOT** | S/W strictly internal & controllable; O/T strictly external & environmental. | Listing a competitor's feature as a Weakness. |
| **Fishbone** | Categories are mutually exclusive; sub-branches are causal factors of their branch. | Overlapping branches (e.g., "People" and "Team"). |
| **Premortem** | Assumes failure already occurred at a fixed horizon; every item names a concrete causal mechanism. | Generic risk platitudes with no failure mechanism. |
| **OKRs** | Objectives are qualitative direction; Key Results are measurable, time-bound, binary-evaluable outcomes. | Writing tasks or feature launches as Key Results. |
| **Decision Matrix / RICE / WSJF** | Criteria are orthogonal (independent), explicitly weighted, on a consistent scale. | Correlated criteria silently double-counting the same factor. |
| **RACI** | Exactly ONE `Accountable (A)` per row/deliverable. | Multiple `A` owners or confusing `R` with `A`. |
| **Cynefin** | Domain classification precedes method choice; one primary domain per problem slice. | Selecting a solution before classifying complexity. |
| **Theory of Constraints** | Exactly ONE active system constraint at a time. | Listing "Top 5 bottlenecks" simultaneously. |
| **Force-Field** | Driving and restraining forces act directly along the same change dimension. | Listing neutral background context as forces. |
| **Priority Tiers (Must/Should/Could)** | `Must` = release is invalid or unsafe without it. | Stuffing nice-to-have scope into `Must`. |
| **Wardley Map** | Y-axis = user-anchored value chain; X-axis = evolution stage (Genesis -> Commodity). | Missing evolution axis or unanchored components. |
| **CRT + CLD + STPA + OST** | CRT `AND`-gates + 1 constraint; CLD stock nouns + closed loops + exact `-` parity; STPA all 4 UCA guidewords + code control; OST 1 outcome + >=2 solutions + binary Pass/Kill gate. | Linear chains without `AND`-gates, unclosed CLD branches, wrong `R`/`B` parity, or prose-only safety wishes. |
| **Decision Tree / Idea Maze** | Distinct Decision (`square`, no probabilities), Chance (`circle`, `sum(p) = 1.00`), Terminal (`triangle`, single metric & horizon); hard ruin veto before `max EV`; computed backward induction + sensitivity `p*` + `EVPI`. | Probabilities on controllable choices, `sum(p) != 1`, mixed horizons, or omitting ruin constraints. |
| **BPMN 2.0 / UML / ERD / C4** | True notation primitives (start/end events, typed gateways, swimlanes, lifelines, crow's-foot cardinality, explicit C4 zoom level). | HTML card grids with text arrows falsely labeled "BPMN 2.0" or "UML". |

## 5. Visual Notation Integrity Rule

Never confuse graphic polish with formal notation validity:
1. Render true vector primitives for formal notations (`BPMN 2.0`, `UML`, `ERD`, `C4`, `SIPOC`).
2. Inspect rendered output against every primitive in the table above before delivery.
3. **No false labels:** If a simplified conceptual visual better serves the audience, title it **"Overview Flowchart"** — never label it "BPMN 2.0", "UML", or "ERD".

## 6. Worked Example (5 Whys Violation vs Valid Chain)

**Invalid (Parallel Justifications — FAILS invariant):**
- *Symptom:* Production migration timed out.
- *Why 1:* The table had 40M rows.
- *Why 2:* Deploy ran during peak traffic.
- *Why 3:* Rollback scripts were untested.
*(Each item explains the symptom independently; none causes the previous line.)*

**Valid (Single Causal Chain — PASSES invariant):**
- *Symptom:* Production migration timed out after 30s.
- *Why 1 (caused timeout):* `ALTER TABLE ... ADD COLUMN ... DEFAULT` acquired an exclusive lock blocked behind long-running analytics queries.
- *Why 2 (caused lock contention):* Analytics queries ran directly on the primary OLTP database instead of a read replica.
- *Why 3 (caused primary execution):* The BI connection string was never migrated after the read replica was provisioned.
- *Why 4 (caused missed migration):* Infrastructure provisioning lacks an automated post-deploy connection-routing check.

## 7. High-Stakes Escalation: Adversarial Pair Validation

For irreversible, high-capital, or public-facing analyses, run a second independent reviewer pass (or deterministic MCP verifier such as `validate_rca_invariants`) tasked solely with finding invariant violations, and reconcile every finding before shipping.
