# OpenWeatherAPI

Coleta o clima atual de cidades na API do OpenWeather, grava no PostgreSQL e disponibiliza os dados numa API REST (FastAPI). Tudo roda em Docker.

## Como rodar

```bash
cp .env.example .env          # preencha a chave do OpenWeather e as senhas
docker compose up -d --build
curl -X POST http://localhost:8000/weather/collect   # coleta
curl http://localhost:8000/weather                   # consulta
```

A documentação interativa das rotas fica em http://localhost:8000/docs.

## Arquivos

### `app/`: código da aplicação

| Arquivo | O que faz |
|---|---|
| `main.py` | Cria a API (FastAPI) e define as rotas: `GET /health`, `POST /weather/collect`, `GET /weather` (filtros `city` e `limit`) e `GET /weather/{id}`. Cria as tabelas ao iniciar e configura os logs. |
| `extractor.py` | Chama o OpenWeather (`fetch_weather`), converte a resposta num registro (`save_weather`) e coleta uma lista de cidades (`collect`). Uma cidade com erro não interrompe as outras, e a chave da API nunca aparece nos logs. |
| `run_extraction.py` | Faz uma coleta pela linha de comando (`python -m app.run_extraction`). Serve para agendar a coleta automática com cron. |
| `models.py` | Define a tabela `weather_records` (SQLAlchemy): cidade, país, temperatura, sensação térmica, umidade, pressão, descrição, vento, horário da medição (`measured_at`) e da gravação (`collected_at`). |
| `schemas.py` | Define o formato do JSON que a API devolve (Pydantic). |
| `database.py` | Conecta ao PostgreSQL usando a variável `DATABASE_URL` e fornece uma sessão do banco por requisição. |

### Infraestrutura

| Arquivo | O que faz |
|---|---|
| `Dockerfile` | Imagem da API: Python 3.12, só a pasta `app/`, roda com usuário sem privilégios e tem healthcheck. |
| `docker-compose.yml` | Sobe o PostgreSQL e a API. As credenciais vêm do `.env`. A porta do banco só é publicada em `127.0.0.1`, e o acesso remoto é feito por túnel SSH: `ssh -L 5432:localhost:5432 usuario@vps`. |
| `.env.example` | Modelo das variáveis de ambiente. Copie para `.env`, que não é versionado. |
| `.dockerignore` | Impede que o `.env` e outros arquivos locais entrem na imagem. |
| `scripts/publish_images.sh` | Builda a imagem e publica no Docker Hub, com a tag `data-commit`. A VPS baixa a imagem de lá. |

### Desenvolvimento

| Arquivo | O que faz |
|---|---|
| `requirements.txt` | Dependências da aplicação, com as versões fixadas. |
| `requirements-dev.txt` | Ferramentas de desenvolvimento (ruff, black). |
| `pyproject.toml` | Configuração do ruff e do black (PEP 8). |
