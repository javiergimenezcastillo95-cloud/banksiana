"""Genera feed.xml (RSS 2.0) y sitemap.xml a partir de news.json. Uso: python3 scripts/build_feed.py"""
import json, os
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

SITE = "https://www.banksianaforestry.com/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = {"se": "Escandinavia", "es": "España", "eu": "Europa", "na": "Norteamérica", "gl": "Global"}

data = json.load(open(os.path.join(ROOT, "news.json"), encoding="utf-8"))
items = sorted(data.get("items", []), key=lambda n: (n.get("date", ""), n.get("added", "")), reverse=True)[:60]

def pub(n):
    try:
        return format_datetime(datetime.fromisoformat(n["date"]).replace(hour=8, tzinfo=timezone.utc))
    except Exception:
        return format_datetime(datetime.now(timezone.utc))

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">', '<channel>',
       '<title>Banksiana · Noticias del sector forestal y maderero</title>',
       f'<link>{SITE}</link>',
       f'<atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>',
       '<description>Noticias del sector forestal y maderero de Escandinavia, España, Europa, Norteamérica y el mundo, resumidas en español.</description>',
       '<language>es</language>',
       f'<lastBuildDate>{format_datetime(datetime.now(timezone.utc))}</lastBuildDate>']
for n in items:
    url = n.get("url", "")
    if not url.startswith("https://"):
        continue
    desc = f'{n.get("summary","")} ({n.get("source","")} · {REG.get(n.get("region"),"")})'
    out += ['<item>', f'<title>{escape(n.get("headline",""))}</title>', f'<link>{escape(url)}</link>',
            f'<guid isPermaLink="false">{escape(SITE + "#n-" + n["id"])}</guid>',
            f'<pubDate>{pub(n)}</pubDate>', f'<description>{escape(desc)}</description>',
            f'<source url="{escape(url)}">{escape(n.get("source",""))}</source>', '</item>']
out += ['</channel>', '</rss>']
open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8").write("\n".join(out) + "\n")

today = datetime.now(timezone.utc).date().isoformat()
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f'<url><loc>{SITE}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq></url>\n</urlset>\n')
print(f"feed.xml: {len(items)} noticias; sitemap.xml actualizado")
