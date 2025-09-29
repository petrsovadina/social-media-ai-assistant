# Průvodce nasazením AI Asistenta pro Sociální Sítě

## Rychlé spuštění

### 1. Příprava prostředí

```bash
# Přejděte do adresáře projektu
cd social_media_ai_assistant

# Nainstalujte závislosti
pip install -r requirements.txt
```

### 2. Konfigurace

Vytvořte `.env` soubor s následujícím obsahem:

```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=sqlite:///./social_media_assistant.db
DEBUG=True
HOST=0.0.0.0
PORT=8000
```

### 3. Spuštění aplikace

```bash
# Spuštění v development módu
python main.py

# Nebo pomocí uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Přístup k aplikaci

- **API**: http://localhost:8000
- **Swagger dokumentace**: http://localhost:8000/docs
- **ReDoc dokumentace**: http://localhost:8000/redoc

## Testování API

### Generování příspěvku

```bash
curl -X POST "http://localhost:8000/generate_post" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Umělá inteligence v zdravotnictví",
    "platform": "linkedin",
    "tone": "professional",
    "keywords": ["AI", "healthcare", "innovation"],
    "max_length": 1000,
    "include_hashtags": true,
    "include_emoji": true
  }'
```

### Plánování příspěvku

```bash
curl -X POST "http://localhost:8000/schedule_post" \
  -H "Content-Type: application/json" \
  -d '{
    "post_text": "Zajímavý článek o AI v medicíně...",
    "platform": "linkedin",
    "scheduled_time": "2024-01-01T12:00:00",
    "hashtags": ["AI", "healthcare"],
    "user_id": "petr_sovadina"
  }'
```

## Nasazení do produkce

### Pomocí Docker (doporučeno)

1. Vytvořte `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

2. Sestavte a spusťte kontejner:

```bash
docker build -t social-media-ai-assistant .
docker run -p 8000:8000 --env-file .env social-media-ai-assistant
```

### Pomocí systemd (Linux)

1. Vytvořte service soubor `/etc/systemd/system/social-media-ai.service`:

```ini
[Unit]
Description=Social Media AI Assistant
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/path/to/social_media_ai_assistant
Environment=PATH=/path/to/venv/bin
ExecStart=/path/to/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

2. Aktivujte službu:

```bash
sudo systemctl daemon-reload
sudo systemctl enable social-media-ai
sudo systemctl start social-media-ai
```

## Monitoring a logování

### Přidání logování

Upravte `main.py` pro přidání logování:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

### Health check endpoint

Aplikace obsahuje `/health` endpoint pro monitoring:

```bash
curl http://localhost:8000/health
```

## Bezpečnost

### Produkční konfigurace

1. **Změňte DEBUG na False** v produkci
2. **Omezte CORS origins** na konkrétní domény
3. **Použijte HTTPS** v produkci
4. **Chraňte API klíče** pomocí environment variables nebo secrets managementu

### Příklad produkční konfigurace:

```python
# main.py - produkční úpravy
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Místo ["*"]
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)
```

## Řešení problémů

### Časté problémy

1. **OpenAI API klíč nefunguje**
   - Ověřte platnost klíče
   - Zkontrolujte kredit na účtu

2. **Databáze se nevytváří**
   - Ověřte oprávnění k zápisu
   - Zkontrolujte DATABASE_URL

3. **Port je obsazen**
   - Změňte port v `.env` souboru
   - Nebo ukončete proces na portu 8000

### Logy a debugging

```bash
# Zobrazení logů aplikace
tail -f app.log

# Kontrola běžících procesů
ps aux | grep python

# Kontrola portů
netstat -tlnp | grep 8000
```

## Rozšíření funkcionalit

### Přidání nové platformy

1. Upravte `SocialPlatform` enum v `schemas.py`
2. Přidejte logiku do `agent.py`
3. Aktualizujte dokumentaci

### Přidání nového tónu

1. Upravte `ToneType` enum v `schemas.py`
2. Přidejte prompt do `agent.py`

### Integrace s externími API

Příklad integrace s Twitter API:

```python
# V agent.py
async def publish_to_twitter(self, text: str, access_token: str):
    # Implementace Twitter API volání
    pass
```

## Podpora

Pro technickou podporu nebo dotazy kontaktujte vývojáře nebo vytvořte issue v repository projektu.

