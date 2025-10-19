#!/bin/bash

# 🧹 Script de Limpeza do GitHub Analytics
# Remove arquivos temporários e otimiza o projeto

echo "🧹 Iniciando limpeza do projeto GitHub Analytics..."

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Verifica se está no diretório correto
if [ ! -f "streamlit_app.py" ]; then
    echo "❌ Execute este script no diretório raiz do projeto"
    exit 1
fi

print_status "Removendo arquivos temporários..."

# Remove __pycache__
find . -name "__pycache__" -type d -not -path "./.venv/*" -exec rm -rf {} + 2>/dev/null
print_success "Diretórios __pycache__ removidos"

# Remove arquivos .pyc
find . -name "*.pyc" -not -path "./.venv/*" -delete 2>/dev/null
print_success "Arquivos .pyc removidos"

# Remove logs grandes (mantém apenas últimas 100 linhas)
if [ -f "logs/github_analytics.log" ]; then
    if [ $(wc -l < logs/github_analytics.log) -gt 1000 ]; then
        tail -100 logs/github_analytics.log > logs/github_analytics.log.tmp
        mv logs/github_analytics.log.tmp logs/github_analytics.log
        print_success "Log truncado para últimas 100 linhas"
    fi
fi

# Remove arquivos backup temporários
rm -f *_backup.py *_temp.py *_old.py 2>/dev/null
print_success "Arquivos backup temporários removidos"

# Remove egg-info se existir
rm -rf src/*.egg-info 2>/dev/null

# Otimiza Docker (remove containers parados)
if command -v docker >/dev/null 2>&1; then
    print_status "Limpando containers Docker parados..."
    docker container prune -f >/dev/null 2>&1
    print_success "Docker otimizado"
fi

# Estatísticas finais
echo ""
echo "📊 Estatísticas do projeto:"
echo "   📁 Arquivos Python: $(find . -name "*.py" -not -path "./.venv/*" | wc -l)"
echo "   📝 Linhas de código: $(find . -name "*.py" -not -path "./.venv/*" -exec wc -l {} + 2>/dev/null | tail -1 | awk '{print $1}')"
echo "   📚 Documentos: $(find docs/ -name "*.md" | wc -l)"
echo "   💾 Tamanho projeto: $(du -sh . --exclude=.venv 2>/dev/null | cut -f1)"

echo ""
print_success "🎉 Limpeza concluída! Projeto otimizado."