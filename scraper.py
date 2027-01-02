import feedparser
import json
import trafilatura
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote, quote
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

bing = "https://www.bing." + "com/news/search?format=rss&q="

# (দেশ, ক্যাটাগরি, লিংক)
feeds = [
    # বাংলাদেশ (BD)
    ("BD", "national", "https://www.prothomalo." + "com/feed"),
    ("BD", "national", "https://bbci.co." + "uk/bengali/rss.xml"),
    ("BD", "sports", bing + quote("খেলা বাংলাদেশ")),
    ("BD", "entertainment", bing + quote("বিনোদন বাংলাদেশ")),
    ("BD", "technology", bing + quote("প্রযুক্তি")),
    ("BD", "world", bing + quote("আন্তর্জাতিক খবর")),

    # ভারত - হিন্দি (IN)
    ("IN", "national", bing + quote("भारत मुख्य समाचार") + "&mkt=hi-IN"),
    ("IN", "sports", bing + quote("खेल समाचार भारत") + "&mkt=hi-IN"),
    ("IN", "entertainment", bing + quote("बॉलीवुड मनोरंजन") + "&mkt=hi-IN"),
    ("IN", "technology", bing + quote("टेक्नोलॉजी हिंदी") + "&mkt=hi-IN"),
    ("IN", "world", bing + quote("विदेश समाचार हिंदी") + "&mkt=hi-IN"),

    # আমেরিকা ও বিশ্ব - ইংরেজি (GLOBAL)
    ("GLOBAL", "national", "https://bbci.co." + "uk/news/world/rss.xml"),
    ("GLOBAL", "sports", "https://bbci.co." + "uk/sport/rss.xml"),
    ("GLOBAL", "entertainment", "https://bbci.co." + "uk/news/entertainment_and_arts/rss.xml"),
    ("GLOBAL", "technology", "https://bbci.co." + "uk/news/technology/rss.xml"),
    ("GLOBAL", "world", bing + quote("World News") + "&mkt=en-US"),
]

def get_timestamp(pub_str):
    """তারিখের স্ট্রিং থেকে সংখ্যায় রূপান্তর (যাতে নতুন থেকে পুরনো সাজানো যায়)"""
    if not pub_str:
        return 0
    try:
        dt = parsedate_to_datetime(pub_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except Exception:
        return 0

def clean_html(raw_html):
    soup = BeautifulSoup(raw_html, "html.parser")
    for tag in soup(["script", "style", "aside", "blockquote", "iframe", "figure"]):
        tag.decompose()
    return "\n\n".join([p.get_text(strip=True) for p in soup.find_all("p") if len(p.get_text(strip=True)) > 15])

def fetch_text(url):
    try:
        dl = trafilatura.fetch_url(url)
        if dl:
            return trafilatura.extract(dl, include_comments=False, include_tables=False) or ""
    except Exception:
        pass
    return ""

all_news = []
seen = set()

for region, category, url in feeds:
    try:
        f = feedparser.parse(url)
        print(f"{region} - {category} -> {len(f.entries)} টি")
        for e in f.entries[:15]:
            link = e.link
            if "apiclick.aspx" in link:
                q = parse_qs(urlparse(link).query)
                if "url" in q:
                    link = unquote(q["url"][0])
            if link in seen:
                continue
            seen.add(link)

            img = ""
            if "media_content" in e and len(e.media_content) > 0:
                img = e.media_content[0].get("url", "")
            elif "media_thumbnail" in e and len(e.media_thumbnail) > 0:
                img = e.media_thumbnail[0].get("url", "")

            summary = BeautifulSoup(e.summary, "html.parser").get_text(strip=True) if "summary" in e else ""
            content = clean_html(e.content[0].value) if "content" in e and len(e.content) > 0 else ""

            if len(content) < 150:
                content = fetch_text(link) or summary

            pub_date = e.get("published", "")
            all_news.append({
                "region": region,
                "category": category,
                "title": e.title,
                "link": link,
                "image": img,
                "published": pub_date,
                "timestamp": get_timestamp(pub_date),
                "source": f.feed.get("title", ""),
                "description": summary[:200] + "..." if len(summary) > 200 else summary,
                "content": content
            })
    except Exception as ex:
        print(f"Failed: {url}, {ex}")

# সব খবর নতুন থেকে পুরনো (Newest First) ক্রমে সাজানো
all_news.sort(key=lambda x: x["timestamp"], reverse=True)

if all_news:
    with open("news.json", "w", encoding="utf-8") as file:
        json.dump(all_news, file, ensure_ascii=False, indent=2)
    print(f"সফলভাবে মোট {len(all_news)} টি খবর তারিখ অনুযায়ী সাজিয়ে সেভ হয়েছে!")
