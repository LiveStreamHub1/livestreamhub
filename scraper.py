import feedparser, json
from urllib.parse import urlparse, parse_qs, unquote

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
  "https://feeds.bbci.co.uk/bengali/rss.xml",
  "https://www.thedailystar.net/rss.xml",
  "https://news.google.com/rss/search?q=Daily+Star+Bangladesh&hl=en&gl=BD&ceid=BD:en",
  "https://www.bing.com/news/search?q=বাংলাদেশ&format=rss",
  "https://www.bing.com/news/search?q=বিশ্ব&format=rss",
  "https://www.bing.com/news/search?q=খেলা&format=rss",
  "https://www.bing.com/news/search?q=বিনোদন&format=rss",
  "https://www.bing.com/news/search?q=ব্যবসা&format=rss",
  "https://www.bing.com/news/search?q=প্রযুক্তি&format=rss",
  "https://news.google.com/rss/search?q=বাংলাদেশ&hl=bn&gl=BD&ceid=BD:bn",
  "https://news.google.com/rss/search?q=বিশ্ব&hl=bn&gl=BD&ceid=BD:bn",
  "https://news.google.com/rss/search?q=খেলা&hl=bn&gl=BD&ceid=BD:bn",
  "https://news.google.com/rss/search?q=বিনোদন&hl=bn&gl=BD&ceid=BD:bn",
  "https://news.google.com/rss/search?q=ব্যবসা&hl=bn&gl=BD&ceid=BD:bn",
  "https://news.google.com/rss/search?q=প্রযুক্তি&hl=bn&gl=BD&ceid=BD:bn",
  "https://www.dhakatribune.com/feed",
  "https://rss.dw.com/xml/rss-bengali",
  "https://www.voabangla.com/rss.xml",
  "https://www.jugantor.com/feed",
  "https://www.banglatribune.com/feed",
  "https://www.samakal.com/feed",
  "https://www.kalerkantho.com/feed",
  "https://www.bbc.com/bengali/feed.xml",
  "https://bangla.bdnews24.com/rss.xml",
  "https://www.jugantor.com/rss.xml",
  "https://www.kalerkantho.com/rss.xml",
  "https://www.ittefaq.com.bd/rss.xml",
  "https://samakal.com/rss.xml",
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
# Bing / Google এর ঘুরানো লিংক থেকে আসল লিংক বের করা
            if "apiclick.aspx" in link or "news.google.com" in link:
                q = parse_qs(urlparse(link).query)
                if "url" in q:
                    link = unquote(q["url"][0])
            all_news.append({
               "title": e.title, 
               "link": link, 
               "image": img, 
               "published": e.get("published", ""), 
               "source": f.feed.get("title", "") 
            })
    except Exception as ex:
        print("Failed:", url, ex)

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(all_news, file, ensure_ascii=False, indent=2)

print(f"{len(all_news)} টা খবর পাওয়া গেছে")
