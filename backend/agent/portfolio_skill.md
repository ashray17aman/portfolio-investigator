# Portfolio investigation procedure

1. Call `get_holdings` and pass its snapshots unchanged to `calculate_annual_values`. Leave cash flows incomplete unless all external flows and cash-inclusive valuations are explicitly documented. Buys and sells are internal trades.
2. Call `compare_holdings` for the latest pair. When the data shows a materially different largest decline or increase, call it with the corresponding uploaded dates as well. Use its calculated effects and inspect `get_transactions` before explaining quantity changes.
3. Use `WebSearch` for the most relevant real holding and a comparable sector or peer, when available. Keep the query focused on public ticker names, index names and dates. Prefer primary sources and link only the evidence returned by research.
4. Write the Markdown report. Keep the calculations, research and limitations easy to distinguish.
