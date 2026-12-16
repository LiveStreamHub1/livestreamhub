import feedparser, json

# ২০টা RSS - ২০০+ খবর
feeds = [
  "https://www.prothomalo.com/feed",
  "https://www.prothomalo.com/bangladesh/feed",
  "https://www.prothomalo.com/world/feed",
  "https://www.prothomalo.com/sports/feed",
  "https://www.prothomalo.com/entertainment/feed",
  "https://www.prothomalo.com/business/feed",
  "https://www.prothomalo.com/opinion/feed",
  "https://www.prothomalo.com/technology/feed",
  "https://www.bbc.com/bengali/feed.xml",
  "https://bangla.bdnews24.com/rss.xml",
  "https://www.jugantor.com/rss.xml",
  "https://www.kalerkantho.com/rss.xml",
  "https://www.ittefaq.com.bd/rss.xml",
  "https://samakal.com/rss.xml",
  "https://www.thedailystar.net/rss.xml",
  "https://www.dhakatribune.com/feed",
  "https://www.banglatribune.com/rss.xml",
  "https://www.jagonews24.com/rss.xml",
  "https://www.bd-pratidin.com/rss.xml",
  "https://www.manobkantha.com.bd/rss.xml",
]

all_news = []
seen = set()

for url in feeds:
    try:
        f = feedparser.parse(url)
        print(f"{url} -> {len(f.entries)} টা")
        for e in f.entries[:15]:
            if e.link in seen:
                continue
            seen.add(e.link)
            img = ""
            if "media_thumbnail" in e and len(e.media_thumbnail) > 0:
                img = e.media_thumbnail[0].get("url", "")
            elif "media_content" in e and len(e.media_content) > 0:
                img = e.media_content[0].get("url", "")
            all_news.append({
                "title": e.title,
                "link": e.link,
                "image": img,
                "published": e.get("published", ""),
                "source": f.feed.get("title", "")
            })
    except Exception as ex:
        print("Failed:", url, ex)

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(all_news, file, ensure_ascii=False, indent=2)

print(f"{len(all_news)} টা খবর পাওয়া গেছে")
