"""Resolve company names to LinkedIn slugs and append them to companies.txt.

Usage: python resolve.py companies_india_names.txt
Searches LinkedIn for each name, takes the first company result, and writes
name,slug to resolved.csv. New slugs are appended to companies.txt (no duplicates).
Re-running skips names already in resolved.csv.
"""
import csv, random, re, sys, time
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright

PROFILE_DIR = str(Path.home() / ".linkedin-profile")
OUT = "resolved.csv"
MIN_DELAY, MAX_DELAY = 4, 9

def main():
    names = [n.strip() for n in Path(sys.argv[1]).read_text().splitlines() if n.strip()]
    done = {}
    if Path(OUT).exists():
        done = {r[0]: r[1] for r in csv.reader(open(OUT)) if r}
    existing = set()
    if Path("companies.txt").exists():
        existing = {l.strip().lower() for l in Path("companies.txt").read_text().splitlines() if l.strip()}

    with sync_playwright() as p, open(OUT, "a", newline="") as outf:
        out = csv.writer(outf)
        ctx = p.chromium.launch_persistent_context(PROFILE_DIR, headless=False, channel="chrome")
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        for name in names:
            if name in done:
                continue
            slug = ""
            try:
                page.goto(f"https://www.linkedin.com/search/results/companies/?keywords={quote(name)}",
                          wait_until="domcontentloaded")
                link = page.locator('a[href*="/company/"]').first
                link.wait_for(timeout=12000)
                hrefs = page.eval_on_selector_all('a[href*="/company/"]', "els => els.map(e => e.href)")
                for h in hrefs:
                    m = re.search(r"/company/([^/?#]+)", h)
                    if m and m.group(1) not in ("setup", "unavailable"):
                        slug = m.group(1)
                        break
            except Exception:
                pass
            out.writerow([name, slug or "NOT_FOUND"]); outf.flush()
            print(f"{name} -> {slug or 'NOT_FOUND'}", flush=True)
            if slug and slug.lower() not in existing:
                with open("companies.txt", "a") as cf:
                    cf.write(slug + "\n")
                existing.add(slug.lower())
            time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))
        ctx.close()

main()
