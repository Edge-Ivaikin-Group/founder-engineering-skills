"""Unit tests, MCP protocol checks, skill validation, and security/hygiene audit."""
from __future__ import annotations

import ast
import io
import json
import re
import sys
import unittest
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

import mcp_server  # noqa: E402

CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
LOCAL_HOME_PATH_RE = re.compile(r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|[A-Za-z]:\\Users\\)")
PRIVATE_RULE_ID_RE = re.compile(r"\bR-[0-9]{3}\b")
RU_DOMAIN_RE = re.compile(r"\b[a-z0-9][a-z0-9-]*\.ru\b", re.IGNORECASE)

ALLOWED_SERVER_STDLIB_IMPORTS = frozenset({"__future__", "json", "math", "pathlib", "re", "sys", "typing"})
FORBIDDEN_BUILTIN_CALLS = frozenset({"eval", "exec", "compile", "__import__"})
FORBIDDEN_ATTR_CALLS = frozenset({"system", "popen", "eval", "exec", "__import__"})


def _sample_candidate(name: str, **overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "name": name,
        "imp": 8,
        "fin": 8,
        "long_term": 8,
        "unlocks_best": 8,
        "multi_solve": 7,
        "unblocked": 9,
        "cheap": 9,
        "no_attempt_risk": 9,
        "clear_action": 9,
        "p_success": 8,
        "easy": 8,
        "strengths": 9,
        "passion": 8,
        "urgent": 8,
        "effort_hours": 1.0,
    }
    base.update(overrides)
    return base


class TestMcpProtocol(unittest.TestCase):
    def test_initialize_and_notification_and_ping_over_stdio(self) -> None:
        requests = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "ping"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
        ]
        stdin_buf = io.StringIO("\n".join(json.dumps(r) for r in requests) + "\n")
        stdout_buf = io.StringIO()

        exit_code = mcp_server.run_stdio(stdin_buf, stdout_buf)
        self.assertEqual(exit_code, 0)

        responses = [json.loads(line) for line in stdout_buf.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(responses), 3)

        init_resp, ping_resp, list_resp = responses
        self.assertEqual(init_resp["id"], 1)
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "founder-engineering-skills")
        self.assertEqual(init_resp["result"]["protocolVersion"], "2025-03-26")

        self.assertEqual(ping_resp, {"jsonrpc": "2.0", "id": 2, "result": {}})

        tools = list_resp["result"]["tools"]
        tool_names = [t["name"] for t in tools]
        self.assertEqual(tool_names, ["score_decisions", "validate_rca_invariants", "list_founder_skills"])
        for tool in tools:
            self.assertEqual(tool["annotations"]["readOnlyHint"], True)
            self.assertEqual(tool["annotations"]["destructiveHint"], False)
            self.assertEqual(tool["annotations"]["idempotentHint"], True)
            self.assertEqual(tool["annotations"]["openWorldHint"], False)
            self.assertEqual(tool["inputSchema"]["type"], "object")
            self.assertIn("additionalProperties", tool["inputSchema"])

    def test_tools_call_list_founder_skills(self) -> None:
        resp = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 10,
                "method": "tools/call",
                "params": {"name": "list_founder_skills", "arguments": {}},
            }
        )
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        data = resp["result"]["structuredContent"]
        self.assertEqual(data["skill_count"], 3)
        names = [s["name"] for s in data["skills"]]
        self.assertEqual(
            names,
            ["crt-cld-stpa-root-cause", "kelly-decision-engine", "method-validator"],
        )


