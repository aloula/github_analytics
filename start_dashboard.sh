#!/bin/bash

# Script de inicialização do GitHub Analytics Dashboard

echo "🚀 Iniciando GitHub Analytics Dashboard..."

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para printar com cor
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verifica se está no diretório correto
if [ ! -f "streamlit_app.py" ]; then
    print_error "Execute este script a partir do diretório github-analytics"
    exit 1
fi

# Ativa o ambiente virtual
print_status "Ativando ambiente virtual..."
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
    print_success "Ambiente virtual ativado"
else
    print_error "Ambiente virtual não encontrado"
    print_warning "Execute: python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Verifica se Docker está disponível
if ! command -v docker >/dev/null 2>&1; then
    print_error "Docker não encontrado!"
    print_error "Instale Docker primeiro: https://docs.docker.com/get-docker/"
    exit 1
fi

# Verifica se o PostgreSQL está rodando via Docker
print_status "Verificando PostgreSQL via Docker..."

# Prefere Docker Compose se disponível
if command -v docker-compose >/dev/null 2>&1 && [ -f "docker-compose.yml" ]; then
    print_status "Usando Docker Compose..."
    
    if docker-compose ps postgres | grep -q "Up"; then
        print_success "PostgreSQL está rodando (Docker Compose)"
    else
        print_warning "Iniciando PostgreSQL via Docker Compose..."
        docker-compose up -d postgres
        if [ $? -eq 0 ]; then
            print_success "PostgreSQL iniciado via Docker Compose"
            sleep 10  # Aguarda a inicialização
        else
            print_error "Erro ao iniciar PostgreSQL via Docker Compose"
            exit 1
        fi
    fi
else
    # Fallback para docker run
    print_status "Usando docker run..."
    
    if docker ps | grep -q "github-analytics-db"; then
        print_success "PostgreSQL está rodando"
    elif docker ps -a | grep -q "github-analytics-db"; then
        print_warning "Container PostgreSQL existe mas está parado. Iniciando..."
        docker start github-analytics-db
        if [ $? -eq 0 ]; then
            print_success "PostgreSQL iniciado"
            sleep 8  # Aguarda a inicialização
        else
            print_error "Falha ao iniciar container PostgreSQL"
            exit 1
        fi
    else
        print_warning "Container PostgreSQL não encontrado. Criando..."
        POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-$(openssl rand -base64 12)}
        print_status "Senha do PostgreSQL: ${POSTGRES_PASSWORD}"
        docker run -d --name github-analytics-db \
            -e POSTGRES_PASSWORD=${POSTGRES_PASSWORD} \
            -e POSTGRES_DB=github_analytics \
            -p 5432:5432 \
            -v github_analytics_data:/var/lib/postgresql/data \
            postgres:15
        
        if [ $? -eq 0 ]; then
            print_success "PostgreSQL criado e iniciado"
            sleep 12  # Aguarda a inicialização completa
        else
            print_error "Falha ao criar container PostgreSQL"
            print_error "Verifique se o Docker está instalado e rodando"
            exit 1
        fi
    fi
fi

# Define variáveis de ambiente
if [ -z "$DATABASE_URL" ]; then
    POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-senha123}
    export DATABASE_URL="postgresql://postgres:${POSTGRES_PASSWORD}@localhost:5432/github_analytics"
    print_warning "Usando DATABASE_URL padrão. Configure DATABASE_URL para produção."
fi

# Verifica se há dados no banco
print_status "Verificando dados no banco..."
python -c "
import os
import sys
sys.path.append('src')
try:
    from github_analytics.models import DatabaseManager
    db = DatabaseManager('$DATABASE_URL')
    session = db.get_session()
    from github_analytics.models import Repository
    repos = session.query(Repository).count()
    session.close()
    if repos > 0:
        print(f'✅ {repos} repositório(s) encontrado(s)')
    else:
        print('⚠️  Nenhum repositório encontrado. Execute:')
        print('   python -m github_analytics extract --repo owner/repo --days 30')
except Exception as e:
    print(f'⚠️  Erro ao verificar dados: {str(e)}')
    print('   Banco pode estar inicializando ou sem dados')
"

# Determina a porta disponível
PORT=8501
while lsof -i:$PORT >/dev/null 2>&1; do
    PORT=$((PORT + 1))
done

print_status "Iniciando Streamlit na porta $PORT..."
print_success "Dashboard será aberto em: http://localhost:$PORT"

# Função para cleanup ao sair
cleanup() {
    print_status "Encerrando dashboard..."
    print_warning "PostgreSQL continuará rodando em Docker"
    print_warning "Para parar PostgreSQL: docker stop github-analytics-db"
    print_warning "Ou com Docker Compose: docker-compose down"
}

# Configura trap para cleanup
trap cleanup EXIT

# Inicia o Streamlit
print_warning "Pressione Ctrl+C para parar o dashboard"
streamlit run streamlit_app.py --server.port $PORT --server.address localhost --server.headless true

print_status "Dashboard encerrado."
