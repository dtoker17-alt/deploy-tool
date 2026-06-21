"""Scraper for h2hggl.com — head-to-head stats."""

import re
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from .config import HEADERS

BASE_URL = "https://h2hggl.com/en/esoccer"


def fetch_page(url: str) -> str | None:
    """Fetch page with retry."""
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as e:
            print(f"  ⚠️  Error fetching {url} (attempt {attempt + 1}): {e}")
            time.sleep(2)
    return None


def parse_h2h_matches(html: str) -> list[dict]:
    """Parse head-to-head match data."""
    soup = BeautifulSoup(html, "lxml")
    matches = []

    # Find match rows or cards
    rows = (
        soup.select("tr.match-row, div.match-item, div.h2h-row")
        or soup.select("table tbody tr")
    )

    for el in rows:
        text = el.get_text(" ", strip=True)
        cells = el.find_all(["td", "div"])

        # Extract teams
        teams = re.findall(
            r"([A-Za-zÀ-ÿ0-9\s\.\-']+?)\s*(?:vs|v/s|–|-)\s*([A-Za-zÀ-ÿ0-9\s\.\-']+)",
            text,
        )
        if not teams:
            continue

        team_a, team_b = teams[0]

        # Score
        score = re.search(r"(\d+)\s*[-:]\s*(\d+)", text)
        score_a = int(score.group(1)) if score else None
        score_b = int(score.group(2)) if score else None

        # League / tournament info
        league = None
        league_match = re.search(r"(Esports\s+\w+|GT\s+League|Volta|eSoccer\s+\w+)", text, re.IGNORECASE)
        if league_match:
            league = league_match.group(1)

        matches.append({
            "source": "h2hggl",
            "team_a": team_a.strip(),
            "team_b": team_b.strip(),
            "score_a": score_a,
            "score_b": score_b,
            "league": league,
            "status": "live" if score_a is not None else "upcoming",
            "scraped_at": datetime.now().isoformat(),
        })

    return matches


def scrape() -> list[dict]:
    """Scrape h2hggl.com/esoccer."""
    print("  📡 Scraping h2hggl.com...")

    html = fetch_page(BASE_URL)
    if not html:
        print("  ❌ Failed to fetch h2hggl.com")
        return []

    matches = parse_h2h_matches(html)
    print(f"  ✅ {len(matches)} matches found")
    return matches
