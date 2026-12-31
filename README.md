# Founder Engineering Skills & Deterministic Agent Governance MCP

> **LLMs don't fail because they lack intelligence — they fail because nobody enforces method invariants or closed-loop control.**

Battle-tested **Agent Skills** (`agentskills.io` `SKILL.md` standard) paired with a **zero-dependency, stateless, read-only Python MCP server** (`mcp_server.py`) by **Timothy Ivaikin** / [Edge Ivaikin Group](https://edgeivaikin.com/).

- **Canonical Prior-Art Architecture Essay (Published 2026-12-31):** [Deterministic Agent Governance: Closed-Loop Control, Invariant-Enforced Skills, and Kelly-Safe Decision Engines](https://edgeivaikin.com/articles/deterministic-agent-governance/)
- **License & IP Attribution:** `Apache-2.0` with mandatory [`NOTICE`](NOTICE) attribution, patent-retaliation clause (Section 3), and [`CITATION.cff`](CITATION.cff).

### Why This Exists (Naive AI Agent vs. Deterministic Agent Governance)

| Failure Mode | Typical Prompt-Only AI Agent | Deterministic Agent Governance (This Repo) |
|---|---|---|
| **Root-Cause Analysis** | Linear "5 Whys" theatre — picks one story, misses joint causes and loops | **Goldratt CRT `AND`-gates + CLD loop-parity math + MIT STPA 4 UCA guidewords + Assumption-Gated OST** — audited by code (`validate_rca_invariants`) |
| **Analytical Frameworks** | Imitates SWOT / Premortem / Decision Matrix layout while breaking logic | **Declare Invariants -> Generate -> Validate -> Repair/Refuse** (`method-validator`) |
| **Founder / CTO Priorities** | Uncalibrated mental math, double-counted scores, micro-task bias | **4-block geometric Kelly-safe (`P(ruin)=0`) + Cash Half-Life (`2^(-TTC/30)`) + Barbell 85/15** (`score_decisions`) |
| **Supply-Chain Security** | Unaudited scripts with shell/network side effects | **Zero third-party deps, zero network/shell calls, `readOnlyHint: true`, AST-verified Security Grade A** |

This package gives coding agents both the **instructional protocols** (`SKILL.md`) and **deterministic code verifiers** (`mcp_server.py`) to close those failure modes.

---

## What Is Inside

### 1. Three Agent Skills (`SKILL.md` Standard)

Compatible with **Claude Code**, **OpenAI Codex**, **Cursor**, **Gemini CLI**, and **Antigravity**:

| Skill | Path | Purpose |
|---|---|---|
| `crt-cld-stpa-root-cause` | `skills/crt-cld-stpa-root-cause/SKILL.md` | Goldratt Current Reality Tree (CRT) + System Dynamics Causal Loop Diagram (CLD) + MIT STAMP/STPA (for SRE, security, and AI control loops) + Assumption-Gated Opportunity Solution Tree (OST). |
| `method-validator` | `skills/method-validator/SKILL.md` | Forces explicit **Declare Invariants -> Generate -> Validate -> Repair/Refuse** on 5 Whys, Premortem, SWOT, Fishbone, OKRs, Decision Matrices, RICE/WSJF, RACI, Cynefin, and formal diagram notations. |
| `kelly-decision-engine` | `skills/kelly-decision-engine/SKILL.md` | Kelly-safe (`P(ruin) = 0`), Expected Leverage, Cash Half-Life (`2^(-TTC/30)`), Opportunity Cost day-budget packing, and Barbell 85/15 portfolio ranking for founders and executives. |

### 2. Zero-Dependency Stateless MCP Server (`mcp_server.py`)

Pure Python 3 (`>=3.10`) stdio JSON-RPC 2.0 server using **only** the Python standard library (`json`, `math`, `pathlib`, `re`, `sys`, `typing`). Every tool declares strict MCP safety annotations (`readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: false`):

| MCP Tool | Read-Only | What It Does |
|---|---|---|
| `score_decisions` | `true` | Deterministic 4-block geometric Kelly-safe decision scorer with Layer-0 ruin veto, Cash Half-Life discount, Success-Side Harm (`SH`), Barbell 85/15 cap, and opportunity-cost day-budget packing. |
| `validate_rca_invariants` | `true` | Deterministic structural auditor for CRT (`[FACT]` UDEs, `AND`-gates, single Core Constraint), CLD (closed loops, `-` sign parity for `R`/`B`), STPA (all 4 mandatory UCA guidewords + mechanical controls), and OST (single outcome, >=2 solutions/opportunity, binary pass/kill gate). |
| `list_founder_skills` | `true` | Returns structured metadata, line counts, and install paths for the bundled `SKILL.md` skills. |

---

## Security & Privacy Posture

- **Zero third-party dependencies** — pure Python standard library only.
- **Zero network calls** — no `urllib`, `http`, `socket`, or external telemetry.
- **Zero shell or dynamic code execution** — no `subprocess`, `os.system`, `eval`, or `exec`.
- **Stateless & read-only** — every MCP tool is annotated `readOnlyHint: true`, `openWorldHint: false`.

---

## Quick Install

### Claude Code

Copy the skills into your Claude Code skills directory and register the local stdio MCP server:

```bash
git clone https://github.com/Edge-Ivaikin-Group/founder-engineering-skills.git
cp -R founder-engineering-skills/skills/* ~/.claude/skills/

claude mcp add founder-engineering-skills -- \
  python3 /path/to/founder-engineering-skills/mcp_server.py
```

### Cursor

1. Copy `skills/*` into `.cursor/skills/` (project) or `~/.cursor/skills/` (global).
2. Add the MCP server to `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "founder-engineering-skills": {
      "command": "python3",
      "args": ["/path/to/founder-engineering-skills/mcp_server.py"]
    }
  }
}
```

### OpenAI Codex

1. Copy `skills/*` into `~/.codex/skills/`.
2. Add the MCP server to `~/.codex/config.toml`:

```toml
[mcp_servers.founder-engineering-skills]
command = "python3"
args = ["/path/to/founder-engineering-skills/mcp_server.py"]
```

### Official MCP Registry (`registry.modelcontextprotocol.io`)

This repository ships a schema-compliant `server.json` manifest targeting namespace `io.github.edge-ivaikin-group/founder-engineering-skills`. Once published to PyPI and indexed in the Official MCP Registry, clients supporting `uvx` can launch it directly:

```bash
uvx --from founder-engineering-skills founder-engineering-skills-mcp
```

---

## Verification & Tests

Run the full unit test, MCP protocol, skill frontmatter, and security audit suite with zero external test dependencies:

```bash
python3 -m unittest discover -s tests -v
```

---

## Attribution, Citation & License

Licensed under the **[Apache License 2.0](LICENSE)** with mandatory **[NOTICE](NOTICE)** attribution (Section 4(d)) and an explicit patent-retaliation clause (Section 3).

- **Author & Architect:** Timothy Ivaikin ([ivaikin.com](https://ivaikin.com/)) · [Edge Ivaikin Group](https://edgeivaikin.com/)
- **Canonical Prior-Art Essay (`2026-12-31`):** [Deterministic Agent Governance](https://edgeivaikin.com/articles/deterministic-agent-governance/)
- **Citation Metadata:** [`CITATION.cff`](CITATION.cff)
- **Enterprise Engineering & Delivery Recovery:** [CRM & Portal Recovery](https://edgeivaikin.com/services/crm-portal-recovery/) · [AI & MCP Integration](https://edgeivaikin.com/services/ai-mcp-integration/)
