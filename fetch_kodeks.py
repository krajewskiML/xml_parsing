#!/usr/bin/env python3
"""Fetch Kodeks Karny (Polish Criminal Code) from the ELI API."""

import urllib.request
import urllib.error
import json
import os

BASE_URL = "https://api.sejm.gov.pl/eli"

def fetch_url(url: str, accept: str = "application/json") -> bytes:
    """Fetch content from URL with proper headers."""
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; legal-research-tool/1.0)",
        "Accept": accept,
    }
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()

def fetch_act_metadata(publisher: str, year: int, position: int) -> dict:
    """Fetch metadata for a specific act."""
    url = f"{BASE_URL}/acts/{publisher}/{year}/{position}"
    data = fetch_url(url)
    return json.loads(data)

def fetch_act_html(publisher: str, year: int, position: int) -> str:
    """Fetch HTML text of an act."""
    url = f"{BASE_URL}/acts/{publisher}/{year}/{position}/text.html"
    data = fetch_url(url, accept="text/html")
    return data.decode("utf-8")

def main():
    # Kodeks Karny: DU/1997/553
    publisher = "DU"
    year = 1997
    position = 553

    print(f"Fetching metadata for {publisher}/{year}/{position}...")
    try:
        metadata = fetch_act_metadata(publisher, year, position)
        print(f"Title: {metadata.get('title', 'N/A')}")
        print(f"Status: {metadata.get('status', 'N/A')}")
        print(f"Type: {metadata.get('type', 'N/A')}")
        print(f"Has HTML: {metadata.get('textHTML', False)}")
        print(f"Has PDF: {metadata.get('textPDF', False)}")
        print()

        # Save metadata
        with open("kodeks_karny_metadata.json", "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        print("Saved metadata to kodeks_karny_metadata.json")

    except urllib.error.HTTPError as e:
        print(f"Error fetching metadata: {e}")
        metadata = {}

    print(f"\nFetching HTML content...")
    try:
        html_content = fetch_act_html(publisher, year, position)

        # Save HTML
        with open("kodeks_karny.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Saved HTML to kodeks_karny.html ({len(html_content)} bytes)")

        # Print first 2000 chars for inspection
        print("\n" + "="*60)
        print("FIRST 2000 CHARACTERS OF HTML:")
        print("="*60)
        print(html_content[:2000])

    except urllib.error.HTTPError as e:
        print(f"Error fetching HTML: {e}")

        # Try consolidated text (tekst jednolity) - might be under different position
        print("\nTrying to find consolidated text...")
        # The consolidated text might be under a different year/position
        # Let's search for it
        try:
            search_url = f"{BASE_URL}/acts/search?title=Kodeks+karny&type=Ustawa&publisher=DU"
            data = fetch_url(search_url)
            results = json.loads(data)
            print(f"Found {len(results.get('items', []))} results")
            for item in results.get('items', [])[:5]:
                print(f"  - {item.get('ELI')}: {item.get('title', '')[:60]}...")
        except Exception as e2:
            print(f"Search also failed: {e2}")

if __name__ == "__main__":
    main()
