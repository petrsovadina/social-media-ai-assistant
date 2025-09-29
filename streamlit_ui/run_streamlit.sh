#!/bin/bash

# Spouštěcí skript pro Streamlit UI
# Použití: ./run_streamlit.sh [development|production]

set -e

# Barvy pro výstup
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ENVIRONMENT=${1:-development}

echo -e "${BLUE}🚀 Spouštění Streamlit UI pro AI Social Media Assistant${NC}"
echo -e "${BLUE}Prostředí: $ENVIRONMENT${NC}"

# Kontrola závislostí
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}⚠️  Python3 není nainstalován${NC}"
    exit 1
fi

# Instalace závislostí pokud neexistují
if [ ! -d "venv" ]; then
    echo -e "${BLUE}📦 Vytváření virtuálního prostředí...${NC}"
    python3 -m venv venv
fi

# Aktivace virtuálního prostředí
source venv/bin/activate

# Instalace/aktualizace závislostí
echo -e "${BLUE}📦 Instalace závislostí...${NC}"
pip install -r requirements.txt

# Kontrola, zda běží FastAPI server
echo -e "${BLUE}🔍 Kontrola FastAPI serveru...${NC}"
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ FastAPI server běží${NC}"
else
    echo -e "${YELLOW}⚠️  FastAPI server neběží na http://localhost:8000${NC}"
    echo -e "${YELLOW}   Spusťte nejprve backend server:${NC}"
    echo -e "${YELLOW}   cd ../social_media_ai_assistant && python main.py${NC}"
    read -p "Pokračovat i bez běžícího serveru? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Spuštění Streamlit aplikace
echo -e "${GREEN}🎉 Spouštění Streamlit aplikace...${NC}"
echo -e "${GREEN}📱 Aplikace bude dostupná na: http://localhost:8501${NC}"
echo -e "${GREEN}🔗 FastAPI dokumentace: http://localhost:8000/docs${NC}"

if [ "$ENVIRONMENT" = "production" ]; then
    streamlit run main.py --server.headless true --server.enableCORS false
else
    streamlit run main.py
fi

