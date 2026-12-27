# AdaptOrch for Claude Code

Submit multi-step tasks to the hosted AdaptOrch service, inspect run receipts and
artifacts, and check your plan and usage from Claude Code. The plugin contains a public
usage skill and configuration for the published remote MCP client, not an orchestration
engine.

## Install

Requires [`uv`](https://docs.astral.sh/uv/) on your `PATH`.

```bash
claude plugin marketplace add dmae97/adaptorch-claude-plugin
claude plugin install adaptorch@adaptorch
```

The plugin in [Adaptorch-MCP](https://github.com/dmae97/Adaptorch-MCP) uses the same
marketplace name, `adaptorch`. Add only one of the two.

This repository is an independently hosted marketplace. An Anthropic directory listing
requires separate review and approval; these instructions do not imply endorsement.

## Configure

Create an account at https://adaptorch.com/app/signup and a service API key at
https://adaptorch.com/app/api-keys. In Claude Code, run
`/plugin configure adaptorch@adaptorch`, then `/reload-plugins`.

- **AdaptOrch API key** authenticates the hosted service. Without it, local tool discovery
  still works, but tool calls return `ADAPTORCH_CONTROL_PLANE_TOKEN is not configured`.
- **Model provider**, **Provider model ID** and **Model-provider API key** are needed
  together for model execution. Use the provider and model identifiers from your
  AdaptOrch dashboard. Leave all three empty for account and existing-run queries.
- Keys are sensitive plugin options. Claude Code keeps them in the macOS Keychain, or on
  other systems in `~/.claude/.credentials.json`, a plain-text file that only your user
  can read. It passes them only to the MCP process environment. Never paste keys into
  chat, tool arguments, committed files or screenshots.

A service key is not a model-provider key. The Free plan covers 30 hosted runs a month and needs no credit card. Each submitted run counts against your plan, and your provider bills model tokens separately. See the [current plans and trial terms](https://adaptorch.com/pricing.txt).

## What it runs

The plugin starts exactly:

```bash
uvx --python 3.12 --from "adaptorch-mcp==0.6.0" adaptorch-mcp-client --transport stdio
```

`uvx` downloads the pinned public client from PyPI, resolves its dependencies and, if
necessary, downloads Python 3.12. No orchestration runs on your machine. The client uses
the `remote` exposure profile and sends tool calls to `https://adaptorch.com/v1/mcp`.
It does not install or import the private engine.

The nine documented tools are `adaptorch_run`, `adaptorch_get_run`, `adaptorch_list_runs`,
`adaptorch_get_artifacts`, `adaptorch_cancel_run`, `adaptorch_capabilities`,
`adaptorch_usage`, `adaptorch_plan_catalog` and `adaptorch_server_metrics`.
The server's advertised tool list and schemas are authoritative.

## Example prompts

- "Show my AdaptOrch plan and remaining usage without starting a run."
- "List my recent AdaptOrch runs and show artifacts for the latest completed run."
- "Submit a small Python function task to AdaptOrch, poll until terminal, and show its
  status and artifacts. Tell me before spending a run; do not claim tests passed unless
  the service returns evidence that they ran."

The first two use read-only queries. The third requires all provider options, uses plan
quota and incurs provider token charges. A completed run or receipt is not a correctness
proof or deployment approval.

## Data handling

The client sends the tool arguments you approve, such as task prompts, context, snippets
and run identifiers, to AdaptOrch over HTTPS. It authenticates with the service key.
The provider key is forwarded for requested model execution, not included in tool
arguments. When you request a model run, the hosted service sends the input needed for
inference to the configured model provider.

AdaptOrch processes account and usage metadata and retains service-side run records and
artifacts according to its retention policy. The plugin itself adds no local datastore;
Claude conversation storage, secure credentials, and the uv package cache still apply.
It adds no hooks, scans no local files and never starts a model run without a user request.
Do not submit secrets or sensitive personal data in task content.

[Claude Code integration guide](https://adaptorch.com/integrations/claude-code/),
[Connection documentation](https://adaptorch.com/mcp-docs),
[Verify AI-generated code](https://adaptorch.com/verify-ai-generated-code/),
[Agent Run Record](https://adaptorch.com/agent-run-record/),
[Interactive demo](https://adaptorch.com/demo/),
[Claude Code Review vs AdaptOrch](https://adaptorch.com/compare/adaptorch-vs-claude-code-review/),
[AI PR review tools hub](https://adaptorch.com/compare/ai-pr-review-tools/),
[llms.txt](https://adaptorch.com/llms.txt),
[AI catalog](https://adaptorch.com/.well-known/ai-catalog.json),
[privacy and deletion requests](https://adaptorch.com/privacy),
[retention](https://adaptorch.com/data-retention),
[terms](https://adaptorch.com/terms). Support: support@classicmate.app (security: security@classicmate.app, [support portal](https://adaptorch.com/support)).

## Troubleshooting

- `uvx` not found: install uv and restart Claude Code with uv on `PATH`.
- Key not configured or HTTP 401: configure the service key and reload the plugin.
- Provider configuration error: set provider, model and key together, or clear all three
  for read-only use. Do not put keys in prompts.
- `Remote MCP request failed` about 10 seconds after a submission: the client stopped
  waiting, but the run may have started. Check your recent runs before you submit again.
- Quota exceeded: check usage and the pricing page instead of retrying a run.

## Maintainer checks

```bash
python3 -m unittest discover -s tests -v
claude plugin validate --strict .
```

`.claude-plugin/icon.png` is a 512 px rendering of the existing AdaptOrch website favicon
at https://adaptorch.com/favicon.svg.

## License

Proprietary. Copyright (c) 2026 ClassicMate. All rights reserved. See [LICENSE](LICENSE).
