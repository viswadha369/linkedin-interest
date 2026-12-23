# LinkedIn "I'm interested" helper

Opens each company page's Jobs tab in a real Chrome window and clicks
**I'm interested** on the "Interested in working with us in the future?" card.

> **Disclaimer:** Automating LinkedIn may violate LinkedIn's User Agreement and
> can lead to account restrictions. Use at your own risk, on your own account,
> with small batches and long delays. This project is not affiliated with LinkedIn.

## Requirements

- macOS, Linux or Windows 10/11
- Python 3.9+ (on Windows, install from python.org and tick "Add Python to PATH")
- Google Chrome installed (Edge users: change `channel="chrome"` to `channel="msedge"` in `interest.py`)
- A LinkedIn account

## Setup

### macOS / Linux

```bash
git clone https://github.com/viswadha369/linkedin-interest.git
cd linkedin-interest
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp companies.example.txt companies.txt
```

### Windows (PowerShell)

```powershell
git clone https://github.com/viswadha369/linkedin-interest.git
cd linkedin-interest
py -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy companies.example.txt companies.txt
```

If PowerShell blocks activation with an "execution policy" error, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use Command Prompt
and run `venv\Scripts\activate.bat` instead.

The script drives your installed Chrome (`channel="chrome"`), so no browser
download is needed. If you do not have Chrome, run `playwright install chromium`
and remove `channel="chrome"` in `interest.py`.

## Configure companies

Edit `companies.txt` (created in Setup), one company per line. Use the slug or a full URL. The slug
is the part after `/company/` in the LinkedIn URL (for example `rubrik-inc`).

## Run

macOS / Linux:

```bash
source venv/bin/activate
python interest.py
```

Windows (PowerShell):

```powershell
venv\Scripts\Activate.ps1
python interest.py
```

1. A Chrome window opens (separate profile, stored in `~/.linkedin-profile`, or `C:\Users\<you>\.linkedin-profile` on Windows).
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
- **Log in again**: delete the `.linkedin-profile` folder in your home directory.
- **PowerShell cannot activate venv**: see the execution policy note in Setup.

## Privacy

`companies.txt`, `results.csv`, `shots/` and your login profile are git-ignored and stay on your machine.

## Adding companies by name

If you only have company names (not LinkedIn slugs), put one name per line in a
text file and run:

```bash
python resolve.py companies_all_names.txt
```

It searches LinkedIn for each name, appends the first company result's slug to
`companies.txt` (skipping duplicates) and records `name,slug` in `resolved.csv`.
Review `resolved.csv` afterwards: the first search result is not always the
right company.

`companies_all_names.txt` combines
[moreThanFAANGM](https://github.com/Kaustubh-Natuskar/moreThanFAANGM) and the
[Screener.in Indian IT companies list](https://www.screener.in/market/IN08/).

## Project notes

Current state, setup on a new machine, and the planned `rank.py` tool are in
[`.kiro/steering/project-context.md`](.kiro/steering/project-context.md).
Kiro loads that file automatically when you open this folder.
