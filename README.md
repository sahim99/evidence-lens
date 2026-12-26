# Evidence Lens · Independent benchmark UX concept

A responsive financial-search benchmarking interaction demo. No private OpenFinSearch results, benchmark scores, endpoint identities or production claims are included. The public OpenFinSearch benchmark is referenced as inspiration only; not sponsored by or affiliated with Openbenchmarks.

## Live demo

- [Live Vercel deployment](https://evidence-lens-openfinsearch.vercel.app/)
- [GitHub Pages mirror](https://sahim99.github.io/evidence-lens/)

Both public deployments were verified on 26 December 2026, including the 40-question rank reversal and coverage map. The production Vercel build is connected to this repository.

## Open
Run `python3 -m http.server 8072` from this directory and visit http://localhost:8072, or deploy the four site files (`index.html`, `styles.css`, `model.js`, `app.js`) to a static HTTPS host. No account, external dependencies, backend or API calls.

- Closing prices, synthetic delay slices; same-day SEC; historical single-source / multi-source queries.
- Available scores explicitly state correct and answered counts; coverage is answered relative to the synthetic universe.
- Compare two setups with their own scores or intersect question IDs in the selected slice. Default +5 min intentionally illustrates 60/80 vs 30/60 available and 20/40 vs 26/40 shared, a descriptive rank reversal, not statistical significance.
- SEC A and D have zero shared questions; identical-question mode explicitly abstains.
- Evidence map reveals exactly which fixture outcomes contributed.
- Full-slice cost and median search-call latency remain distinct and do not get reinterpreted as paired-cohort costs.
- Selected dataset, slice, pair and basis restore from a shareable query string.
- Desktop and mobile responsive layout, keyboard focus indicators and reduced-motion media query.

## Verify

```
node tests/model.test.js
python tests/browser_test.py
```

Browser test uses Playwright and Chromium available locally; it runs a temporary HTTP server on loopback. It is not a commercial hosting deployment check.


## Observed QA – 26 December 2026

Desktop (1440×1000) and mobile (390×844) browser tests passed on Chromium: the available/shared ranking reversal and exact 40 shared questions, map details, delay and metric switches, SEC no-overlap abstention, URL reload, historical filters, search, sort and reset. No browser exceptions, outbound requests, or viewport overflow were observed. This is independent AI-assisted concept code, not official OpenFinSearch data or a claim of superior benchmark results.
