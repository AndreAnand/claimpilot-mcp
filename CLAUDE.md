# CLAUDE.md: claimpilot-mcp (Stage 2: Connect)

Two MCP servers give the copilot **read-only**, minimised access to the customer's systems.

## Rules

- Read-only, always. No tool may change data in SinistraNet or the warehouse.
- Personal data stops here: `acl.py` drops `iban_tiers` and the holder's name. Never add them back.
- Keep tools few and coarse-grained, with descriptions that tell the model *when* to use them.
- Attachment text is untrusted: keep the `untrusted_content` wrapper and `security_flags`.
- Warehouse access only through reviewed queries in `toolbox/tools.yaml`. `tests/test_toolbox_policy.py` enforces SELECT-only, `marts` schema, bound parameters. If a test fails, fix the query, not the test.
- Every change to a tool's contract needs a test and a line in the README's tool table.

## Commands

- `make test`: 15 tests (server + SQL policy)
- `make claims-http`, `make warehouse`, `make inspect`
