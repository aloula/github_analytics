#!/bin/bash

# 🚀 GitHub Analytics Dashboard - Script de Instalação Automática
# Este script configura automaticamente todo o ambiente necessário

set -e  # Para o script se houver erro

echo "🚀 GitHub Analytics Dashboard - Instalação Automática"
echo "======================================================"

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Função para imprimir mensagens coloridas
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
    print_error "Execute este script no diretório raiz do projeto github-analytics"
    exit 1
fi

print_status "Iniciando instalação do GitHub Analytics Dashboard..."

# 1. Verifica Python
print_status "1/7 - Verificando Python 3.8+..."
if ! python3 --version >/dev/null 2>&1; then
    print_error "Python 3 não encontrado. Instale Python 3.8+ primeiro."
    exit 1
fi

python_version=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
print_success "Python $python_version encontrado"

# 2. Instala pip se necessário
print_status "2/7 - Verificando pip..."
if ! python3 -m pip --version >/dev/null 2>&1; then
    print_warning "pip não encontrado. Instalando..."
    sudo apt update
    sudo apt install -y python3-pip python3-dev
fi
print_success "pip disponível"

# 3. Cria ambiente virtual
print_status "3/7 - Configurando ambiente virtual..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    print_success "Ambiente virtual criado"
else
    print_success "Ambiente virtual já existe"
fi

# Ativa ambiente virtual
source .venv/bin/activate
print_success "Ambiente virtual ativado"

# 4. Instala dependências
print_status "4/7 - Instalando dependências Python..."
pip install --upgrade pip
pip install -r requirements.txt
print_success "Dependências instaladas"

# 5. Configura PostgreSQL via Docker
print_status "5/7 - Configurando PostgreSQL via Docker..."

# Verifica se Docker está instalado
if ! command -v docker >/dev/null 2>&1; then
    print_error "Docker não encontrado. Instale Docker primeiro:"
    print_error "  curl -fsSL https://get.docker.com -o get-docker.sh"
    print_error "  sudo sh get-docker.sh"
    exit 1
fi

# Prefere Docker Compose se disponível
if command -v docker-compose >/dev/null 2>&1; then
    print_status "Usando Docker Compose para PostgreSQL..."
    
    # Verifica se já está rodando
    if docker-compose ps | grep -q "github-analytics-db"; then
        print_success "PostgreSQL já está rodando via Docker Compose"
    else
        print_status "Iniciando PostgreSQL com Docker Compose..."
        docker-compose up -d postgres
        if [ $? -eq 0 ]; then
            print_success "PostgreSQL iniciado via Docker Compose"
            sleep 15  # Aguarda inicialização
        else
            print_error "Erro ao iniciar PostgreSQL via Docker Compose"
            exit 1
        fi
    fi
else
    # Fallback para docker run
    print_status "Docker Compose não encontrado. Usando docker run..."
    
    # Verifica se o container já existe
    if docker ps -a --format 'table {{.Names}}' | grep -q "github-analytics-db"; then
        print_warning "Container PostgreSQL já existe"
        # Inicia o container se estiver parado
        if ! docker ps --format 'table {{.Names}}' | grep -q "github-analytics-db"; then
            print_status "Iniciando container PostgreSQL..."
            docker start github-analytics-db
        fi
        print_success "PostgreSQL rodando via Docker"
    else
        print_status "Criando container PostgreSQL..."
        POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-senha123}
        docker run -d --name github-analytics-db \
            -e POSTGRES_PASSWORD=${POSTGRES_PASSWORD} \
            -e POSTGRES_DB=github_analytics \
            -p 5432:5432 \
            -v github_analytics_data:/var/lib/postgresql/data \
            postgres:15
        
        if [ $? -eq 0 ]; then
            print_success "Container PostgreSQL criado e rodando"
            sleep 15  # Aguarda inicialização
        else
            print_error "Erro ao criar container PostgreSQL"
            exit 1
        fi
    fi
fi

# 6. Cria arquivo .env se não existir
print_status "6/7 - Configurando arquivo de ambiente..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success "Arquivo .env criado"
        print_warning "IMPORTANTE: Edite .env e adicione seu GITHUB_TOKEN"
        print_warning "Obtenha seu token em: https://github.com/settings/tokens"
    else
        print_error "Arquivo .env.example não encontrado"
    fi
else
    print_success "Arquivo .env já existe"
fi

# 7. Testa a instalação
print_status "7/7 - Testando instalação..."

# Testa importação do Streamlit
if python3 -c "import streamlit" 2>/dev/null; then
    print_success "Streamlit instalado corretamente"
else
    print_error "Erro na instalação do Streamlit"
    exit 1
fi

# Testa conexão com PostgreSQL
print_status "Testando conexão com PostgreSQL..."
sleep 5  # Aguarda Docker inicializar
POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-senha123}
if python3 -c "import psycopg2; psycopg2.connect('postgresql://postgres:${POSTGRES_PASSWORD}@localhost:5432/github_analytics')" 2>/dev/null; then
    print_success "Conexão com PostgreSQL funcional"
else
    print_warning "Problema na conexão com PostgreSQL. Container pode ainda estar inicializando."
    print_warning "Teste manualmente: docker logs github-analytics-db"
fi

echo ""
echo "🎉 INSTALAÇÃO CONCLUÍDA COM SUCESSO!"
echo "=================================="
echo ""
echo "🔥 PRÓXIMOS PASSOS:"
echo ""
echo "1. 🔑 Configure seu GitHub Token:"
echo "   - Acesse: https://github.com/settings/tokens"
echo "   - Crie um token com permissões: repo, read:user, read:org"
echo "   - Edite: .env"
echo "   - Adicione: GITHUB_TOKEN=seu_token_aqui"
echo ""
echo "2. � Verifique se PostgreSQL está rodando:"
echo "   docker ps | grep github-analytics-db"
echo ""
echo "3. �🚀 Inicie o Dashboard:"
echo "   ./start_dashboard.sh"
echo "   # ou manualmente:"
echo "   source .venv/bin/activate && streamlit run streamlit_app.py"
echo ""
echo "4. 🌐 Acesse: http://localhost:8501"
echo ""
echo "5. 📊 Para extrair dados de um repositório:"
echo "   python -m github_analytics extract --repo facebook/react --days 30"
echo ""
echo "📚 Documentação completa em: docs/README.md"
echo ""
echo "✅ Use './start_dashboard.sh' para iniciar rapidamente!"