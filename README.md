# Portfolio Investigator

Prototype for comparing a portfolio across two dates. Start with holdings
and reported prices in INR, then identify the positions that changed the most.

The first milestone is a reproducible calculation on a small synthetic portfolio.

Run `python backend/eval.py` to check the prototype against the JSON fixture.
The CSV fixture shows the corresponding column layout for file imports.

Start the local API with `python backend/server.py`. The `/api/investigate`
endpoint accepts a JSON body with CSV text in `files`, or `demo: true`.

## Claude analysis

Install `backend/requirements.txt` and configure `backend/.env` using the example.
The investigation sends portfolio information to Anthropic. Use synthetic data
when exploring the tool. Market research depends on Web Search access.
