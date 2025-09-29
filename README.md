# 🤖 AI Osobní Asistent pro Sociální Sítě

Pokročilý AI asistent postavený na FastAPI a LangChain pro automatizaci a optimalizaci obsahu na sociálních sítích. Tento asistent kombinuje sílu umělé inteligence s pokročilými analytickými nástroji pro vytváření, optimalizaci a správu obsahu napříč všemi hlavními sociálními platformami.

## 🌟 Klíčové Funkce

### 🎯 Generování Obsahu
- **Multi-platformní podpora**: LinkedIn, Twitter, Facebook, Instagram, YouTube, TikTok, Pinterest
- **Inteligentní adaptace**: Automatické přizpůsobení obsahu pro každou platformu
- **Pokročilé tóny**: Profesionální, casualní, inspirativní, humorný, edukativní
- **Klíčová slova**: Integrace SEO klíčových slov pro lepší dosah
- **Hashtag optimalizace**: Automatické generování relevantních hashtagů

### 📊 Analytické Nástroje
- **Analýza sentimentu**: Detekce emocí a tónu obsahu
- **Predikce engagement**: AI-powered odhad výkonu příspěvků
- **Porovnání platforem**: Analýza výkonu napříč sociálními sítěmi
- **Trending topics**: Sledování aktuálních trendů podle odvětví
- **Historie uživatele**: Analýza vzorců a doporučení pro zlepšení

### 🧪 A/B Testování
- **Automatické varianty**: Generování alternativních verzí obsahu
- **Výkonnostní metriky**: Sledování engagement, dosahu a konverzí
- **Statistické vyhodnocení**: Určení vítězných variant
- **Poznatky a doporučení**: Učení se z výsledků testů
- **Různé typy testů**: Optimalizace, tón, délka, CTA, hashtags

### 🔒 Bezpečnost a Autentifikace
- **JWT autentifikace**: Bezpečné přihlašování a správa sessions
- **Rate limiting**: Ochrana před zneužitím API
- **Input validace**: Sanitizace a validace všech vstupů
- **API klíče**: Správa přístupových oprávnění
- **Audit logy**: Sledování všech aktivit

### 🚀 Produkční Nasazení
- **Docker kontejnerizace**: Snadné nasazení a škálování
- **Docker Compose**: Kompletní stack s Redis a monitoring
- **Automatické testy**: Komplexní testovací sada
- **Health checks**: Monitoring stavu aplikace
- **Deployment skripty**: Automatizované nasazení

## 🛠️ Technologie

- **Backend**: FastAPI 0.104.1
- **AI Framework**: LangChain + OpenAI GPT
- **Frontend UI**: Streamlit 1.28.1
- **Databáze**: SQLAlchemy (SQLite/PostgreSQL)
- **Autentifikace**: JWT + bcrypt
- **Cache**: Redis
- **Vizualizace**: Plotly + Pandas
- **Kontejnerizace**: Docker + Docker Compose
- **Testování**: pytest + FastAPI TestClient

## 🎨 Streamlit Uživatelské Rozhraní

Aplikace obsahuje moderní webové uživatelské rozhraní postavené na Streamlit frameworku, které poskytuje intuitivní přístup ke všem funkcím AI asistenta.

### Rychlé Spuštění UI

```bash
# 1. Spusťte FastAPI server (v jednom terminálu)
python main.py

# 2. Spusťte Streamlit UI (v druhém terminálu)
cd streamlit_ui
streamlit run main.py --server.port 8501

# Nebo použijte připravený skript
./streamlit_ui/run_streamlit.sh
```

### Přístup k Aplikaci

- **FastAPI Backend**: http://localhost:8000
- **Swagger Dokumentace**: http://localhost:8000/docs
- **Streamlit UI**: http://localhost:8501

### Demo Přihlašovací Údaje

```
Email: petr.sovadina9@gmail.com
Heslo: demo123
```

### Funkcionality UI

- **🏠 Domovská Stránka**: Přehled a rychlé akce
- **✍️ Generování Obsahu**: Interaktivní formulář pro tvorbu příspěvků
- **📊 Analytics Dashboard**: Vizualizace výkonu s Plotly grafy
- **🧪 A/B Testování**: Pokročilé testovací nástroje
- **⚙️ Nastavení**: Uživatelské preference a konfigurace

