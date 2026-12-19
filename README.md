# LinkedIn "I'm interested" helper

Opens each company page's Jobs tab in a real Chrome window and clicks
**I'm interested** on the "Interested in working with us in the future?" card.

> **Disclaimer:** Automating LinkedIn may violate LinkedIn's User Agreement and
> can lead to account restrictions. Use at your own risk, on your own account,
> with small batches and long delays. This project is not affiliated with LinkedIn.

## Requirements

- macOS, Linux or Windows
- Python 3.9+
- Google Chrome installed
- A LinkedIn account

## Setup

```bash
git clone https://github.com/<your-username>/linkedin-interest.git
cd linkedin-interest
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The script drives your installed Chrome (`channel="chrome"`), so no browser
download is needed. If you do not have Chrome, run `playwright install chromium`
and remove `channel="chrome"` in `interest.py`.

## Configure companies

```bash
cp companies.example.txt companies.txt
```

Edit `companies.txt`, one company per line. Use the slug or a full URL. The slug
is the part after `/company/` in the LinkedIn URL (for example `rubrik-inc`).

## Run

```bash
source venv/bin/activate
python interest.py
```

1. A Chrome window opens (separate profile, stored in `~/.linkedin-profile`).
2. First run only: log in to LinkedIn (including 2FA), then press Enter in the terminal.
3. The script visits each company's `/jobs/` page, with a random 30-90 s delay between companies.

Settings are at the top of `interest.py`: `MAX_PER_RUN` (default 25), `MIN_DELAY`, `MAX_DELAY`.

## Output

- `results.csv`: `slug,status` per company
- `shots/<slug>.png`: screenshot after each click

| Status | Meaning |
|---|---|
| clicked | Button pressed |
| already_interested | Card present, no "I'm interested" button |
| no_card | Company page has no such card (common) |
| error: ... | Page failed to load or selector failed |

Re-running skips companies already marked `clicked` or `already_interested`.

## Troubleshooting

- **`ERR_SOCKET_NOT_CONNECTED`**: Playwright's bundled Chromium is blocked on some networks. Use installed Chrome (default here).
- **Every row is `no_card` but the card is visible**: LinkedIn changed its markup. Update the selectors in `interest.py`.
- **CAPTCHA or "unusual activity" warning**: stop and wait a few days.
- **Log in again**: delete `~/.linkedin-profile`.

## Privacy

`companies.txt`, `results.csv`, `shots/` and your login profile are git-ignored and stay on your machine.
