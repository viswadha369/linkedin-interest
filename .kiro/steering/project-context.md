---
inclusion: always
---

# Project context: linkedin-interest

Read this before working on the project. It records the current state and the
planned next tool so a new machine or a new agent session does not need to
rediscover it.

## What exists

- `interest.py`: opens `https://www.linkedin.com/company/<slug>/jobs/` for each
  slug in `companies.txt` and clicks **I'm interested** on the "Interested in
  working with us in the future?" card. Logs `slug,status` to `results.csv` and
  screenshots to `shots/`.
  - Current settings at the top of the file: `MAX_PER_RUN = 60`,
    `MIN_DELAY, MAX_DELAY = 20, 45` seconds, `START_FROM` (a slug to resume from;
    set to `""` to start at the top). The README still says 25 and 30-90 s.
  - Statuses: `clicked`, `already_interested`, `reverted_toggle` (count as done
    and are skipped on re-run), `no_card`, `no_button`, `clicked_unconfirmed`,
    `error: ...`.
- `resolve.py`: `python resolve.py <names_file>` searches LinkedIn for each
  company name, takes the first company result, writes `name,slug` to
  `resolved.csv` and appends new slugs to `companies.txt`. Delays 4-9 s.
- Name lists (committed): `companies_all_names.txt` (union),
  `companies_india_names.txt`, `companies_screener_names.txt`.
- Both scripts use Playwright with installed Chrome (`channel="chrome"`) and a
  persistent login profile at `~/.linkedin-profile`.

## Setting up on a new machine

- `companies.txt`, `resolved.csv`, `results.csv`, `shots/`, `debug/` are
  git-ignored, so they do not come with a clone. Either copy them from the old
  machine, or rebuild `companies.txt` with
  `python resolve.py companies_all_names.txt` (about 695 slugs on the original
  machine).
- Without the old `results.csv`, `interest.py` will revisit companies already
  done. Copy it over to avoid that.
- First run asks you to log in to LinkedIn in the opened Chrome window.

## Planned next tool: rank.py (not built yet)

Goal: order `companies.txt` by how actively each company is hiring, so
`interest.py` handles the most active hirers first.

Plan:
1. For each slug in `companies.txt`, open the LinkedIn job search filtered by
   that company and location India (and optionally worldwide).
2. Read the "N results" count from the page.
3. Write `hiring_rank.csv` with columns `slug, india_jobs, total_jobs`, sorted
   from most to fewest jobs.
4. Optionally rewrite `companies.txt` in that order.

Notes:
- The job search filter needs the company's numeric LinkedIn ID (`f_C=`), not
  the slug. The script will need to look it up from the company page first.
- Expect about 10-15 s per company, so 2-3 hours for the full list. Run it after
  `resolve.py`. Keep random delays; it adds LinkedIn page views, with the same
  account-restriction risk as the other scripts.
- Open job count is a rough proxy: some companies post the same role many times
  and some recruit off LinkedIn.
- Follow the existing style: same `PROFILE_DIR`, `launch_persistent_context`
  with `channel="chrome"`, append-and-flush CSV so a stopped run can resume.

Other hiring signals considered (not planned):
- LinkedIn Premium Insights tab (`/company/<slug>/insights/`): employee growth
  over 6 months and 1 year, hiring by department. Premium only.
- Naukri.com company pages: open jobs in India. Their ToS discourage scraping.
- LinkedIn Top Companies India: yearly list of about 25 companies.
- layoffs.fyi: companies cutting staff; useful to push them down the list.

Open questions to answer before building rank.py:
1. Rank by India jobs, worldwide jobs, or both?
2. Reorder `companies.txt` automatically, or only produce the CSV for review?
3. Filter by role (for example only "Software Engineer") for a more relevant
   ranking?