### Architektura UI

```
streamlit_ui/
├── main.py                 # Hlavní Streamlit aplikace
├── api_client.py          # API klient pro komunikaci s backendem
├── auth_ui.py             # Autentifikační komponenty
├── requirements.txt       # UI závislosti
├── .streamlit/config.toml # Streamlit konfigurace
├── run_streamlit.sh       # Spouštěcí skript
└── STREAMLIT_UI_GUIDE.md  # Detailní průvodce UI
```

### Klíčové Vlastnosti UI

- **Responzivní Design**: Optimalizováno pro desktop i mobil
- **Real-time API Integrace**: Živé připojení k FastAPI backendu
- **Pokročilá Autentifikace**: JWT tokeny s session management
- **Interaktivní Vizualizace**: Plotly grafy pro analytics
- **Multi-platformní Podpora**: 7 sociálních platforem
- **Error Handling**: Robustní zpracování chyb
- **Monitoring**: Prometheus + Grafana (volitelné)

## 📋 Požadavky

- Python 3.11+
- OpenAI API klíč
- Docker a Docker Compose (pro produkční nasazení)
- Redis (volitelné, pro cache)

## 🚀 Rychlé Spuštění

### Lokální Vývoj

```bash
# Klonování repozitáře
git clone <repository-url>
cd social_media_ai_assistant

# Vytvoření virtuálního prostředí
python -m venv venv
source venv/bin/activate  # Linux/Mac
# nebo
venv\Scripts\activate  # Windows

# Instalace závislostí
pip install -r requirements.txt

# Konfigurace prostředí
cp .env.example .env
# Upravte .env soubor s vašimi API klíči

# Spuštění aplikace
python main.py
```

### Docker Nasazení

```bash
# Rychlé spuštění
docker-compose up -d

# Nebo použijte deployment skript
./deploy.sh development
```

### Produkční Nasazení

```bash
# Konfigurace produkčního prostředí
cp .env.production .env
# Upravte produkční konfigurace

# Nasazení s monitoring
./deploy.sh production
```

## 📚 API Dokumentace

Po spuštění aplikace je dostupná interaktivní dokumentace:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

### Hlavní Endpointy

#### Generování Obsahu
```http
POST /generate_post
Content-Type: application/json

{
  "topic": "Umělá inteligence v marketingu",
  "platform": "linkedin",
  "tone": "professional",
  "keywords": ["AI", "marketing", "automatizace"],
  "target_audience": "Marketingoví profesionálové"
}
```

#### Optimalizace Obsahu
```http
POST /optimize_content
Content-Type: application/json

{
  "content": "Původní text příspěvku",
  "platform": "linkedin",
  "optimization_goals": ["engagement", "reach"]
}
```

#### Analýza Sentimentu
```http
POST /analyze_sentiment
Content-Type: application/json

{
  "content": "Text pro analýzu sentimentu"
}
```

#### A/B Testování
```http
POST /ab_tests
Content-Type: application/json

{
  "user_id": "user123",
  "test_name": "Test optimalizace",
  "platform": "linkedin",
  "original_content": "Původní obsah",
  "test_type": "optimization"
}
```

## 🔧 Konfigurace

### Základní Konfigurace (.env)

```env
# OpenAI API
OPENAI_API_KEY=your-openai-api-key
OPENAI_API_BASE=https://api.openai.com/v1

# JWT
JWT_SECRET_KEY=your-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Databáze
DATABASE_URL=sqlite:///./social_media_ai.db

# CORS
CORS_ORIGINS=*
```

### Produkční Konfigurace

Viz `.env.production` pro kompletní produkční nastavení včetně:
- Databázové připojení
- Redis konfigurace
- SSL/TLS certifikáty
- Monitoring nastavení
- Email konfigurace

## 🧪 Testování

```bash
# Spuštění všech testů
python test_suite.py

# Nebo pomocí pytest
pytest test_suite.py -v

# Testování v Docker kontejneru
docker-compose run --rm api python -m pytest test_suite.py
```

### Testovací Pokrytí

