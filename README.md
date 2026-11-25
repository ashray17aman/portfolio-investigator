# Portfolio Investigator

**An AI portfolio analyst for CSV snapshots, powered by Claude Agent SDK.**

Upload snapshots from different dates and ask a question like “Which positions drove the biggest change in value, and what public events might help explain it?” Claude chooses which portfolio tools to call, can research relevant public context, and writes a Markdown report. The interface shows the tool calls and results as the investigation runs.

## See it in action

Choose **Explore with sample data** to investigate five years of synthetic holdings and transactions (2020–2024). The demo uses real company symbols with simulated prices and trades. Start with one of these questions.

- Which positions drove the largest change between the two latest snapshots?
- How much of the change came from prices versus quantities?
- What public events are worth researching, and what can the uploaded data actually establish?

## How the AI investigation works

1. **Read the question and investigation procedure.** The backend supplies Claude with a system prompt, a portfolio analysis procedure, and the provenance of the uploaded data.
2. **Call portfolio tools.** Claude can inspect holdings and trades, summarize snapshot values, decompose changes into price and quantity effects, and calculate annual holdings values. Python performs the calculations through five custom Model Context Protocol (MCP) tools.
3. **Research and write.** When Claude Web Search is available, the agent can look up public context and cite sources in its report. The report distinguishes figures calculated from the upload from possible explanations based on external evidence.
4. **Stream the run.** The Python backend sends status updates, public agent messages, tool arguments and results, and SDK-reported usage and cost to the React app via Server-Sent Events (SSE). The Markdown report appears when the run finishes.

| Layer | Implementation |
| --- | --- |
| Interface | React, TypeScript, Vite, and Markdown rendering |
| API | Python HTTP server at `/api/investigate/stream` |
| AI orchestration | [Claude Agent SDK runner](backend/agent/runner.py), [system prompt](backend/agent/prompt.md), and [investigation procedure](backend/agent/portfolio_skill.md) |
| Portfolio tools | [MCP tools](backend/agent/tools.py), [snapshot analysis](backend/analysis.py), and [annual valuation](backend/annual_values.py) |
| Demo | [Five annual CSVs](sample-dataset/) and a [small two-snapshot CSV](sample-data/portfolio.csv) |

## Run locally

Use Python 3.10+, Node.js 22.13+ or 24+, and an Anthropic API key. The commands below use PowerShell from the repository root. On Windows, the Claude SDK also needs Git Bash. If the SDK cannot find it, set `CLAUDE_CODE_GIT_BASH_PATH` to your Git Bash executable before starting the backend.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if (-not (Test-Path backend\.env)) { Copy-Item backend\.env.example backend\.env }
```

Set `ANTHROPIC_API_KEY` in `backend/.env`, then start the backend. The example file provides a configurable `CLAUDE_MODEL`. Environment variables take precedence over the file. Investigations use API credits.

```powershell
.\.venv\Scripts\python.exe backend\server.py
```

In a second terminal, start the frontend and open the local URL printed by Vite.

```powershell
cd frontend
npm ci
npm run dev
```

## CSV format

Upload 1–10 files, each up to 1 MB and 5,000 rows. Include at least two snapshot dates across the upload. This example contains the required columns.

```csv
snapshot_date,symbol,quantity,reported_market_price,currency
2025-03-31,AUTOCO,100,600,INR
2026-03-31,AUTOCO,100,420,INR
```

For files that mix holdings and trades, use `record_type` values `HOLDING` and `TRANSACTION`. Transaction rows use `date`, `type`, `symbol`, `quantity`, `price`, and `currency`. See the [annual fixtures](sample-dataset/) for a working example.

## Checks and AI evaluation

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s backend
.\.venv\Scripts\python.exe backend\eval.py
```

The default evaluation checks portfolio totals and the largest change without calling Claude. Add `--model` to `backend/eval.py` to run a live investigation and a separate model grader using API credits. The grader provides advisory feedback. From `frontend/`, run `npm run build`, `npm run lint`, or `npm run format:check`.

## Data and interpretation

- Changes in snapshot value can include trades. The annual valuation tool calculates XIRR only when complete external cash flows and cash-inclusive valuations are supplied. The demo omits those inputs.
- The prototype uses prices supplied in the CSV. Historical price retrieval, corporate-action adjustments, and independent verification of web citations are outside the current scope.
- The app holds uploaded files and results in memory and sends portfolio details to Anthropic during the investigation. Use the synthetic demo for a walkthrough. Local run logs can contain submitted questions, run status, and usage metadata. Git ignores `backend/.env` and `backend/logs/`.
