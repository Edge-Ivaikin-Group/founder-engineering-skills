#!/usr/bin/env python3
"""Zero-dependency, stateless, read-only MCP server for Founder Engineering Skills.

Transport: stdio JSON-RPC 2.0 (newline-delimited JSON).
Stdlib only: json, math, pathlib, re, sys, typing.
All tools declare MCP readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from typing import Any, TextIO

SERVER_INFO = {
    "name": "founder-engineering-skills",
    "version": "1.0.0",
}
DEFAULT_PROTOCOL_VERSION = "2025-03-26"

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}

ASSET_MULTIPLIERS = {
    "one_off": 1.00,
    "repeatable": 1.12,
    "owned_asset": 1.25,
}

DIVERSIFICATION_MULTIPLIERS = {
    "same_single_payer": 1.00,
    "new_independent_payer": 1.15,
    "independent_global_asset": 1.20,
}

REQUIRED_DECISION_FACTORS = (
    "imp",
    "fin",
    "long_term",
    "unlocks_best",
    "multi_solve",
    "unblocked",
    "cheap",
    "no_attempt_risk",
    "clear_action",
    "p_success",
    "easy",
    "strengths",
    "passion",
    "urgent",
)

MANDATORY_STPA_GUIDEWORDS = frozenset(
    {"not_providing", "providing", "timing_order", "duration"}
)

CLD_IMPERATIVE_VERB_RE = re.compile(
    r"^\s*(?:fix|build|deploy|run|send|create|add|remove|write|ship|implement|delete|patch)\b",
    re.IGNORECASE,
)

OST_SOLUTION_DISGUISE_RE = re.compile(
    r"^\s*(?:build|implement|add|create|ship|deploy|launch|integrate|migrate|rewrite)\b",
    re.IGNORECASE,
)

TOOLS: list[dict[str, Any]] = [
    {
        "name": "score_decisions",
        "description": (
            "Deterministically rank concrete executable moves using 4 orthogonal geometric "
            "blocks, Layer-0 ruin/hard-deadline veto (P(ruin)=0), Cash Half-Life 2^(-TTC/30), "
            "Success-Side Harm (SH), Barbell 85/15 long-bet guard, and opportunity-cost day-budget packing."
        ),
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "required": ["candidates"],
            "additionalProperties": False,
            "properties": {
                "candidates": {
                    "type": "array",
                    "minItems": 1,
                    "description": "List of concrete executable candidate moves at the same abstraction altitude.",
                    "items": {
                        "type": "object",
                        "required": ["name", *REQUIRED_DECISION_FACTORS],
                        "additionalProperties": False,
                        "properties": {
                            "name": {"type": "string", "minLength": 1},
                            "imp": {"type": "number", "minimum": 1, "maximum": 10},
                            "fin": {"type": "number", "minimum": 1, "maximum": 10},
                            "long_term": {"type": "number", "minimum": 1, "maximum": 10},
                            "unlocks_best": {"type": "number", "minimum": 1, "maximum": 10},
                            "multi_solve": {"type": "number", "minimum": 1, "maximum": 10},
                            "unblocked": {"type": "number", "minimum": 1, "maximum": 10},
                            "cheap": {"type": "number", "minimum": 1, "maximum": 10},
                            "no_attempt_risk": {"type": "number", "minimum": 1, "maximum": 10},
                            "clear_action": {"type": "number", "minimum": 1, "maximum": 10},
                            "p_success": {"type": "number", "minimum": 1, "maximum": 10},
                            "easy": {"type": "number", "minimum": 1, "maximum": 10},
                            "strengths": {"type": "number", "minimum": 1, "maximum": 10},
                            "passion": {"type": "number", "minimum": 1, "maximum": 10},
                            "urgent": {"type": "number", "minimum": 1, "maximum": 10},
                            "acceptable": {"type": "boolean", "default": True},
                            "readiness": {"type": "number", "minimum": 0, "maximum": 1, "default": 1.0},
                            "kelly_ok": {"type": "boolean", "default": True},
                            "p0_mine": {"type": "boolean", "default": False},
                            "ttc_days": {"type": "number", "minimum": 0, "default": 0.0},
                            "collection_q": {"type": "number", "minimum": 0, "maximum": 1, "default": 1.0},
                            "effort_hours": {"type": "number", "exclusiveMinimum": 0, "default": 0.5},
                            "p_harm_if_success": {"type": "number", "minimum": 0, "maximum": 1, "default": 0.0},
                            "harm_severity": {"type": "number", "minimum": 0, "maximum": 10, "default": 0.0},
                            "harm_irreversibility": {"type": "number", "minimum": 1, "maximum": 3, "default": 1.0},
                            "attempt_harm": {"type": "number", "minimum": 0, "maximum": 30, "default": 0.0},
                            "asset_type": {
                                "type": "string",
                                "enum": ["one_off", "repeatable", "owned_asset"],
                                "default": "one_off",
                            },
                            "diversification": {
                                "type": "string",
                                "enum": [
                                    "same_single_payer",
                                    "new_independent_payer",
                                    "independent_global_asset",
                                ],
                                "default": "same_single_payer",
                            },
                            "altruism_no_roi": {"type": "boolean", "default": False},
                            "relation_above_base": {"type": "boolean", "default": False},
                            "reputation_or_bluff_risk": {"type": "boolean", "default": False},
                            "dumbing_down_risk": {"type": "boolean", "default": False},
                            "anti_perfectionism_ship": {"type": "boolean", "default": False},
                            "is_long_bet": {"type": "boolean"},
                            "enables": {"type": "string", "default": ""},
                        },
                    },
                },
                "budget_hours": {
                    "type": "number",
                    "exclusiveMinimum": 0,
                    "default": 6.0,
                    "description": "Total productive founder/executive hours available in the planning window.",
                },
                "used_long_pct": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100,
                    "default": 0.0,
                    "description": "Percent of personal attention already allocated to long bets (TTC > 60d).",
                },
                "barbell_cap_pct": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 100,
                    "default": 15.0,
                    "description": "Maximum personal attention share for long bets under Barbell 85/15.",
                },
            },
        },
    },
    {
        "name": "validate_rca_invariants",
        "description": (
            "Deterministically validate structural invariants for Goldratt CRT (FACT UDEs, "
            "AND-gates, single Core Constraint), System Dynamics CLD (stock/rate nouns, loop "
            "closure, '-' sign parity for R/B), MIT STAMP/STPA (all 4 UCA guidewords + mechanical "
            "controls), and Assumption-Gated OST (1 outcome, >=2 solutions, binary pass/kill gates)."
        ),
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "scope": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "is_reversible_zero_cost_micro_step": {"type": "boolean", "default": False},
                        "elevated_to_system": {"type": "boolean", "default": False},
                        "system_name": {"type": "string", "default": ""},
                    },
                },
                "crt": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "udes": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["id", "text", "evidence_tag"],
                                "additionalProperties": False,
                                "properties": {
                                    "id": {"type": "string"},
                                    "text": {"type": "string"},
                                    "evidence_tag": {"type": "string", "enum": ["FACT", "HYPOTHESIS"]},
                                    "source": {"type": "string", "default": ""},
                                },
                            },
                        },
                        "and_gates": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["inputs", "output"],
                                "additionalProperties": False,
                                "properties": {
                                    "inputs": {"type": "array", "items": {"type": "string"}},
                                    "output": {"type": "string"},
                                },
                            },
                        },
                        "core_constraints": {"type": "array", "items": {"type": "string"}},
                        "single_leverage_injection": {"type": "string"},
                    },
                },
                "cld": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "variables": {"type": "array", "items": {"type": "string"}},
                        "loops": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["name", "declared_type", "edges"],
                                "additionalProperties": False,
                                "properties": {
                                    "name": {"type": "string"},
                                    "declared_type": {"type": "string", "enum": ["R", "B"]},
                                    "edges": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "required": ["from", "to", "polarity"],
                                            "additionalProperties": False,
                                            "properties": {
                                                "from": {"type": "string"},
                                                "to": {"type": "string"},
                                                "polarity": {"type": "string", "enum": ["+", "-"]},
                                                "delay": {"type": "boolean", "default": False},
                                            },
                                        },
                                    },
                                },
                            },
                        },
                    },
                },
                "stpa": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "losses": {"type": "array", "items": {"type": "string"}},
                        "hazards": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["id", "description", "links_to_losses"],
                                "additionalProperties": False,
                                "properties": {
                                    "id": {"type": "string"},
                                    "description": {"type": "string"},
                                    "links_to_losses": {"type": "array", "items": {"type": "string"}},
                                },
                            },
                        },
                        "ucas": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["action", "guideword", "hazard_refs"],
                                "additionalProperties": False,
                                "properties": {
                                    "action": {"type": "string"},
                                    "guideword": {
                                        "type": "string",
                                        "enum": [
                                            "not_providing",
                                            "providing",
                                            "timing_order",
                                            "duration",
                                        ],
                                    },
                                    "hazard_refs": {"type": "array", "items": {"type": "string"}},
                                },
                            },
                        },
                        "process_model_flaws": {"type": "array", "items": {"type": "string"}},
                        "mechanical_controls": {"type": "array", "items": {"type": "string"}},
                    },
                },
                "ost": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "outcomes": {"type": "array", "items": {"type": "string"}},
                        "opportunities": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["id", "statement", "solutions"],
                                "additionalProperties": False,
                                "properties": {
                                    "id": {"type": "string"},
                                    "statement": {"type": "string"},
                                    "solutions": {"type": "array", "items": {"type": "string"}},
                                },
                            },
                        },
                        "riskiest_assumption": {"type": "string"},
                        "gate_tests": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": [
                                    "name",
                                    "horizon_hours",
                                    "pass_criteria",
                                    "kill_criteria",
                                ],
                                "additionalProperties": False,
                                "properties": {
                                    "name": {"type": "string"},
                                    "horizon_hours": {"type": "number"},
                                    "pass_criteria": {"type": "string"},
                                    "kill_criteria": {"type": "string"},
                                    "depends_on_gate": {"type": "string", "default": ""},
                                },
                            },
                        },
                    },
                },
            },
        },
    },
    {
        "name": "list_founder_skills",
        "description": (
            "Return structured metadata, YAML frontmatter, line counts, and relative install "
            "paths for all bundled Agent Skills (SKILL.md) in this package."
        ),
        "annotations": READ_ONLY_ANNOTATIONS,
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {},
        },
    },
]


def _geometric_mean(values: list[float]) -> float:
    log_sum = sum(math.log(max(0.01, float(v))) for v in values)
    return math.exp(log_sum / len(values))


def _cash_time_factor(ttc_days: float, half_life_days: float = 30.0, collection_q: float = 1.0) -> float:
    clamped_q = max(0.0, min(1.0, float(collection_q)))
    clamped_ttc = max(0.0, float(ttc_days))
    return clamped_q * (2.0 ** (-clamped_ttc / half_life_days))


def _validate_factor(item: dict[str, Any], field: str) -> float:
    if field not in item:
        raise ValueError(f"Candidate '{item.get('name', '<unnamed>')}' is missing required factor '{field}'.")
    val = float(item[field])
    if not (1.0 <= val <= 10.0):
        raise ValueError(f"Factor '{field}' for '{item.get('name', '<unnamed>')}' must be within [1, 10], got {val}.")
    return val


def score_decisions(args: dict[str, Any]) -> dict[str, Any]:
    """Pure stateless Kelly-safe Expected Leverage & Opportunity Cost scorer."""
    candidates = args.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("'candidates' must be a non-empty list of candidate action objects.")

    budget_hours = float(args.get("budget_hours", 6.0))
    if budget_hours <= 0:
        raise ValueError("'budget_hours' must be greater than 0.")
    used_long_pct = float(args.get("used_long_pct", 0.0))
    barbell_cap_pct = float(args.get("barbell_cap_pct", 15.0))

    scored: list[dict[str, Any]] = []
    for raw in candidates:
        if not isinstance(raw, dict):
            raise ValueError("Each candidate must be a JSON object.")
        name = str(raw.get("name", "")).strip()
        if not name:
            raise ValueError("Each candidate must have a non-empty 'name'.")

        factors = {f: _validate_factor(raw, f) for f in REQUIRED_DECISION_FACTORS}

        acceptable = 1.0 if bool(raw.get("acceptable", True)) else 0.0
        readiness = max(0.0, min(1.0, float(raw.get("readiness", 1.0))))
        kelly_ok = 1.0 if bool(raw.get("kelly_ok", True)) else 0.0
        p0_mine = bool(raw.get("p0_mine", False))

        flags: list[str] = []
        leak_mult = 1.0
        if bool(raw.get("reputation_or_bluff_risk", False)):
            acceptable = 0.0
            flags.append("LEAK:REPUTATION_OR_BLUFF")
        if bool(raw.get("altruism_no_roi", False)):
            leak_mult *= 0.25
            flags.append("LEAK:ALTRUISM_NO_ROI")
        if bool(raw.get("relation_above_base", False)):
            leak_mult *= 0.30
            flags.append("LEAK:RELATION_ABOVE_BASE")

        ttc_days = max(0.0, float(raw.get("ttc_days", 0.0)))
        collection_q = max(0.0, min(1.0, float(raw.get("collection_q", 1.0))))
        ctf = _cash_time_factor(ttc_days, half_life_days=30.0, collection_q=collection_q)
        if "ttc_days" in raw or "collection_q" in raw:
            fin_eff = factors["fin"] * (0.5 + 0.5 * ctf)
        else:
            fin_eff = factors["fin"]

        b1 = _geometric_mean(
            [
                factors["imp"],
                fin_eff,
                factors["long_term"],
                factors["unlocks_best"],
                factors["multi_solve"],
            ]
        )
        b2 = _geometric_mean(
            [
                factors["unblocked"],
                factors["cheap"],
                factors["no_attempt_risk"],
                factors["clear_action"],
                factors["p_success"],
                factors["easy"],
            ]
        )
        b3 = _geometric_mean([factors["strengths"], factors["passion"]])
        b4 = factors["urgent"]

        p_harm = max(0.0, min(1.0, float(raw.get("p_harm_if_success", 0.0))))
        harm_sev = max(0.0, min(10.0, float(raw.get("harm_severity", 0.0))))
        harm_irrev = max(1.0, min(3.0, float(raw.get("harm_irreversibility", 1.0))))
        attempt_harm = max(0.0, min(30.0, float(raw.get("attempt_harm", 0.0))))
        sh = p_harm * harm_sev * harm_irrev
        harm_factor = max(0.10, 1.0 - (sh / 30.0) - (attempt_harm / 30.0))

        asset_type = str(raw.get("asset_type", "one_off"))
        if asset_type not in ASSET_MULTIPLIERS:
            raise ValueError(f"Invalid asset_type '{asset_type}' for '{name}'.")
        asset_mult = ASSET_MULTIPLIERS[asset_type]
        if asset_type == "owned_asset":
            flags.append("1->N:OWNED_ASSET")

        quality_mult = 1.0
        if bool(raw.get("dumbing_down_risk", False)):
            quality_mult *= 0.40
            flags.append("QUALITY_FLOOR:DUMBING_DOWN")
        elif bool(raw.get("anti_perfectionism_ship", False)):
            quality_mult *= 1.10
            flags.append("SHIP:ANTI_PERFECTIONISM")

        div_type = str(raw.get("diversification", "same_single_payer"))
        if div_type not in DIVERSIFICATION_MULTIPLIERS:
            raise ValueError(f"Invalid diversification '{div_type}' for '{name}'.")
        div_mult = DIVERSIFICATION_MULTIPLIERS[div_type]
        if div_type != "same_single_payer":
            flags.append(f"DIV:{div_type.upper()}")

        is_long_bet = bool(raw.get("is_long_bet", ttc_days > 60.0))
        barbell_mult = 1.0
        if is_long_bet and used_long_pct >= barbell_cap_pct:
            barbell_mult = 0.50
            flags.append(f"BARBELL>{used_long_pct:.0f}%:AI_BACKGROUND")

        wealth_mult = leak_mult * asset_mult * quality_mult * div_mult * barbell_mult
        score = acceptable * readiness * kelly_ok * b1 * b2 * b3 * b4 * harm_factor * wealth_mult

        effort_hours = max(0.10, float(raw.get("effort_hours", 0.5)))
        score_per_hour = score / max(0.25, effort_hours)

        if acceptable == 0.0:
            route = "REJECT/REDESIGN"
        elif p0_mine:
            route = "P0-MINE (<=10m / Delegate)"
        elif bool(raw.get("dumbing_down_risk", False)):
            route = "RAISE_QUALITY_FLOOR"
        elif bool(raw.get("altruism_no_roi", False)) or bool(raw.get("relation_above_base", False)):
            route = "LEAK_CUT / REFRAME_ROI"
        elif is_long_bet and used_long_pct >= barbell_cap_pct:
            route = f"AI_BACKGROUND (Barbell>{barbell_cap_pct:.0f}%)"
        elif kelly_ok == 0.0:
            route = "KELLY-VETO -> Redesign cheaper"
        elif readiness == 0.0:
            route = "BLOCKED -> Promote prerequisite"
        elif readiness < 1.0:
            route = "PROBE (<=15m)"
        elif factors["strengths"] <= 5.0 and score < 5000.0:
            route = "DELEGATE/AUTOMATE"
        else:
            route = "EXECUTE"

        scored.append(
            {
                "name": name,
                "p0_mine": p0_mine,
                "route": route,
                "score": round(score, 2),
                "score_per_hour": round(score_per_hour, 2),
                "effort_hours": round(effort_hours, 2),
                "is_long_bet": is_long_bet,
                "blocks": {
                    "b1_upside": round(b1, 2),
                    "b2_kelly_now": round(b2, 2),
                    "b3_caliber": round(b3, 2),
                    "b4_window": round(b4, 2),
                },
                "cash_time_factor": round(ctf, 3),
                "harm_factor": round(harm_factor, 3),
                "wealth_mult": round(wealth_mult, 3),
                "flags": flags,
                "enables": str(raw.get("enables", "")),
            }
        )

    p0_mines = [s for s in scored if s["p0_mine"] and s["route"] != "REJECT/REDESIGN"]
    ranked = sorted(
        [s for s in scored if not (s["p0_mine"] and s["route"] != "REJECT/REDESIGN")],
        key=lambda item: (-item["score"], item["name"]),
    )

    used_hours = sum(m["effort_hours"] for m in p0_mines)
    long_bet_hours = 0.0
    for idx, item in enumerate(ranked, start=1):
        item["rank"] = idx
        if (
            item["route"] in ("REJECT/REDESIGN", "LEAK_CUT / REFRAME_ROI", "KELLY-VETO -> Redesign cheaper")
            or item["route"].startswith("AI_BACKGROUND")
        ):
            item["slot_fit"] = "CUT/BG"
            continue
        if used_hours + item["effort_hours"] <= budget_hours + 1e-9:
            used_hours += item["effort_hours"]
            item["slot_fit"] = f"FIT ({used_hours:.2f}/{budget_hours:.2f}h)"
            if item["is_long_bet"]:
                long_bet_hours += item["effort_hours"]
        else:
            item["slot_fit"] = "DISPLACES_TOP"

    return {
        "summary": {
            "budget_hours": round(budget_hours, 2),
            "used_hours": round(used_hours, 2),
            "long_bet_hours": round(long_bet_hours, 2),
            "long_bet_pct": round(100.0 * long_bet_hours / max(0.1, budget_hours), 1),
            "barbell_cap_pct": round(barbell_cap_pct, 1),
            "p0_count": len(p0_mines),
            "ranked_count": len(ranked),
        },
        "p0_mines": p0_mines,
        "ranked_actions": ranked,
    }


def validate_rca_invariants(args: dict[str, Any]) -> dict[str, Any]:
    """Deterministically validate structural invariants for CRT, CLD, STPA, and OST."""
    known_sections = ("scope", "crt", "cld", "stpa", "ost")
    present = [sec for sec in known_sections if args.get(sec) is not None]
    if not present:
        raise ValueError("Provide at least one section to validate: scope, crt, cld, stpa, or ost.")

    checks: list[dict[str, Any]] = []
    violations: list[dict[str, str]] = []
    warnings: list[str] = []

    def record(section: str, invariant: str, passed: bool, detail: str, repair: str = "") -> None:
        checks.append(
            {
                "section": section,
                "invariant": invariant,
                "passed": passed,
                "detail": detail,
            }
        )
        if not passed:
            violations.append(
                {
                    "section": section,
                    "invariant": invariant,
                    "detail": detail,
                    "repair": repair or detail,
                }
            )

    if args.get("scope") is not None:
        scope = args["scope"]
        micro = bool(scope.get("is_reversible_zero_cost_micro_step", False))
        elevated = bool(scope.get("elevated_to_system", False))
        if micro and not elevated:
            record(
                "scope",
                "micro_scope_refusal",
                False,
                "Reversible $0 micro-step was not refused or elevated to an underlying system.",
                "Ship the micro-step directly or elevate scope to the underlying recurring system.",
            )
        else:
            record(
                "scope",
                "micro_scope_refusal",
                True,
                f"Scope gate satisfied (system='{scope.get('system_name', '').strip() or 'confirmed'}').",
            )

    if args.get("crt") is not None:
        crt = args["crt"]
        udes = crt.get("udes") or []
        fact_udes = [u for u in udes if u.get("evidence_tag") == "FACT"]
        unsourced_facts = [u.get("id", "<no-id>") for u in fact_udes if not str(u.get("source", "")).strip()]
        record(
            "crt",
            "fact_udes_grounded",
            len(udes) >= 2 and len(fact_udes) >= 1 and not unsourced_facts,
            (
                f"total_udes={len(udes)}, fact_udes={len(fact_udes)}, "
                f"unsourced_facts={unsourced_facts}"
            ),
            "Provide >=2 UDEs with at least one [FACT] UDE backed by an explicit primary-source citation.",
        )

        gates = crt.get("and_gates") or []
        invalid_gates = [
            idx
            for idx, g in enumerate(gates)
            if len({str(x).strip() for x in (g.get("inputs") or []) if str(x).strip()}) < 2
            or not str(g.get("output", "")).strip()
        ]
        record(
            "crt",
            "explicit_and_gates",
            len(gates) >= 1 and not invalid_gates,
            f"and_gates={len(gates)}, invalid_indices={invalid_gates}",
            "Include at least one explicit AND-gate with >=2 distinct inputs and a non-empty output.",
        )

        constraints = [str(c).strip() for c in (crt.get("core_constraints") or []) if str(c).strip()]
        record(
            "crt",
            "single_core_constraint",
            len(constraints) == 1,
            f"core_constraints_count={len(constraints)}",
            "Theory of Constraints requires converging to exactly ONE active Core Constraint.",
        )

        injection = str(crt.get("single_leverage_injection", "")).strip()
        record(
            "crt",
            "single_leverage_injection",
            bool(injection),
            "present" if injection else "missing",
            "Specify ONE concrete Single Leverage Injection targeting the Core Constraint.",
        )

    if args.get("cld") is not None:
        cld = args["cld"]
        variables = [str(v).strip() for v in (cld.get("variables") or []) if str(v).strip()]
        verb_vars = [v for v in variables if CLD_IMPERATIVE_VERB_RE.search(v)]
        record(
            "cld",
            "stock_or_rate_noun_variables",
            len(variables) >= 2 and not verb_vars,
            f"variables={len(variables)}, verb_like={verb_vars}",
            "Rename verb-like nodes into measurable stock/rate nouns (e.g., 'Defect Escape Rate').",
        )

        loops = cld.get("loops") or []
        if not loops:
            record(
                "cld",
                "closed_loops_present",
                False,
                "No feedback loops provided.",
                "Define at least one genuinely closed Reinforcing (R) or Balancing (B) feedback loop.",
            )
        for loop in loops:
            lname = str(loop.get("name", "<unnamed>"))
            edges = loop.get("edges") or []
            declared = str(loop.get("declared_type", ""))
            closed = len(edges) >= 2 and all(
                str(edges[i].get("to", "")).strip()
                == str(edges[(i + 1) % len(edges)].get("from", "")).strip()
                and bool(str(edges[i].get("from", "")).strip())
                for i in range(len(edges))
            )
            record(
                "cld",
                f"loop_closure:{lname}",
                closed,
                f"edges={len(edges)}, closed={closed}",
                f"Ensure loop '{lname}' has >=2 edges where each edge.to matches the next edge.from cyclically.",
            )

            valid_polarities = all(e.get("polarity") in ("+", "-") for e in edges)
            neg_count = sum(1 for e in edges if e.get("polarity") == "-")
            expected_type = "R" if (neg_count % 2 == 0) else "B"
            parity_ok = closed and valid_polarities and (declared == expected_type)
            record(
                "cld",
                f"loop_sign_parity:{lname}",
                parity_ok,
                f"negative_edges={neg_count}, expected={expected_type}, declared={declared}",
                f"Fix loop '{lname}' polarity or label: {neg_count} '-' edges imply type '{expected_type}'.",
            )

    if args.get("stpa") is not None:
        stpa = args["stpa"]
        losses = [str(x).strip() for x in (stpa.get("losses") or []) if str(x).strip()]
        hazards = stpa.get("hazards") or []
        hazards_linked = bool(hazards) and all(
            bool(str(h.get("id", "")).strip()) and len(h.get("links_to_losses") or []) >= 1
            for h in hazards
        )
        record(
            "stpa",
            "losses_and_hazards_traceability",
            bool(losses) and hazards_linked,
            f"losses={len(losses)}, hazards={len(hazards)}, all_linked={hazards_linked}",
            "Define Losses (L) and Hazards (H) with explicit H -> L traceability links.",
        )

        ucas = stpa.get("ucas") or []
        covered = {str(u.get("guideword", "")) for u in ucas}
        missing_gw = sorted(MANDATORY_STPA_GUIDEWORDS - covered)
        ucas_linked = bool(ucas) and all(len(u.get("hazard_refs") or []) >= 1 for u in ucas)
        record(
            "stpa",
            "all_four_uca_guidewords",
            not missing_gw and ucas_linked,
            f"covered={sorted(covered)}, missing={missing_gw}, all_ucas_linked={ucas_linked}",
            f"Evaluate all 4 STPA UCA guidewords (missing: {missing_gw}) and link each UCA to a Hazard.",
        )

        flaws = [str(x).strip() for x in (stpa.get("process_model_flaws") or []) if str(x).strip()]
        controls = [str(x).strip() for x in (stpa.get("mechanical_controls") or []) if str(x).strip()]
        record(
            "stpa",
            "process_model_flaw_and_mechanical_control",
            bool(flaws) and bool(controls),
            f"process_model_flaws={len(flaws)}, mechanical_controls={len(controls)}",
            "Name at least one controller Process-Model Flaw and one mechanical code/config Safety Control.",
        )

    if args.get("ost") is not None:
        ost = args["ost"]
        outcomes = [str(x).strip() for x in (ost.get("outcomes") or []) if str(x).strip()]
        record(
            "ost",
            "single_measurable_outcome",
            len(outcomes) == 1,
            f"outcomes_count={len(outcomes)}",
            "Scope the Opportunity Solution Tree to exactly ONE measurable root Outcome.",
        )

        opps = ost.get("opportunities") or []
        under_sourced_opps = [
            o.get("id", "<no-id>")
            for o in opps
            if len([s for s in (o.get("solutions") or []) if str(s).strip()]) < 2
        ]
        disguised_opps = [
            o.get("id", "<no-id>")
            for o in opps
            if OST_SOLUTION_DISGUISE_RE.search(str(o.get("statement", "")))
        ]
        record(
            "ost",
            "pain_opportunities_with_multiple_solutions",
            bool(opps) and not under_sourced_opps and not disguised_opps,
            (
                f"opportunities={len(opps)}, fewer_than_2_solutions={under_sourced_opps}, "
                f"disguised_as_solutions={disguised_opps}"
            ),
            "Phrase Opportunities as unmet pains (never feature verbs) and supply >=2 candidate Solutions each.",
        )

        riskiest = str(ost.get("riskiest_assumption", "")).strip()
        record(
            "ost",
            "riskiest_assumption_named",
            bool(riskiest),
            "present" if riskiest else "missing",
            "Explicitly state the single Riskiest Assumption before building downstream infrastructure.",
        )

        gates = ost.get("gate_tests") or []
        invalid_gate_tests = [
            g.get("name", "<unnamed>")
            for g in gates
            if not str(g.get("pass_criteria", "")).strip()
            or not str(g.get("kill_criteria", "")).strip()
            or not (0 < float(g.get("horizon_hours", 0)) <= 72)
        ]
        record(
            "ost",
            "fast_binary_pass_kill_gate_tests",
            bool(gates) and not invalid_gate_tests,
            f"gate_tests={len(gates)}, invalid={invalid_gate_tests}",
            "Provide at least one <=72h falsifiable gate test with explicit binary pass_criteria and kill_criteria.",
        )

    return {
        "passed": len(violations) == 0,
        "checked_sections": present,
        "checks": checks,
        "violations": violations,
        "warnings": warnings,
    }


def _parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if len(lines) < 3 or lines[0].strip() != "---":
        return {}
    meta: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta


def list_founder_skills(_args: dict[str, Any] | None = None) -> dict[str, Any]:
    """Read bundled SKILL.md manifests relative to this repository root."""
    repo_root = Path(__file__).resolve().parent
    skills_dir = repo_root / "skills"
    skills: list[dict[str, Any]] = []
    if skills_dir.is_dir():
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            content = skill_md.read_text(encoding="utf-8")
            meta = _parse_frontmatter(content)
            rel_path = skill_md.relative_to(repo_root).as_posix()
            skills.append(
                {
                    "name": meta.get("name", skill_md.parent.name),
                    "description": meta.get("description", ""),
                    "relative_path": rel_path,
                    "line_count": len(content.splitlines()),
                }
            )
    return {
        "package": SERVER_INFO["name"],
        "version": SERVER_INFO["version"],
        "skill_count": len(skills),
        "skills": skills,
        "install_targets": {
            "claude_code": "~/.claude/skills/",
            "cursor": ".cursor/skills/ or ~/.cursor/skills/",
            "codex": "~/.codex/skills/",
        },
    }


def _dispatch_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "score_decisions":
        return score_decisions(arguments)
    if name == "validate_rca_invariants":
        return validate_rca_invariants(arguments)
    if name == "list_founder_skills":
        return list_founder_skills(arguments)
    raise KeyError(f"Unknown tool: {name}")


def handle_request(request: dict[str, Any]) -> dict[str, Any] | None:
    """Process a single JSON-RPC 2.0 MCP request and return a response dict (or None for notifications)."""
    method = request.get("method")
    req_id = request.get("id")
    params = request.get("params") or {}

    if req_id is None and isinstance(method, str) and method.startswith("notifications/"):
        return None

    if method == "initialize":
        client_version = params.get("protocolVersion")
        protocol_version = client_version if isinstance(client_version, str) and client_version else DEFAULT_PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": protocol_version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tool_name = params.get("name")
        arguments = params.get("arguments") or {}
        if not isinstance(tool_name, str) or not isinstance(arguments, dict):
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": "Invalid tools/call parameters."},
            }
        try:
            payload = _dispatch_tool(tool_name, arguments)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                    "structuredContent": payload,
                    "isError": False,
                },
            }
        except KeyError as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": str(exc)},
            }
        except (TypeError, ValueError) as exc:
            err_payload = {"error": str(exc)}
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(err_payload, indent=2)}],
                    "structuredContent": err_payload,
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio(in_stream: TextIO | None = None, out_stream: TextIO | None = None) -> int:
    """Run the newline-delimited stdio JSON-RPC 2.0 loop."""
    reader = in_stream if in_stream is not None else sys.stdin
    writer = out_stream if out_stream is not None else sys.stdout
    for raw_line in reader:
        line = raw_line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            if not isinstance(request, dict):
                raise ValueError("JSON-RPC request must be a JSON object.")
        except (json.JSONDecodeError, ValueError) as exc:
            response: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
        else:
            response = handle_request(request)

        if response is not None:
            writer.write(json.dumps(response) + "\n")
            writer.flush()
    return 0


def main() -> int:
    return run_stdio()


if __name__ == "__main__":
    raise SystemExit(main())
