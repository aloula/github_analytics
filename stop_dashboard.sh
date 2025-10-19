#!/bin/bash

# Script para parar o GitHub Analytics Dashboard e PostgreSQL

echo "🛑 Parando GitHub Analytics Dashboard..."

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Para Streamlit
print_status "Parando Streamlit..."
pkill -f "streamlit run" 2>/dev/null
if [ $? -eq 0 ]; then
    print_success "Streamlit parado"
else
    print_warning "Nenhum processo Streamlit encontrado"
fi

# Para PostgreSQL
print_status "Parando PostgreSQL..."

# Tenta Docker Compose primeiro
if command -v docker-compose >/dev/null 2>&1 && [ -f "docker-compose.yml" ]; then
    print_status "Usando Docker Compose..."
    docker-compose down
    if [ $? -eq 0 ]; then
        print_success "PostgreSQL parado via Docker Compose"
    else
        print_warning "Erro ao parar via Docker Compose"
    fi
else
    # Fallback para docker stop
    if docker ps | grep -q "github-analytics-db"; then
        print_status "Parando container PostgreSQL..."
        docker stop github-analytics-db
        if [ $? -eq 0 ]; then
            print_success "Container PostgreSQL parado"
        else
            print_warning "Erro ao parar container"
        fi
    else
        print_warning "Container PostgreSQL não está rodando"
    fi
fi

echo ""
print_success "🎉 Dashboard parado com sucesso!"
echo ""
print_status "Para iniciar novamente: ./start_dashboard.sh"