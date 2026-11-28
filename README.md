# Investment research (public)

Daily, sourced market research for the **Investment Studio** app. It contains **market research only — no personal data**.

- `research/latest.json` — the newest brief (the app downloads this).
- `research/daily/YYYY-MM-DD.json` — every past brief, kept for the track record.
- `report/index.html` — the same brief as a readable page.
- `scripts/` — builds the JSON (all derived numbers computed in code) and renders the report.

Rules every brief follows:
1. Every figure links to the page it came from, with a date. No source → not stated.
2. Key prices are cross-checked with a second source; single-source figures are marked unverified.
3. Each claim is labelled **Fact**, **Analysis** or **View**.
4. Every idea lists the case against it, a risk level and a confidence level. "No trade" is a valid answer.
5. An independent checker re-verifies figures before publishing.
6. Shariah-compliant instruments only.

This is research for information, not personalised financial advice.
