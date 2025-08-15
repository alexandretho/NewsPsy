import os, hashlib, datetime as dt, re, requests, feedparser
from bs4 import BeautifulSoup
from readability import Document
from sqlalchemy import create_engine, text
import yaml

ROOT = os.path.dirname(os.path.dirname(__file__))
CFG = os.path.join(ROOT, "etl", "sources.yaml")

def engine():
    url = f"postgresql+psycopg2://{os.getenv('PGUSER')}:{os.getenv('PGPASSWORD')}@{os.getenv('PGHOST')}:{os.getenv('PGPORT')}/{os.getenv('PGDATABASE')}"
    return create_engine(url, pool_pre_ping=True)

def load_sources():
    with open(CFG, "r", encoding="utf-8") as f:
        y = yaml.safe_load(f)
    return y.get("sources", [])

def ensure_sources(conn, sources):
    for s in sources:
        conn.execute(text("""
          INSERT INTO source(name,url,topic,lang) VALUES (:n,:u,:t,:l)
          ON CONFLICT DO NOTHING
        """), {"n": s["name"], "u": s["url"], "t": s["topic"], "l": s.get("lang","pt")})

def clean_text(html):
    if not html: return None
    try:
        doc = Document(html)
        content_html = doc.summary()
        soup = BeautifulSoup(content_html, "lxml")
        return soup.get_text(separator=" ", strip=True)
    except Exception:
        soup = BeautifulSoup(html, "lxml")
        return soup.get_text(separator=" ", strip=True)

KEYWORDS = {
    "psicologia": ["psicologia","psychology","cogni","comportamento","behavior"],
    "psicoterapia": ["psicoterapia","terapia","therapy","CBT","psicanal","mindfulness"],
    "neurociencia": ["neuro","cérebro","brain","neurônio","synapse","EEG","fMRI","dopamine","serotonin"]
}

def match_topic(text):
    t = (text or "").lower()
    for topic, kws in KEYWORDS.items():
        for kw in kws:
            if kw in t:
                return topic
    return None

def fetch_and_store():
    eng = engine()
    sources = load_sources()
    with eng.begin() as conn:
        ensure_sources(conn, sources)

    for s in sources:
        feed = feedparser.parse(s["url"])
        for e in feed.entries:
            title = e.get("title", "").strip()
            url = e.get("link", "").strip()
            if not url or not title: 
                continue
            published = None
            if hasattr(e, "published_parsed") and e.published_parsed:
                published = dt.datetime(*e.published_parsed[:6], tzinfo=dt.timezone.utc)
            summary = BeautifulSoup(e.get("summary",""), "lxml").get_text(" ", strip=True) if e.get("summary") else None
            topic = s["topic"]
            # filtro por tópico/keywords (case de fontes muito amplas)
            tmatch = match_topic(title + " " + (summary or ""))
            if tmatch and tmatch != topic:
                topic = tmatch

            # tentar baixar conteúdo completo
            content_text, image_url = None, None
            try:
                r = requests.get(url, timeout=15, headers={"User-Agent":"news-psy/1.0"})
                if r.ok and ("text/html" in r.headers.get("Content-Type","")):
                    content_text = clean_text(r.text)
                    # pegar primeira imagem og:image
                    soup = BeautifulSoup(r.text, "lxml")
                    og = soup.find("meta", property="og:image")
                    if og and og.get("content"): image_url = og["content"]
            except Exception:
                pass

            with eng.begin() as conn:
                # pegar source_id
                sid = conn.execute(text("SELECT id FROM source WHERE url=:u"), {"u": s["url"]}).scalar()
                try:
                    conn.execute(text("""
                      INSERT INTO article(source_id, title, summary, url, published_at, topic, lang, author, image_url, content)
                      VALUES (:sid, :title, :summary, :url, :published, :topic, :lang, :author, :image, :content)
                      ON CONFLICT (url) DO NOTHING
                    """), {
                        "sid": sid,
                        "title": title,
                        "summary": summary,
                        "url": url,
                        "published": published,
                        "topic": topic,
                        "lang": s.get("lang","pt"),
                        "author": getattr(e, "author", None),
                        "image": image_url,
                        "content": content_text
                    })
                except Exception as ex:
                    # apenas continua para próxima
                    pass

if __name__ == "__main__":
    fetch_and_store()
