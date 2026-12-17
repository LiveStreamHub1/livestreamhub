import feedparser, json
from urllib.parse import urlparse, parse_qs, unquote

# ক্যাটাগরি + লিংক - Google বাদ দেওয়া হইছে
feeds = [
    ("বাংলাদেশ", "https://www.prothomalo.com/feed"),
    ("বাংলাদেশ", "https://feeds.bbci.co.uk/bengali/rss.xml"),
    ("বাংলাদেশ", "https://www.bing.com/news/search?q=বাংলাদেশ&format=rss"),
    ("বিশ্ব", "https://www.bing.com/news/search?q=বিশ্ব&format=rss"),
    ("খেলা", "https://www.bing.com/news/search?q=খেলা&format=rss"),
    ("বিনোদন", "https://www.bing.com/news/search?q=বিনোদন&format=rss"),
    ("ব্যবসা", "https://www.bing.com/news/search?q=ব্যবসা&format=rss"),
    ("প্রযুক্তি", "https://www.bing.com/news/search?q=প্রযুক্তি&format=rss"),
]

all_news = []
seen = set()

for category, url in feeds:
    try:
        f = feedparser.parse(url)
        print(f"{url} -> {len(f.entries)} টা")
        for e in f.entries[:30]:
            if e.link in seen:
                continue
            seen.add(e.link)
            img = ""
            if "media_thumbnail" in e and len(e.media_thumbnail) > 0:
                img = e.media_thumbnail[0].get("url", "")
            elif "media_content" in e and len(e.media_content) > 0:
                img = e.media_content[0].get("url", "")
            link = e.link
            # Bing এর ঘুরানো লিংক থেকে আসল লিংক বের করা
            if "apiclick.aspx" in link or "news.google.com" in link:
                q = parse_qs(urlparse(link).query)
                if "url" in q:
                    link = unquote(q["url"][0])
            all_news.append({
                "title": e.title,
                "link": link,
                "image": img,
                "published": e.get("published", ""),
                "source": f.feed.get("title", ""),
                "category": category,
            })
    except Exception as ex:
        print(f"Failed: {url}, {ex}")

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(all_news, file, ensure_ascii=False, indent=2)

print(f"{len(all_news)} টা খবর পাওয়া গেছে")
