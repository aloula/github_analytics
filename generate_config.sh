#!/bin/bash

# Script para gerar configuração inicial com senhas seguras

echo "🔐 Gerador de Configuração Segura - GitHub Analytics"
echo "================================================="

# Gera senha segura para PostgreSQL
POSTGRES_PASSWORD=$(openssl rand -base64 16 | tr -d "=+/" | cut -c1-16)

# Cria arquivo .env se não existir
if [ ! -f ".env" ]; then
    echo "📝 Criando arquivo .env com senhas seguras..."
    
    cat > .env << EOF
# Configurações do GitHub Analytics - GERADO AUTOMATICAMENTE

# OBRIGATÓRIO: URL completa do banco de dados
DATABASE_URL=postgresql://postgres:${POSTGRES_PASSWORD}@localhost:5432/github_analytics

# OBRIGATÓRIO: Token do GitHub para API
# Obtenha em: https://github.com/settings/tokens
GITHUB_TOKEN=SEU_TOKEN_GITHUB_AQUI

# Senha do PostgreSQL (gerada automaticamente)
POSTGRES_PASSWORD=${POSTGRES_PASSWORD}

# Configurações do Streamlit
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=localhost

# IMPORTANTE: Este arquivo contém senhas - NUNCA faça commit no git!
EOF
    
    echo "✅ Arquivo .env criado com senha segura"
    echo "🔑 Senha PostgreSQL gerada: ${POSTGRES_PASSWORD}"
    echo ""
    echo "⚠️  PRÓXIMOS PASSOS:"
    echo "1. Edite o arquivo .env"
    echo "2. Substitua 'SEU_TOKEN_GITHUB_AQUI' pelo seu token do GitHub"
    echo "3. Obtenha o token em: https://github.com/settings/tokens"
    echo "4. Nunca faça commit do arquivo .env!"
    
else
    echo "⚠️  Arquivo .env já existe. Não foi alterado."
    echo "💡 Para recriar, delete o arquivo .env primeiro"
fi

echo ""
echo "🔐 Para gerar nova senha PostgreSQL:"
echo "   openssl rand -base64 16 | tr -d '=+/' | cut -c1-16"