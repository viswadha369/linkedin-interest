import csv, random, re, time
from pathlib import Path
from playwright.sync_api import sync_playwright

COMPANIES_FILE = "companies.txt"
LOG_FILE = "results.csv"
PROFILE_DIR = str(Path.home() / ".linkedin-profile")  # keeps your login
MAX_PER_RUN = 25
MIN_DELAY, MAX_DELAY = 30, 90  # seconds between companies

def to_jobs_url(line):
    line = line.strip().rstrip("/")
    if line.startswith("http"):
        line = line.split("/company/")[1].split("/")[0]
    return line, f"https://www.linkedin.com/company/{line}/jobs/"

def load_done():
    if not Path(LOG_FILE).exists():
        return set()
    with open(LOG_FILE) as f:
        return {r[0] for r in csv.reader(f) if r and r[1] in ("clicked", "already_interested")}

def main():
    lines = [l for l in Path(COMPANIES_FILE).read_text().splitlines() if l.strip()]
    done = load_done()
    todo = [to_jobs_url(l) for l in lines if to_jobs_url(l)[0] not in done][:MAX_PER_RUN]
    Path("shots").mkdir(exist_ok=True)

    with sync_playwright() as p, open(LOG_FILE, "a", newline="") as logf:
        log = csv.writer(logf)
        ctx = p.chromium.launch_persistent_context(PROFILE_DIR, headless=False, channel="chrome")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        page.goto("https://www.linkedin.com/feed/")
        if "login" in page.url or "authwall" in page.url:
            input("Log in in the browser window, then press Enter here...")

        for slug, url in todo:
            status = "error"
            try:
                page.goto(url, wait_until="domcontentloaded")
                page.wait_for_timeout(4000)
                card = page.get_by_text("Interested in working with us in the future?")
                if card.count() == 0:
                    status = "no_card"
                else:
                    card.first.scroll_into_view_if_needed()
                    btn = page.get_by_role("button", name=re.compile(r"^I.m interested$", re.I))
                    if btn.count() == 0:
                        status = "already_interested"
                    else:
                        btn.first.click()
                        page.wait_for_timeout(2500)
                        page.screenshot(path=f"shots/{slug}.png")
                        status = "clicked"
            except Exception as e:
                status = f"error: {str(e)[:80]}"
            log.writerow([slug, status]); logf.flush()
            print(slug, status)
            time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))

        ctx.close()

main()
