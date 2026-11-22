# Portfolio Investigator

**An AI portfolio analyst for CSV snapshots, powered by Claude Agent SDK.**

Upload snapshots from different dates and ask a question like “Which positions drove the biggest change in value, and what public events might help explain it?” Claude chooses which portfolio tools to call, can research relevant public context, and writes a Markdown report. The interface shows the tool calls and results as the investigation runs.

## See it in action

Choose **Explore with sample data** to investigate five years of synthetic holdings and transactions (2020–2024). The demo uses real company symbols with simulated prices and trades. Start with one of these questions.

- Which positions drove the largest change between the two latest snapshots?
- How much of the change came from prices versus quantities?
- What public events are worth researching, and what can the uploaded data actually establish?

Run `python backend/eval.py` to check the prototype against the JSON fixture.
The CSV fixture shows the corresponding column layout for file imports.

Start the local API with `python backend/server.py`. The `/api/investigate`
endpoint accepts a JSON body with CSV text in `files`, or `demo: true`.
