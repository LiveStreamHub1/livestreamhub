import feedparser
import json
import trafilatura
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote, quote

p_alo = "https://" + "https://prothomalo.com" + "/feed"
bbc_bn = "https://" + "feeds.bbci.co.uk" + "/bengali/rss.xml"
bing_api = "https://" + "https://bing.com" + "/news/search?format=rss&q="

feeds = [
    ("বাংলাদেশ", p_alo),
    ("বাংলাদেশ", bbc_bn),
    ("বাংলাদেশ", bing_api + quote("বাংলাদেশ")),
    ("বিশ্ব", bing_api + quote("বিশ্ব")),
    ("খেলা", bing_api + quote("খেলা")),
    ("বিনোদন", bing_api + quote("বিনোদন")),
    ("ব্যবসা", bing_api + quote("ব্যবসা")),
    ("প্রযুক্তি", bing_api + quote("প্রযুক্তি")),
]

def clean_html_content(raw_html):
    soup = BeautifulSoup(raw_html, "html.parser")
    for tag in soup(["script", "style", "aside", "blockquote", "iframe", "figure"]):
        tag.decompose()
    paragraphs = [p.get_text(strip=True) for p in soup.find_all("p") if len(p.get_text(strip=True)) > 15]
    return "\n\n".join(paragraphs)

def fetch_clean_article(url):
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
            if text:
                return text
    except Exception:
        pass
    return ""

all_news = []
seen = set()

for category, url in feeds:
    try:
        f = feedparser.parse(url)
        print(f"{category} -> {len(f.entries)} টি খবর পাওয়া গেছে")
        for e in f.entries[:20]:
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

            summary = ""
            if "summary" in e:
                summary = BeautifulSoup(e.summary, "html.parser").get_text(strip=True)

            content = ""
            if "content" in e and len(e.content) > 0:
                content = clean_html_content(e.content[0].value)

            if len(content) < 150:
                extracted = fetch_clean_article(link)
                if extracted:
                    content = extracted
                elif summary:
                    content = summary

            all_news.append({
                "title": e.title,
                "link": link,
                "image": img,
                "published": e.get("published", ""),
                "source": f.feed.get("title", ""),
                "category": category,
                "description": summary[:220] + "..." if len(summary) > 220 else summary,
                "content": content
            })
    except Exception as ex:
        print(f"Failed: {url}, {ex}")

if len(all_news) > 0:
    with open("news.json", "w", encoding="utf-8") as file:
        json.dump(all_news, file, ensure_ascii=False, indent=2)
    print(f"সফলভাবে মোট {len(all_news)} টি পরিষ্কার খবর news.json-এ সেভ হয়েছে!")
else:
    print("কোনো খবর পাওয়া যায়নি!")
