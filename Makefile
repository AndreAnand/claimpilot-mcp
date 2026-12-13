TOOLBOX_VERSION ?= 1.20.0
.PHONY: install claims claims-http warehouse inspect test lint

install:
	pip install -e '.[dev]'

claims:        ## claims server over stdio (what Claude Code launches via .mcp.json)
	python -m claimpilot_mcp.claims_server

claims-http:   ## claims server over Streamable HTTP on :8080 (set MCP_AUTH_TOKEN to require a bearer token)
	MCP_TRANSPORT=http python -m claimpilot_mcp.claims_server

warehouse:     ## Toolbox warehouse server on :5000 (needs WAREHOUSE_* env, see .env.example)
	npx -y @toolbox-sdk/server@$(TOOLBOX_VERSION) --config toolbox/tools.yaml --port 5000

inspect:       ## open the MCP Inspector UI against the claims server
	npx -y @modelcontextprotocol/inspector python -m claimpilot_mcp.claims_server

test:          ## unit tests + SQL policy-as-code tests
	pytest -q

lint:
	ruff check .