class TestScoreDecisionsTool(unittest.TestCase):
    def test_gates_cash_half_life_barbell_and_budget_packing(self) -> None:
        payload = {
            "budget_hours": 3.0,
            "used_long_pct": 15.0,
            "barbell_cap_pct": 15.0,
            "candidates": [
                _sample_candidate("Fix prod billing outage", p0_mine=True, effort_hours=0.5),
                _sample_candidate(
                    "Close signed enterprise renewal",
                    fin=10,
                    urgent=10,
                    ttc_days=3,
                    collection_q=0.95,
                    asset_type="repeatable",
                    diversification="new_independent_payer",
                    effort_hours=1.5,
                ),
                _sample_candidate(
                    "Ship reusable SDK asset",
                    fin=8,
                    urgent=6,
                    ttc_days=14,
                    asset_type="owned_asset",
                    diversification="independent_global_asset",
                    effort_hours=1.5,
                ),
                _sample_candidate(
                    "Speculative 120-day R&D moonshot",
                    ttc_days=120,
                    effort_hours=2.0,
                ),
                _sample_candidate("Over-leveraged bet", kelly_ok=False, effort_hours=1.0),
                _sample_candidate("Bluff client on SLA", reputation_or_bluff_risk=True, effort_hours=0.5),
            ],
        }
        resp = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 20,
                "method": "tools/call",
                "params": {"name": "score_decisions", "arguments": payload},
            }
        )
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        res = resp["result"]["structuredContent"]

        self.assertEqual(res["summary"]["p0_count"], 1)
        self.assertEqual(res["p0_mines"][0]["name"], "Fix prod billing outage")

        by_name = {item["name"]: item for item in res["ranked_actions"]}
        self.assertEqual(res["ranked_actions"][0]["name"], "Close signed enterprise renewal")
        self.assertTrue(by_name["Close signed enterprise renewal"]["slot_fit"].startswith("FIT"))
        self.assertEqual(by_name["Ship reusable SDK asset"]["slot_fit"], "DISPLACES_TOP")
        self.assertTrue(by_name["Speculative 120-day R&D moonshot"]["route"].startswith("AI_BACKGROUND"))
        self.assertEqual(by_name["Over-leveraged bet"]["score"], 0.0)
        self.assertEqual(by_name["Over-leveraged bet"]["route"], "KELLY-VETO -> Redesign cheaper")
        self.assertEqual(by_name["Bluff client on SLA"]["score"], 0.0)
        self.assertEqual(by_name["Bluff client on SLA"]["route"], "REJECT/REDESIGN")

    def test_cash_half_life_and_success_side_harm(self) -> None:
        near = _sample_candidate("Near cash", ttc_days=0, collection_q=1.0)
        far = _sample_candidate("Delayed cash", ttc_days=60, collection_q=0.8)
        harmful = _sample_candidate(
            "High success-side harm",
            ttc_days=0,
            p_harm_if_success=0.8,
            harm_severity=8.0,
            harm_irreversibility=2.0,
        )
        res = mcp_server.score_decisions({"candidates": [near, far, harmful]})
        by_name = {x["name"]: x for x in res["ranked_actions"]}
        self.assertGreater(by_name["Near cash"]["score"], by_name["Delayed cash"]["score"])
        self.assertGreater(by_name["Near cash"]["score"], by_name["High success-side harm"]["score"])
        self.assertLess(by_name["High success-side harm"]["harm_factor"], 0.65)