- ✅ Autentifikace a autorizace
- ✅ Generování obsahu pro všechny platformy
- ✅ Optimalizace a analýza obsahu
- ✅ A/B testování workflow
- ✅ Bezpečnostní validace
- ✅ Rate limiting
- ✅ Error handling
- ✅ Performance testy

## 📊 Monitoring a Metriky

### Základní Monitoring

```bash
# Health check
curl http://localhost:8000/health

# Metriky aplikace
curl http://localhost:8000/metrics
```

### Pokročilé Monitoring (Produkce)

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)
- **Aplikační logy**: `docker-compose logs -f api`

## 🔐 Bezpečnost

### Implementované Bezpečnostní Opatření

1. **JWT Autentifikace**: Bezpečné tokeny s expirací
2. **Rate Limiting**: Ochrana před DDoS útoky
3. **Input Sanitizace**: Prevence XSS a injection útoků
4. **CORS Konfigurace**: Kontrola cross-origin požadavků
5. **Secure Headers**: Bezpečnostní HTTP hlavičky
6. **API Key Management**: Správa přístupových oprávnění

### Bezpečnostní Doporučení

- Změňte výchozí JWT secret key
- Používejte HTTPS v produkci
- Pravidelně aktualizujte závislosti
- Monitorujte podezřelé aktivity
- Implementujte backup strategie

## 🚀 Nasazení do Produkce

### Cloud Platformy

#### AWS
```bash
# ECS Deployment
aws ecs create-service --service-name social-media-ai --task-definition social-media-ai:1

# Lambda Deployment (pro menší zátěž)
serverless deploy
```

#### Google Cloud
```bash
# Cloud Run
gcloud run deploy social-media-ai --image gcr.io/project/social-media-ai

# GKE
kubectl apply -f k8s/
```

#### Azure
```bash
# Container Instances
az container create --resource-group myResourceGroup --name social-media-ai

# App Service
az webapp create --resource-group myResourceGroup --plan myAppServicePlan --name social-media-ai
```

### Škálování

- **Horizontální**: Více instancí za load balancerem
- **Vertikální**: Zvýšení CPU/RAM pro jednotlivé instance
- **Auto-scaling**: Automatické škálování podle zátěže
- **Database**: Použití managed databázových služeb

## 🤝 Přispívání

1. Fork repozitáře
2. Vytvořte feature branch (`git checkout -b feature/nova-funkce`)
3. Commitněte změny (`git commit -am 'Přidání nové funkce'`)
4. Push do branch (`git push origin feature/nova-funkce`)
5. Vytvořte Pull Request

### Coding Standards

- Používejte type hints
- Dodržujte PEP 8
- Přidejte testy pro nové funkce
- Aktualizujte dokumentaci
- Používejte české komentáře pro business logiku

## 📝 Changelog

### v1.0.0 (2024-09-23)
- ✨ Kompletní přepracování architektury
- 🚀 Přidání 7 nových sociálních platforem
- 📊 Implementace pokročilých analytických nástrojů
- 🧪 A/B testování s automatickým vyhodnocením
- 🔒 Kompletní bezpečnostní systém s JWT
- 🐳 Docker kontejnerizace a deployment skripty
- 🧪 Komplexní testovací sada
- 📚 Aktualizovaná dokumentace

### v0.1.0 (Původní verze)
- 🎯 Základní generování obsahu pro LinkedIn
- 📅 Jednoduché plánování příspěvků
- 💾 SQLite databáze
- 📖 Základní dokumentace

## 🆘 Podpora

### Časté Problémy

**Q: API vrací 401 Unauthorized**
A: Zkontrolujte platnost JWT tokenu nebo API klíče

**Q: Generování obsahu je pomalé**
A: Zkontrolujte připojení k OpenAI API a zvažte cache

**Q: Docker kontejner se nespustí**
A: Ověřte, že jsou nastavené všechny environment variables

### Kontakt

- **Email**: support@yourdomain.com
- **Issues**: GitHub Issues
- **Dokumentace**: Wiki sekce
- **Community**: Discord server

## 📄 Licence

MIT License - viz [LICENSE](LICENSE) soubor pro detaily.

## 🙏 Poděkování

- OpenAI za GPT API
- LangChain komunita
- FastAPI tým
- Všem přispěvatelům

---

**Vytvořeno s ❤️ pro efektivní správu sociálních sítí**

