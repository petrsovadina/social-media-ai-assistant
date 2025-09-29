#!/bin/bash

# Deployment script pro AI Osobního Asistenta pro Sociální Sítě
# Použití: ./deploy.sh [development|production|staging]

set -e  # Ukončit při chybě

# Barvy pro výstup
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Funkce pro logování
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Kontrola argumentů
ENVIRONMENT=${1:-development}

if [[ ! "$ENVIRONMENT" =~ ^(development|production|staging)$ ]]; then
    log_error "Neplatné prostředí. Použijte: development, production, nebo staging"
    exit 1
fi

log_info "Spouštění deploymentu pro prostředí: $ENVIRONMENT"

# Kontrola závislostí
check_dependencies() {
    log_info "Kontrola závislostí..."
    
    if ! command -v docker &> /dev/null; then
        log_error "Docker není nainstalován"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose není nainstalován"
        exit 1
    fi
    
    log_success "Všechny závislosti jsou k dispozici"
}

# Příprava prostředí
prepare_environment() {
    log_info "Příprava prostředí..."
    
    # Vytvoření adresářů
    mkdir -p data logs ssl
    
    # Kopírování konfigurace podle prostředí
    if [[ "$ENVIRONMENT" == "production" ]]; then
        if [[ ! -f .env.production ]]; then
            log_error "Soubor .env.production neexistuje"
            exit 1
        fi
        cp .env.production .env
    elif [[ "$ENVIRONMENT" == "staging" ]]; then
        if [[ ! -f .env.staging ]]; then
            log_warning "Soubor .env.staging neexistuje, používám .env.example"
            cp .env.example .env
        else
            cp .env.staging .env
        fi
    else
        cp .env.example .env
    fi
    
    log_success "Prostředí připraveno"
}

# Build aplikace
build_application() {
    log_info "Buildování aplikace..."
    
    if [[ "$ENVIRONMENT" == "production" ]]; then
        docker-compose --profile production build --no-cache
    else
        docker-compose build
    fi
    
    log_success "Aplikace úspěšně zbuildována"
}

# Spuštění databázových migrací
run_migrations() {
    log_info "Spouštění databázových migrací..."
    
    # Vytvoření databázových tabulek
    docker-compose run --rm api python -c "
from models import Base, engine
Base.metadata.create_all(bind=engine)
print('Databázové tabulky vytvořeny')
"
    
    log_success "Migrace dokončeny"
}

# Spuštění testů
run_tests() {
    if [[ "$ENVIRONMENT" != "production" ]]; then
        log_info "Spouštění testů..."
        
        docker-compose run --rm api python -m pytest test_suite.py -v
        
        if [[ $? -eq 0 ]]; then
            log_success "Všechny testy prošly"
        else
            log_error "Některé testy selhaly"
            exit 1
        fi
    else
        log_info "Přeskakuji testy v produkčním prostředí"
    fi
}

# Spuštění aplikace
start_application() {
    log_info "Spouštění aplikace..."
    
    if [[ "$ENVIRONMENT" == "production" ]]; then
        docker-compose --profile production --profile monitoring up -d
    else
        docker-compose up -d
    fi
    
    # Čekání na spuštění
    log_info "Čekání na spuštění služeb..."
    sleep 10
    
    # Kontrola zdraví
    if curl -f http://localhost:8000/health > /dev/null 2>&1; then
        log_success "Aplikace je spuštěna a zdravá"
    else
        log_error "Aplikace nereaguje na health check"
        docker-compose logs api
        exit 1
    fi
}

# Zobrazení informací o deploymentu
show_deployment_info() {
    log_success "Deployment dokončen!"
    echo
    echo "=== Informace o deploymentu ==="
    echo "Prostředí: $ENVIRONMENT"
    echo "API URL: http://localhost:8000"
    echo "Swagger dokumentace: http://localhost:8000/docs"
    echo "Health check: http://localhost:8000/health"
    
    if [[ "$ENVIRONMENT" == "production" ]]; then
        echo "Grafana: http://localhost:3000 (admin/admin)"
        echo "Prometheus: http://localhost:9090"
    fi
    
    echo
    echo "=== Užitečné příkazy ==="
    echo "Zobrazit logy: docker-compose logs -f api"
    echo "Zastavit aplikaci: docker-compose down"
    echo "Restartovat: docker-compose restart api"
    echo "Vstoupit do kontejneru: docker-compose exec api bash"
}

# Cleanup funkce
cleanup() {
    if [[ $? -ne 0 ]]; then
        log_error "Deployment selhal"
        log_info "Spouštění cleanup..."
        docker-compose down
    fi
}

# Nastavení trap pro cleanup
trap cleanup EXIT

# Hlavní deployment proces
main() {
    log_info "=== AI Social Media Assistant Deployment ==="
    
    check_dependencies
    prepare_environment
    build_application
    run_migrations
    run_tests
    start_application
    show_deployment_info
}

# Spuštění main funkce
main

