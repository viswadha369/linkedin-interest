import csv, random, re, time
from pathlib import Path
from playwright.sync_api import sync_playwright

COMPANIES_FILE = "companies.txt"
LOG_FILE = "results.csv"
PROFILE_DIR = str(Path.home() / ".linkedin-profile")  # keeps your login
MAX_PER_RUN = 60
MIN_DELAY, MAX_DELAY = 20, 45  # seconds between companies
START_FROM = "cadence-design-systems"  # slug to start from; set to "" to start at the top

def to_jobs_url(line):
    line = line.strip().rstrip("/")
    if line.startswith("http"):
        line = line.split("/company/")[1].split("/")[0]
    return line, f"https://www.linkedin.com/company/{line}/jobs/"

def load_done():
    if not Path(LOG_FILE).exists():
        return set()
    with open(LOG_FILE) as f:
        return {r[0] for r in csv.reader(f) if r and r[1] in ("clicked", "already_interested", "reverted_toggle")}

def main():
    lines = [l for l in Path(COMPANIES_FILE).read_text().splitlines() if l.strip()]
    done = load_done()
    all_items = [to_jobs_url(l) for l in lines]
    if START_FROM:
        slugs = [x[0] for x in all_items]
        if START_FROM in slugs:
            all_items = all_items[slugs.index(START_FROM):]
    todo = [x for x in all_items if x[0] not in done][:MAX_PER_RUN]
    Path("shots").mkdir(exist_ok=True)

    with sync_playwright() as p, open(LOG_FILE, "a", newline="") as logf:
        log = csv.writer(logf)
        ctx = p.chromium.launch_persistent_context(PROFILE_DIR, headless=False, channel="chrome")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()

        page.goto("https://www.linkedin.com/feed/")
        if "login" in page.url or "authwall" in page.url:
            print("Log in in the browser window (waiting up to 10 min)...", flush=True)
            for _ in range(300):
                page.wait_for_timeout(2000)
                if "/feed" in page.url:
                    break
            else:
                raise SystemExit("Login not completed")

        for slug, url in todo:
            status = "error"
            try:
                page.goto(url, wait_until="domcontentloaded")
                card = page.get_by_text(re.compile(r"Interested in working with us", re.I))
                try:
                    card.first.wait_for(timeout=12000)
                except Exception:
                    status = "no_card"
                if status != "no_card":
                    card.first.scroll_into_view_if_needed()
                    page.wait_for_timeout(1500)
                    # The control is sometimes a <button>, sometimes an <a>
                    btn = page.locator("button:visible, a:visible, [role=button]:visible").filter(
                        has_text=re.compile(r"^\s*I.m interested\s*$", re.I))
                    try:
                        btn.first.wait_for(state="visible", timeout=8000)
                        has_btn = True
                    except Exception:
                        has_btn = False
                    if not has_btn:
                        page.screenshot(path=f"shots/{slug}_check.png")
                        status = "no_button"
                    else:
                        b = btn.first
                        html = b.evaluate("e => e.outerHTML")
                        Path("debug").mkdir(exist_ok=True)
                        Path(f"debug/{slug}.html").write_text(html)
                        label = (b.get_attribute("aria-label") or "").lower()
                        # Interested state: aria-label "You've expressed interest..." plus a check icon
                        not_interested = "expressed interest" not in label and not re.search(r"check-|<svg", html, re.I)
                        if not not_interested:
                            page.screenshot(path=f"shots/{slug}_check.png")
                            status = "already_interested"
                        else:
                            b.click()
                            page.wait_for_timeout(3000)
                            page.screenshot(path=f"shots/{slug}.png")
                            if page.get_by_text(re.compile(r"stopped expressing interest", re.I)).count() > 0:
                                # Safety net: it was already on and we turned it off; turn it back on
                                b.click()
                                page.wait_for_timeout(3000)
                                status = "reverted_toggle"
                            elif page.get_by_text(re.compile(r"expressed interest", re.I)).count() > 0:
                                status = "clicked"
                                # Dismiss optional "follow this company" popup
                                no_thanks = page.get_by_role("button", name=re.compile(r"No thanks", re.I))
                                if no_thanks.count() > 0:
                                    no_thanks.first.click()
                            else:
                                status = "clicked_unconfirmed"
            except Exception as e:
                status = f"error: {str(e)[:80]}"
            log.writerow([slug, status]); logf.flush()
            print(slug, status)
            time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))

        ctx.close()

main()
