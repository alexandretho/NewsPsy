CREATE TABLE IF NOT EXISTS source (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  url TEXT NOT NULL,
  topic TEXT NOT NULL,     -- psicologia | psicoterapia | neurociencia
  lang TEXT NOT NULL DEFAULT 'pt'
);

CREATE TABLE IF NOT EXISTS article (
  id BIGSERIAL PRIMARY KEY,
  source_id INT NOT NULL REFERENCES source(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  summary TEXT,
  url TEXT NOT NULL UNIQUE,
  published_at TIMESTAMPTZ,
  topic TEXT NOT NULL,
  lang TEXT NOT NULL,
  author TEXT,
  image_url TEXT,
  content TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_article_topic_time ON article(topic, published_at DESC);