class TestValidateRcaInvariantsTool(unittest.TestCase):
    def test_valid_full_crt_cld_stpa_ost_passes(self) -> None:
        valid_payload = {
            "scope": {
                "is_reversible_zero_cost_micro_step": False,
                "elevated_to_system": True,
                "system_name": "Deployment Approval & Safety Control Loop",
            },
            "crt": {
                "udes": [
                    {"id": "UDE-1", "text": "Silent config drift hits prod weekly", "evidence_tag": "FACT", "source": "incident-log-2026-10"},
                    {"id": "UDE-2", "text": "Rollback time exceeds 45m", "evidence_tag": "FACT", "source": "pagerduty-q4"},
                ],
                "and_gates": [
                    {"inputs": ["Missing schema diff check", "Shared mutable prod env"], "output": "Silent prod regression"},
                ],
                "core_constraints": ["No automated pre-deploy contract verification gate"],
                "single_leverage_injection": "Add deterministic contract-diff gate blocking CI merge on drift",
            },
            "cld": {
                "variables": ["Config Drift Rate", "Incident Volume", "Firefighting Hours", "Automation Coverage"],
                "loops": [
                    {
                        "name": "R1_Firefighting_Trap",
                        "declared_type": "R",
                        "edges": [
                            {"from": "Config Drift Rate", "to": "Incident Volume", "polarity": "+"},
                            {"from": "Incident Volume", "to": "Firefighting Hours", "polarity": "+"},
                            {"from": "Firefighting Hours", "to": "Automation Coverage", "polarity": "-"},
                            {"from": "Automation Coverage", "to": "Config Drift Rate", "polarity": "-"},
                        ],
                    },
                    {
                        "name": "B1_Gate_Feedback",
                        "declared_type": "B",
                        "edges": [
                            {"from": "Config Drift Rate", "to": "Automation Coverage", "polarity": "+"},
                            {"from": "Automation Coverage", "to": "Config Drift Rate", "polarity": "-"},
                        ],
                    },
                ],
            },
            "stpa": {
                "losses": ["L1: Customer data unavailability"],
                "hazards": [{"id": "H1", "description": "Unvalidated config promoted to prod", "links_to_losses": ["L1"]}],
                "ucas": [
                    {"action": "Block deploy", "guideword": "not_providing", "hazard_refs": ["H1"]},
                    {"action": "Approve deploy", "guideword": "providing", "hazard_refs": ["H1"]},
                    {"action": "Run migration", "guideword": "timing_order", "hazard_refs": ["H1"]},
                    {"action": "Hold canary", "guideword": "duration", "hazard_refs": ["H1"]},
                ],
                "process_model_flaws": ["CI script assumed exit 0 implied schema compatibility"],
                "mechanical_controls": ["CI schema-contract verifier fails build non-zero on incompatible diff"],
            },
            "ost": {
                "outcomes": ["Zero config-drift production incidents over 30 days"],
                "opportunities": [
                    {
                        "id": "OPP-1",
                        "statement": "Engineers cannot see breaking schema diffs before merge",
                        "solutions": ["Zero-cost PR checklist template", "Deterministic CI contract-diff check"],
                    }
                ],
                "riskiest_assumption": "Contract diff catches >=90% of historical drift incidents without false positives",
                "gate_tests": [
                    {
                        "name": "Gate-1 Replay Audit",
                        "horizon_hours": 24,
                        "pass_criteria": "Catches >=9/10 past incidents with 0 false blocks on last 20 PRs",
                        "kill_criteria": "Misses >2/10 incidents or blocks >2 valid PRs",
                    }
                ],
            },
        }
        resp = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 30,
                "method": "tools/call",
                "params": {"name": "validate_rca_invariants", "arguments": valid_payload},
            }
        )
        assert resp is not None
        self.assertFalse(resp["result"]["isError"])
        res = resp["result"]["structuredContent"]
        self.assertTrue(res["passed"], f"Unexpected violations: {res['violations']}")
        self.assertEqual(res["violations"], [])

    def test_catches_structural_violations_across_all_layers(self) -> None:
        broken_payload = {
            "scope": {"is_reversible_zero_cost_micro_step": True, "elevated_to_system": False},
            "crt": {
                "udes": [{"id": "UDE-1", "text": "Slow builds", "evidence_tag": "HYPOTHESIS"}],
                "and_gates": [],
                "core_constraints": ["Constraint A", "Constraint B"],
                "single_leverage_injection": "",
            },
            "cld": {
                "variables": ["Fix bug", "Incident Rate"],
                "loops": [
                    {
                        "name": "Broken_Loop",
                        "declared_type": "R",
                        "edges": [
                            {"from": "A", "to": "B", "polarity": "+"},
                            {"from": "B", "to": "C", "polarity": "-"},
                        ],
                    }
                ],
            },
            "stpa": {
                "losses": ["L1"],
                "hazards": [{"id": "H1", "description": "Bad state", "links_to_losses": ["L1"]}],
                "ucas": [{"action": "Deploy", "guideword": "providing", "hazard_refs": ["H1"]}],
                "process_model_flaws": [],
                "mechanical_controls": [],
            },
            "ost": {
                "outcomes": ["Outcome 1", "Outcome 2"],
                "opportunities": [
                    {"id": "O1", "statement": "Build sync daemon", "solutions": ["Only one solution"]}
                ],
                "riskiest_assumption": "",
                "gate_tests": [{"name": "Slow test", "horizon_hours": 120, "pass_criteria": "Works", "kill_criteria": ""}],
            },
        }
        res = mcp_server.validate_rca_invariants(broken_payload)
        self.assertFalse(res["passed"])
        violated_keys = {(v["section"], v["invariant"]) for v in res["violations"]}
        self.assertIn(("scope", "micro_scope_refusal"), violated_keys)
        self.assertIn(("crt", "single_core_constraint"), violated_keys)
        self.assertIn(("crt", "explicit_and_gates"), violated_keys)
        self.assertIn(("cld", "stock_or_rate_noun_variables"), violated_keys)
        self.assertIn(("cld", "loop_closure:Broken_Loop"), violated_keys)
        self.assertIn(("cld", "loop_sign_parity:Broken_Loop"), violated_keys)
        self.assertIn(("stpa", "all_four_uca_guidewords"), violated_keys)
        self.assertIn(("stpa", "process_model_flaw_and_mechanical_control"), violated_keys)
        self.assertIn(("ost", "single_measurable_outcome"), violated_keys)
        self.assertIn(("ost", "pain_opportunities_with_multiple_solutions"), violated_keys)
        self.assertIn(("ost", "fast_binary_pass_kill_gate_tests"), violated_keys)


