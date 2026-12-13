# claimpilot-mcp: Stage 2, Connect

![ci](https://github.com/AndreAnand/claimpilot-mcp/actions/workflows/ci.yml/badge.svg) ![python](https://img.shields.io/badge/python-3.12-blue) ![mcp](https://img.shields.io/badge/MCP-read--only-6f42c1) ![license](https://img.shields.io/badge/license-MIT-green) ![data](https://img.shields.io/badge/data-100%25%20synthetic-orange)

> Part of **[ClaimPilot](https://github.com/AndreAnand/claimpilot-platform)**, a claims-triage copilot built as a Forward Deployed Engineering engagement. Start at the hub for the architecture and the full stack.

Part of **ClaimPilot** (see `claimpilot-platform/docs/PLAN.md`). Two MCP servers connect the copilot to the (simulated) customer systems, **read-only and minimised**.

```text
Claude / agent ──MCP──► claims    (FastMCP)       ──REST──► SinistraNet legacy API
               ──MCP──► warehouse (MCP Toolbox)   ──SQL───► Postgres marts (copilot_readonly)
```

## `claims` server (FastMCP)

| Tool | Returns | Design decision (from discovery) |
|---|---|---|
| `get_claim` | Claim in English, ISO dates, attachment names | Anti-corruption layer; `iban_tiers` dropped |
| `get_policy` | Formula, deductible, options, status | Holder name dropped (not needed for triage) |
| `list_policy_claims` | Recent claims + total | Uses undocumented paginated endpoint (confirmed with "customer") |
| `get_garage` | City, labour rate, approved, capacity | n/a |
| `read_attachment_text` | Text wrapped as `untrusted_content` + `security_flags` | Prompt-injection defence (planted case ST-01) |
| resource `procedure://triage` | The triage procedure (knowledge pack) | Single source of truth for rules |

Built in: input validation (ID patterns), masked errors with short actionable messages, read-only annotations, **audit log** (one JSON line per tool call on stderr), optional bearer-token auth over HTTP (`MCP_AUTH_TOKEN`).

## `warehouse` server (MCP Toolbox for Databases)

`toolbox/tools.yaml` declares three reviewed, parameterised queries (claim history, fraud signals, repair benchmark) on the `marts` schema, run as `copilot_readonly`. **The security team approves a YAML file, not an open SQL capability.** `tests/test_toolbox_policy.py` turns that approval into CI checks: SELECT-only, `marts` only, bound parameters, no literal secrets.

## Verified here

- 15 tests: translation, minimisation, open enums, 404 and outage messages, ID validation, attachment flagging, audit log, SQL policy.
- End to end over HTTP against the live legacy API: auth enforced (401 without a token), the planted injection in `SIN-00000042`'s quote flagged `possible_prompt_injection`.
- Toolbox 1.20 against real Postgres: all three tools answer, and the read-only role is refused on raw tables (`permission denied for table sinistres`).

## Run

```bash
make install
make test
make claims-http          # :8080/mcp  (legacy API must be up)
make warehouse            # :5000/mcp  (Postgres from claimpilot-platform must be up)
make inspect              # MCP Inspector UI
```

In VS Code, `.mcp.json` registers both servers for Claude Code. Open the Claude panel, run `/mcp`, then try:

> *"Triage SIN-00000042: get the claim, the policy, the fraud signals and the repair benchmark, and read the garage quote. Tell me what you'd recommend and why. Flag anything suspicious."*

## Security review

See `claimpilot-platform/docs/security/connector-reviews.md`.
