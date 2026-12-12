# OpenWeatherAPI

Coleta o clima atual de cidades na API do OpenWeather, grava no PostgreSQL e disponibiliza os dados numa API REST (FastAPI). Tudo roda em Docker.

## Acesso na VPS

A aplicação está no ar em **http://72.62.107.127:18473**.

| O quê | Como acessar |
|---|---|
| Documentação interativa (Swagger) | http://72.62.107.127:18473/docs |
| Consultar os registros | `curl http://72.62.107.127:18473/weather` |
| Disparar uma coleta | `curl -X POST http://72.62.107.127:18473/weather/collect` |
| Banco de dados | Por túnel SSH, com usuário somente leitura (abaixo) |

### Banco de dados (acesso remoto)

O PostgreSQL não fica exposto à internet: a porta só é publicada em `127.0.0.1` na VPS. O acesso é feito por um túnel SSH, com um usuário que só pode ler os dados. As credenciais são enviadas à parte.

```bash
# 1. Abra o túnel (deixe este terminal aberto)
ssh -N -L 15432:localhost:15837 usuario@72.62.107.127

# 2. Em outro terminal, conecte como se o banco fosse local
psql "postgresql://USUARIO_RO:SENHA@localhost:15432/weather_db" \
  -c "SELECT city, temperature, description, measured_at FROM weather_records ORDER BY measured_at DESC LIMIT 10;"
```

No **DBeaver**, crie uma conexão PostgreSQL com host `localhost`, porta `15837`, banco `weather_db` e o usuário somente leitura. Na aba **SSH**, informe o host `72.62.107.127` e o seu usuário SSH. O DBeaver abre o túnel sozinho.

<details>
<summary>Como o usuário somente leitura foi criado (na VPS)</summary>

```bash
read -p "Usuário somente leitura: " RO_USER
read -s -p "Senha: " RO_PASS; echo

docker exec -i weather_db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -v ON_ERROR_STOP=1 \
  -v ro_user="$1" -v ro_password="$2" -v db_name="$POSTGRES_DB"' _ "$RO_USER" "$RO_PASS" <<'SQL'
CREATE ROLE :"ro_user" WITH LOGIN PASSWORD :'ro_password';
GRANT CONNECT ON DATABASE :"db_name" TO :"ro_user";
GRANT USAGE ON SCHEMA public TO :"ro_user";
GRANT SELECT ON ALL TABLES IN SCHEMA public TO :"ro_user";
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO :"ro_user";
SQL
```

O usuário pode fazer `SELECT`, mas recebe `permission denied` em `INSERT`, `UPDATE`, `DELETE` e `CREATE`.
</details>

## Como rodar localmente

```bash
cp .env.example .env          # preencha a chave do OpenWeather e as senhas
docker compose up -d --build
curl -X POST http://localhost:8000/weather/collect   # coleta
curl http://localhost:8000/weather                   # consulta
```

A documentação interativa fica em http://localhost:8000/docs.

## Arquivos

### `app/`: código da aplicação

| Arquivo | O que faz |
|---|---|
| `main.py` | Cria a API (FastAPI) e define as rotas: `GET /health`, `POST /weather/collect`, `GET /weather` (filtros `city` e `limit`) e `GET /weather/{id}`. Cria as tabelas ao iniciar e configura os logs. |
| `extractor.py` | Chama o OpenWeather (`fetch_weather`), converte a resposta num registro (`save_weather`) e coleta uma lista de cidades (`collect`). Uma cidade com erro não interrompe as outras, e a chave da API nunca aparece nos logs. |
| `run_extraction.py` | Faz uma coleta pela linha de comando (`python -m app.run_extraction`). Na VPS, é executado a cada 30 minutos por um agendamento. |
| `models.py` | Define a tabela `weather_records` (SQLAlchemy): cidade, país, temperatura, sensação térmica, umidade, pressão, descrição, vento, horário da medição (`measured_at`) e da gravação (`collected_at`). |
| `schemas.py` | Define o formato do JSON que a API devolve (Pydantic). |
| `database.py` | Conecta ao PostgreSQL usando a variável `DATABASE_URL` e fornece uma sessão do banco por requisição. |

### Infraestrutura

| Arquivo | O que faz |
|---|---|
| `Dockerfile` | Imagem da API: Python 3.12, só a pasta `app/`, roda com usuário sem privilégios e tem healthcheck. |
| `docker-compose.yml` | Sobe o PostgreSQL e a API usando a imagem publicada no Docker Hub. É o arquivo usado no deploy (Dokploy). As credenciais vêm do `.env`, e a porta do banco só é publicada em `127.0.0.1`. |
| `docker-compose.override.yml` | Só para desenvolvimento: o Docker Compose carrega este arquivo automaticamente e builda a API a partir do código local. |
| `.env.example` | Modelo das variáveis de ambiente. Copie para `.env`, que não é versionado. |
| `.dockerignore` | Impede que o `.env` e outros arquivos locais entrem na imagem. |
| `scripts/publish_images.sh` | Builda a imagem e publica no Docker Hub, com a tag `data-commit`. A VPS baixa a imagem de lá. |

### Desenvolvimento

| Arquivo | O que faz |
|---|---|
| `requirements.txt` | Dependências da aplicação, com as versões fixadas. |
| `requirements-dev.txt` | Ferramentas de desenvolvimento (ruff, black). |
| `pyproject.toml` | Configuração do ruff e do black (PEP 8). |
