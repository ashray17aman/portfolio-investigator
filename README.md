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

Run `python backend/eval.py` to check the prototype against the JSON fixture.
The CSV fixture shows the corresponding column layout for file imports.

Start the local API with `python backend/server.py`. The `/api/investigate`
endpoint accepts a JSON body with CSV text in `files`, or `demo: true`.
