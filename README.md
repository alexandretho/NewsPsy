# NewsPsy — Busca Inteligente de Notícias (Psicologia / Psicoterapia / Neurociência)

MVP com FastAPI (backend + ETL RSS) e Next.js (frontend).

## Rodar
```bash
cp .env.example .env
docker compose up -d --build
```

- API: http://localhost:8010
  - GET /health
  - GET /topics
  - GET /articles?topic=psicologia&q=ansiedade&limit=30
  - POST /refresh  (executa a coleta de RSS)

- Web: http://localhost:3010
  - UI bonita com filtros, busca e botão de “Atualizar”.

## Configurar fontes
Edite `etl/sources.yaml` para ajustar feeds e tópicos. Depois chame `POST /refresh`.

## Observações
- O ETL traz título, resumo, data, autor, imagem (og:image), e tenta extrair o corpo do texto (readability).
- Deduplicação via URL (UNIQUE).
- Se quiser agendar, adicione um `cron` chamando `/refresh` ou crie um serviço sidecar.
