"""Simple automobile news monitor with basic trend extraction."""

from collections import Counter
from datetime import datetime
import re
from typing import Dict, List

import pandas as pd
import requests
from bs4 import BeautifulSoup, FeatureNotFound


HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; AutoNewsMonitor/1.0)"
}

DATE_START = datetime(2022, 1, 1)
DATE_END = datetime(2025, 12, 31, 23, 59, 59)

# RSS feeds chosen for automotive coverage; swap or add your own if needed.
SOURCES = [
    {
        "name": "Google News - Automotive",
        "url": "https://news.google.com/rss/search?q=automotive+cars+electric+vehicles&hl=en-US&gl=US&ceid=US:en",
    },
    {
        "name": "Autoblog",
        "url": "https://www.autoblog.com/rss.xml",
    },
    {
        "name": "Motor1",
        "url": "https://www.motor1.com/rss",
    },
]


def fetch_feed(source: Dict[str, str]) -> List[Dict[str, str]]:
    """Fetch a single RSS feed and return parsed entries."""

    try:
        response = requests.get(source["url"], headers=HEADERS, timeout=10)
        response.raise_for_status()
    except Exception as exc:  # noqa: BLE001 - simple script
        print(f"⚠️  {source['name']} skipped: {exc}")
        return []

    try:
        soup = BeautifulSoup(response.text, "xml")
    except FeatureNotFound:
        soup = BeautifulSoup(response.text, "html.parser")
        print(f"ℹ️  {source['name']} parsed with html.parser fallback.")
    items = soup.find_all("item")

    entries: List[Dict[str, str]] = []
    for item in items:
        title = item.title.get_text(strip=True) if item.title else ""
        link = item.link.get_text(strip=True) if item.link else ""
        summary = item.description.get_text(" ", strip=True) if item.description else ""
        published = item.pubDate.get_text(strip=True) if item.pubDate else ""

        if not title:
            continue

        entries.append(
            {
                "source": source["name"],
                "title": title,
                "link": link,
                "summary": summary,
                "published": published,
            }
        )

    return entries


def collect_news() -> List[Dict[str, str]]:
    """Collect news from all sources."""

    records: List[Dict[str, str]] = []
    for source in SOURCES:
        records.extend(fetch_feed(source))
    return records


def extract_keywords(text: str, top_n: int = 15) -> List[Dict[str, str]]:
    """Very small keyword counter to spot themes."""

    cleaned = re.sub(r"[^a-z\s]", " ", text.lower())
    words = cleaned.split()

    stopwords = {
        "the",
        "a",
        "an",
        "to",
        "of",
        "and",
        "in",
        "on",
        "for",
        "with",
        "is",
        "are",
        "at",
        "by",
        "from",
        "this",
        "that",
        "it",
        "as",
        "up",
        "how",
        "why",
        "vs",
        "into",
        "about",
    }

    filtered = [w for w in words if len(w) > 2 and w not in stopwords]
    counts = Counter(filtered)
    return counts.most_common(top_n)


def main() -> None:
    news_items = collect_news()

    if not news_items:
        print("No articles collected. Check your network connection or feed URLs.")
        return

    df = pd.DataFrame(news_items)
    df["published_parsed"] = pd.to_datetime(df["published"], errors="coerce", utc=True)
    date_start = pd.Timestamp(DATE_START, tz="UTC")
    date_end = pd.Timestamp(DATE_END, tz="UTC")
    df = df[df["published_parsed"].between(date_start, date_end)].copy()

    if df.empty:
        print("No articles within 2022-2025 after date filtering.")
        return

    df["published_date"] = (
        df["published_parsed"].dt.tz_convert(None).dt.date.astype(str)
    )
    df.drop(columns=["published_parsed"], inplace=True)
    df.to_csv("automotive_news.csv", index=False)

    print(f"✅ Articles collected: {len(df)}")
    print("Saved to automotive_news.csv")

    combined_text = " ".join(
        filter(None, df[["title", "summary"]].fillna("").agg(" ".join, axis=1))
    )
    top_keywords = extract_keywords(combined_text)

    print("\n🔎 Top keywords across sources:")
    for word, count in top_keywords:
        print(f"{word}: {count}")


if __name__ == "__main__":
    main()
