import os
import feedparser
from datetime import datetime
from urllib.parse import urlparse

# List of RSS feed URLs
INVESTOPEDIA_RSS_FEEDS = [
    "https://www.marketwatch.com/site/rss",
    "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
    "https://www.cnbc.com/id/100003114/device/rss/rss.html",
    "https://nerdwallet.com/feed",
    "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml"
]

KNOWLEDGE_BASE_PATH = "knowledge_base/rss_articles"

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def sanitize_filename(text):
    """Make a filename safe and simple."""
    return "".join(c for c in text if c.isalnum() or c in (" ", "_", "-")).rstrip()

def fetch_and_save_rss_items():
    ensure_dir(KNOWLEDGE_BASE_PATH)

    for feed_url in INVESTOPEDIA_RSS_FEEDS:
        feed = feedparser.parse(feed_url)

        # Derive a category from the feed title or feed URL
        category = feed.feed.get("title", urlparse(feed_url).netloc)

        print(f"Processing feed: {feed_url} (Category: {category})")

        for entry in feed.entries:
            title = entry.get("title", "").strip()
            link = entry.get("link", "").strip()
            summary = entry.get("description", "").strip()
            pub_date = entry.get("published", entry.get("pubDate", ""))

            # Format the publication date nicely
            try:
                pub_date_dt = datetime(*entry.published_parsed[:6])
                pub_date_str = pub_date_dt.strftime("%Y-%m-%d")
            except Exception:
                pub_date_str = pub_date or ""

            # Extract source domain name for attribution
            parsed_link = urlparse(link)
            domain = parsed_link.netloc.replace("www.", "").split(":")[0]
            source_name = domain.upper() if domain else "UNKNOWN"

            # Build safe filename
            safe_title = sanitize_filename(title)[:100]
            filename = f"{pub_date_str}_{safe_title}.txt"
            filepath = os.path.join(KNOWLEDGE_BASE_PATH, filename)

            # Skip if already saved
            if os.path.exists(filepath):
                continue

            # Build the file content with metadata
            content_lines = [
                f"Title: {title}",
                f"Source: {link} ({source_name})",
                f"Category: {category}",
                f"Published Date: {pub_date_str}",
                "",
                "Summary:",
                summary,
            ]

            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(content_lines))

            print(f"Saved: {filepath}")

    print("RSS fetch complete.")

if __name__ == "__main__":
    fetch_and_save_rss_items()
