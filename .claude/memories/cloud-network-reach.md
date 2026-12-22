# What a cloud session's network reaches (for data work)

2026-11-25, PR #283 (backtest data).

- **Yahoo Finance: it varies.** On 2026-11-25 (#283) `query1/query2.finance.yahoo.com` answered 429. On 2026-11-29 (#296) `query2` answered about 850 requests (search and chart, a browser user agent, one about every 0.6 s) with no refusal. On 2026-12-22 it answered about 900 chart requests, three at a time. A small read-only probe can run in a session; a full draw still runs on the server (an owner-started job), since a 429 partway would stop it.
- **raw.githubusercontent.com: yes** (github.com and api.github.com pages: 403). A public repo can be cloned with `git clone --depth 1` after `add_repo`, to see its file names (2026-12-22).
- **Wikipedia: yes, but rate-limited.** `w/api.php` answers 429 from the shared address after a few calls; `w/rest.php/v1/page/<title>` gives the wikitext and its revision id in one call and worked, with a retry honouring `Retry-After`.

**Why:** the item 52 data download had to be designed around it (membership committed to the repo, prices fetched on the server).

**How to apply:** for a task that needs market data, plan for the server or mocked data, but test Yahoo with one `curl` first: when it answers, a probe (industries, a few histories) can settle data questions in the session.
