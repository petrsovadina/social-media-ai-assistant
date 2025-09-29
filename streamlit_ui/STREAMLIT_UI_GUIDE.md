# 🎨 Streamlit UI Průvodce pro AI Osobního Asistenta pro Sociální Sítě

## 📋 Obsah

1. [Úvod](#úvod)
2. [Instalace a Spuštění](#instalace-a-spuštění)
3. [Architektura UI](#architektura-ui)
4. [Funkcionality](#funkcionalities)
5. [Autentifikace](#autentifikace)
6. [API Integrace](#api-integrace)
7. [Troubleshooting](#troubleshooting)
8. [Rozšíření a Customizace](#rozšíření-a-customizace)

## 🚀 Úvod

Streamlit uživatelské rozhraní poskytuje intuitivní a moderní webové rozhraní pro AI Osobního Asistenta pro Sociální Sítě. Aplikace je navržena s důrazem na uživatelskou přívětivost a poskytuje kompletní sadu nástrojů pro správu obsahu sociálních sítí.

### Klíčové Vlastnosti

- **Responzivní Design**: Optimalizováno pro desktop i mobilní zařízení
- **Real-time API Integrace**: Živé připojení k FastAPI backendu
- **Pokročilá Autentifikace**: Bezpečné přihlašování s JWT tokeny
- **Interaktivní Vizualizace**: Plotly grafy pro analytics
- **Multi-platformní Podpora**: 7 sociálních platforem
- **A/B Testování**: Pokročilé testovací nástroje

## 🛠️ Instalace a Spuštění

### Předpoklady

```bash
# Python 3.11+
# FastAPI server běžící na portu 8000
```

### Rychlé Spuštění

```bash
# 1. Přejděte do adresáře Streamlit UI
cd social_media_ai_assistant/streamlit_ui

# 2. Nainstalujte závislosti
pip install -r requirements.txt

# 3. Spusťte aplikaci
streamlit run main.py --server.port 8501 --server.address 0.0.0.0

# Nebo použijte připravený skript
chmod +x run_streamlit.sh
./run_streamlit.sh
```

### Konfigurace

Aplikace automaticky detekuje běžící FastAPI server na `http://localhost:8000`. Pro změnu konfigurace upravte:

```python
# api_client.py
API_BASE_URL = "http://localhost:8000"  # Změňte podle potřeby
```

## 🏗️ Architektura UI

### Struktura Souborů

```
streamlit_ui/
├── main.py                 # Hlavní Streamlit aplikace
├── api_client.py          # API klient pro komunikaci s backendem
├── auth_ui.py             # Autentifikační komponenty
├── requirements.txt       # Python závislosti
├── .streamlit/
│   └── config.toml       # Streamlit konfigurace
└── run_streamlit.sh      # Spouštěcí skript
```

### Komponenty

#### 1. Hlavní Aplikace (main.py)

Obsahuje všechny stránky a hlavní logiku UI:

- **Domovská stránka**: Přehled a rychlé akce
- **Generování Obsahu**: Formulář pro tvorbu příspěvků
- **Analytics Dashboard**: Vizualizace výkonu
- **A/B Testování**: Nástroje pro testování variant
- **Nastavení**: Uživatelské preference

#### 2. API Klient (api_client.py)

Zajišťuje komunikaci s FastAPI backendem:

```python
class APIClient:
    def generate_post(self, data: Dict) -> Dict
    def optimize_content(self, data: Dict) -> Dict
    def analyze_sentiment(self, content: str) -> Dict
    def predict_engagement(self, content: str, platform: str) -> Dict
    def create_ab_test(self, data: Dict) -> Dict
    # ... další metody
```

#### 3. Autentifikace (auth_ui.py)

Spravuje uživatelské přihlašování a session management:

- JWT token handling
- Session state management
- Uživatelské profily
- Bezpečnostní kontroly

## 🎯 Funkcionality

### 1. Generování Obsahu

**Lokace**: Navigace → "✍️ Generování Obsahu"

Umožňuje vytváření optimalizovaného obsahu pro různé sociální platformy:

#### Formulář Parametry:
- **Téma příspěvku**: Hlavní téma nebo popis obsahu
- **Platforma**: LinkedIn, Twitter, Facebook, Instagram, YouTube, TikTok, Pinterest
- **Tón komunikace**: Profesionální, Casualní, Přátelský, Humorný, Inspirativní
- **Klíčová slova**: Oddělená čárkami pro SEO optimalizaci
- **Cílové publikum**: Specifikace target audience
- **Maximální délka**: Slider pro kontrolu délky obsahu

#### Výstup:
- Vygenerovaný text příspěvku
- Navržené hashtags
- Metadata (platforma, délka, tón)
- Akční tlačítka pro další zpracování

#### Pokročilé Funkce:
- **Optimalizace obsahu**: Vylepšení pro lepší engagement
- **Analýza sentimentu**: Detekce emocí a tónu
- **Predikce engagement**: Odhad výkonu příspěvku
- **A/B test creation**: Vytvoření variant pro testování

### 2. Analytics Dashboard

**Lokace**: Navigace → "📊 Analytics Dashboard"

Poskytuje komplexní přehled výkonu obsahu:

#### Taby:
- **📈 Přehled**: Celkové metriky a KPIs
- **💭 Sentiment**: Analýza emocí v obsahu
- **🎯 Engagement**: Detailní engagement metriky
- **📊 Trendy**: Aktuální trendy a témata

#### Vizualizace:
- **Sloupcové grafy**: Počet příspěvků podle platforem
- **Line charts**: Engagement vs dosah
- **Metriky karty**: Klíčové ukazatele výkonu
- **Heatmapy**: Časové vzory aktivity

#### Demo Data:
Aplikace obsahuje realistická demo data pro demonstraci funkcionalit.

### 3. A/B Testování

**Lokace**: Navigace → "🧪 A/B Testování"

Pokročilý systém pro testování variant obsahu:

#### Taby:
- **🆕 Nový Test**: Vytvoření nového A/B testu
- **📊 Aktivní Testy**: Přehled běžících testů
- **📈 Výsledky**: Analýza dokončených testů

#### Typy Testů:
- **🔧 Optimalizace**: Testování optimalizovaných variant
- **🎭 Tón**: Porovnání různých tónů komunikace
- **📝 Obsah**: Testování různých obsahových přístupů
- **🏷️ Hashtags**: Optimalizace hashtagů

#### Metriky:
- Engagement rate
- Click-through rate
- Conversion rate
- Reach a impressions

### 4. Nastavení

**Lokace**: Navigace → "⚙️ Nastavení"

Správa uživatelských preferencí a konfigurace:

#### Sekce:
- **👤 Profil**: Základní informace o uživateli
- **🔔 Notifikace**: Nastavení upozornění
- **🎨 Vzhled**: Customizace UI
- **🔐 Bezpečnost**: Správa hesel a tokenů
- **📊 Analytics**: Nastavení sledování
- **🌐 Platformy**: Konfigurace sociálních sítí

## 🔐 Autentifikace

### Přihlašovací Systém

Aplikace používá bezpečný autentifikační systém s následujícími funkcemi:

#### Demo Přihlašovací Údaje:
```
Email: petr.sovadina9@gmail.com
Heslo: demo123
```

#### Funkce:
- **JWT Token Management**: Automatické obnovování tokenů
- **Session Persistence**: Zapamatování přihlášení
- **Secure Storage**: Bezpečné ukládání credentials
- **Auto-logout**: Automatické odhlášení po vypršení

#### Bezpečnostní Opatření:
- Rate limiting na přihlašování
- Šifrování citlivých dat
- HTTPS enforcement (v produkci)
- Input sanitization

### Uživatelské Role

Systém podporuje různé úrovně přístupu:

- **Demo User**: Omezený přístup k demo funkcím
- **Standard User**: Plný přístup k základním funkcím
- **Premium User**: Přístup k pokročilým funkcím
- **Admin**: Správa systému a uživatelů

## 🔌 API Integrace

### Komunikace s Backendem

Streamlit UI komunikuje s FastAPI backendem pomocí REST API:

#### Endpoints:
```python
# Generování obsahu
POST /generate_post
POST /optimize_content

# Analytics
POST /analyze_sentiment
POST /predict_engagement
GET /analytics/overview

# A/B Testing
POST /ab_tests
GET /ab_tests/{user_id}
PUT /ab_tests/{test_id}

# Autentifikace
POST /auth/login
POST /auth/refresh
POST /auth/logout
```

#### Error Handling:

Aplikace implementuje robustní error handling:

```python
def handle_api_error(error_dict: Dict[str, Any], context: str = ""):
    """Zpracuje API chybu a zobrazí uživateli"""
    if "error" in error_dict:
        st.error(f"❌ Chyba při {context}: {error_dict['error']}")
        return False
    return True
```

#### Caching:

Pro optimalizaci výkonu používá Streamlit caching:

```python
@st.cache_data(ttl=300)  # Cache na 5 minut
def get_cached_api_info(base_url: str) -> Dict[str, Any]:
    """Cachovaná verze API info"""
    # ...
```

## 🐛 Troubleshooting

### Časté Problémy a Řešení

#### 1. Aplikace se nespustí

**Problém**: `streamlit: command not found`

**Řešení**:
```bash
# Instalace Streamlit
pip install streamlit

# Nebo spuštění přes Python modul
python -m streamlit run main.py
```

#### 2. API server není dostupný

**Problém**: "❌ API server není dostupný"

**Řešení**:
```bash
# Ověřte, že FastAPI server běží
curl http://localhost:8000/health

# Spusťte FastAPI server
cd social_media_ai_assistant
python main.py
```

#### 3. Chyby při přihlašování

**Problém**: Autentifikace selhává

**Řešení**:
- Ověřte demo přihlašovací údaje
- Zkontrolujte API endpoint `/auth/login`
- Vyčistěte browser cache
- Restartujte Streamlit aplikaci

#### 4. Pomalé načítání

**Problém**: UI reaguje pomalu

**Řešení**:
```python
# Optimalizace cachování
@st.cache_data(ttl=600)
def expensive_operation():
    # ...

# Použití session state pro persistent data
if 'data' not in st.session_state:
    st.session_state.data = load_data()
```

#### 5. Chyby při generování obsahu

**Problém**: Generování selhává

**Řešení**:
- Zkontrolujte OpenAI API klíč v `.env`
- Ověřte připojení k internetu
- Zkontrolujte rate limity API

### Debug Mode

Pro debugging zapněte debug mode:

```bash
# Spuštění s debug informacemi
streamlit run main.py --logger.level=debug
```

### Logy

Aplikace loguje důležité události:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# V kódu
logger.info(f"User {user_id} generated content for {platform}")
logger.error(f"API error: {error_message}")
```

## 🎨 Rozšíření a Customizace

### Přidání Nových Stránek

1. **Vytvořte novou funkci** v `main.py`:

```python
def show_new_page():
    """Zobrazí novou stránku"""
    st.markdown("## 🆕 Nová Stránka")
    
    # Váš kód zde
    st.write("Obsah nové stránky")
```

2. **Přidejte do navigace**:

```python
# V show_sidebar()
page = st.selectbox(
    "Vyberte stránku:",
    [
        "🏠 Domů",
        "✍️ Generování Obsahu", 
        "📊 Analytics Dashboard",
        "🧪 A/B Testování",
        "🆕 Nová Stránka",  # Přidejte zde
        "⚙️ Nastavení"
    ]
)
```

3. **Přidejte routing**:

```python
# V main()
elif current_page == "🆕 Nová Stránka":
    show_new_page()
```

### Customizace Vzhledu

#### CSS Styly

Upravte CSS v `main.py`:

```python
st.markdown("""
<style>
    .custom-class {
        background-color: #f0f0f0;
        padding: 1rem;
        border-radius: 8px;
    }
    
    .stButton > button {
        background-color: #4CAF50;
        color: white;
    }
</style>
""", unsafe_allow_html=True)
```

#### Barevné Schéma

Upravte `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
```

### Přidání Nových API Endpointů

1. **Rozšiřte APIClient** v `api_client.py`:

```python
def new_endpoint(self, data: Dict) -> Dict:
    """Nový API endpoint"""
    try:
        response = self.session.post(
            f"{self.base_url}/new_endpoint",
            json=data,
            headers=self._get_headers(),
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}
```

2. **Použijte v UI**:

```python
# V příslušné stránce
result = api_client.new_endpoint(data)
if handle_api_error(result, "Nová funkce"):
    st.success("✅ Úspěch!")
    # Zpracujte výsledek
```

### Přidání Nových Vizualizací

Použijte Plotly pro interaktivní grafy:

```python
import plotly.express as px
import plotly.graph_objects as go

# Jednoduchý graf
fig = px.bar(data, x='platform', y='engagement')
st.plotly_chart(fig, use_container_width=True)

# Pokročilý graf
fig = go.Figure()
fig.add_trace(go.Scatter(x=dates, y=values, mode='lines+markers'))
fig.update_layout(title="Custom Visualization")
st.plotly_chart(fig, use_container_width=True)
```

### Přidání Nových Komponent

Vytvořte vlastní komponenty:

```python
def custom_metric_card(title: str, value: str, delta: str = None):
    """Vlastní metrická karta"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"**{title}**")
        st.markdown(f"# {value}")
    
    with col2:
        if delta:
            st.markdown(f"📈 {delta}")

# Použití
custom_metric_card("Engagement", "4.2%", "+0.3%")
```

## 📝 Závěr

Streamlit UI poskytuje kompletní a uživatelsky přívětivé rozhraní pro AI Osobního Asistenta pro Sociální Sítě. Díky modulární architektuře a dobře dokumentovanému kódu je snadné aplikaci rozšiřovat a customizovat podle specifických potřeb.

Pro další podporu a aktualizace navštivte oficiální dokumentaci nebo kontaktujte vývojový tým.

---

**Vytvořeno s ❤️ pro Petra Sovadinu**  
**AI Osobní Asistent pro Sociální Sítě v1.0.0**