class TestSkillsAndManifestAndSecurityAudit(unittest.TestCase):
    def test_all_skills_have_valid_frontmatter_and_length_cap(self) -> None:
        skill_files = sorted((PACKAGE_ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(skill_files), 3)
        for path in skill_files:
            content = path.read_text(encoding="utf-8")
            lines = content.splitlines()
            self.assertLessEqual(len(lines), 200, f"{path.name} exceeds 200 lines ({len(lines)})")
            self.assertEqual(lines[0].strip(), "---", f"{path} missing YAML frontmatter start")
            meta = mcp_server._parse_frontmatter(content)
            self.assertTrue(meta.get("name"), f"{path} missing frontmatter 'name'")
            self.assertTrue(meta.get("description"), f"{path} missing frontmatter 'description'")
            self.assertEqual(meta["name"], path.parent.name)

    def test_server_json_manifest_is_valid(self) -> None:
        manifest = json.loads((PACKAGE_ROOT / "server.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["$schema"].startswith("https://static.modelcontextprotocol.io/schemas/"))
        self.assertEqual(manifest["name"], "io.github.Edge-Ivaikin-Group/founder-engineering-skills")
        self.assertLessEqual(len(manifest["description"]), 100)
        self.assertEqual(manifest["repository"]["source"], "github")
        self.assertEqual(
            manifest["repository"]["url"],
            "https://github.com/Edge-Ivaikin-Group/founder-engineering-skills",
        )
        self.assertEqual(manifest["packages"][0]["transport"]["type"], "stdio")

    def test_public_hygiene_english_only_and_zero_private_leaks(self) -> None:
        files = [
            p
            for p in PACKAGE_ROOT.rglob("*")
            if p.is_file()
            and "__pycache__" not in p.parts
            and ".git" not in p.parts
            and not p.name.endswith(".pyc")
            and p.name != ".DS_Store"
        ]
        self.assertGreaterEqual(len(files), 10)
        self.assertTrue((PACKAGE_ROOT / "NOTICE").is_file())
        self.assertTrue((PACKAGE_ROOT / "CITATION.cff").is_file())
        self.assertIn("Apache License", (PACKAGE_ROOT / "LICENSE").read_text(encoding="utf-8"))
        for path in files:
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(PACKAGE_ROOT).as_posix()
            self.assertIsNone(CYRILLIC_RE.search(text), f"Non-English Cyrillic found in {rel}")
            self.assertIsNone(LOCAL_HOME_PATH_RE.search(text), f"Local home path found in {rel}")
            self.assertIsNone(PRIVATE_RULE_ID_RE.search(text), f"Private rule ID found in {rel}")
            self.assertIsNone(RU_DOMAIN_RE.search(text), f"Regional .ru domain found in {rel}")

    def test_mcp_server_security_grade_a_ast_audit(self) -> None:
        source = (PACKAGE_ROOT / "mcp_server.py").read_text(encoding="utf-8")
        tree = ast.parse(source, filename="mcp_server.py")

        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
            elif isinstance(node, ast.Call):
                func = node.func
                if isinstance(func, ast.Name):
                    self.assertNotIn(func.id, FORBIDDEN_BUILTIN_CALLS, f"Forbidden call {func.id} in mcp_server.py")
                elif isinstance(func, ast.Attribute):
                    self.assertNotIn(func.attr, FORBIDDEN_ATTR_CALLS, f"Forbidden attr call {func.attr} in mcp_server.py")

        unexpected_imports = imported - ALLOWED_SERVER_STDLIB_IMPORTS
        self.assertEqual(unexpected_imports, set(), f"Unexpected imports in mcp_server.py: {unexpected_imports}")


if __name__ == "__main__":
    unittest.main()
