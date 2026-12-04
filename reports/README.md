# IMD PICKS – Stage 1 statistics specialist

**Question:** What do the statistics, form, team news, rest and weather say about each of the 14 Premier League and LaLiga fixtures on 5–6 Dec 2026? This is pre-pricing input for later IMD PICKS stages.

**Deliverable:** `reports/specialist-stats.md`. A local copy is also written to `artifacts/specialist-stats.md`, but that folder is not submitted.

**Sources:**
- ESPN public match-summary API.
- ESPN news content API.
- Open-Meteo forecasts.

Every fact carries a source URL and a UTC retrieval or publication time.

**Limits:**
- No odds or prices are included, because this is the stats seat.
- There are no picks, probabilities or EV figures.
- Injury coverage is limited to what the cited articles report.
- There are no lineups or xG data.
- The weather is a forecast.
- The research was done by one agent (Claude Opus 5.5) and has not been independently reviewed.

## Stage 2 markets specialist

**Question:** Which ordinary football markets are publicly observable for the same 14 fixtures, what settlement constraints matter, and which price/movement fields were actually observed?

**Deliverable:** `reports/specialist-markets.md`.

**Limits:** This is a timestamped public-market observation, not a recommendation. It contains no forecast probability, EV, confidence, or pick. Availability to a particular person, opening prices, and price movement are not assumed without evidence; scorer markets are excluded from the usable set because participant status and complete comparable quotes were not verified.
