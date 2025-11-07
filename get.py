#!/usr/bin/env python3
"""
Scrape Gandalf quotes from https://bookroo.com/quotes/gandalf

Find all <div> elements that contain curly quotes (“ and ”)
and extract the text inside those quotes using regex.

Output format (data.json):
[
  {"quote": "A wizard is never late..."},
  {"quote": "All we have to decide is what to do with the time..."},
  ...
]
"""

import re
import json
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

URL = "https://bookroo.com/quotes/gandalf"
OUTFILE = Path("data.json")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )
}

# Regex pattern to match text inside curly quotes
QUOTE_PATTERN = re.compile(r"“([^”]+)”")

def main():
    try:
        resp = requests.get(URL, headers=HEADERS, timeout=30)
        resp.raise_for_status()
    except Exception as e:
        print(f"Error fetching page: {e}", file=sys.stderr)
        sys.exit(1)

    soup = BeautifulSoup(resp.text, "html.parser")

    quotes = []
    seen = set()

    for div in soup.find_all("div"):
        text = div.get_text(separator=" ", strip=True)
        if not text:
            continue

        # Find all text inside curly quotes
        matches = QUOTE_PATTERN.findall(text)
        for m in matches:
            cleaned = m.strip()
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                quotes.append({"quote": cleaned})

    # Write to JSON file
    try:
        with OUTFILE.open("w", encoding="utf-8") as f:
            json.dump(quotes, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error writing {OUTFILE}: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Wrote {len(quotes)} quotes to {OUTFILE}")

if __name__ == "__main__":
    main()
