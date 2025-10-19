# 📊 GitHub Analytics Dashboard

**Aplicação completa para análise inteligente de repositórios GitHub com interface web interativa e chat com IA.**

## 🌟 Funcionalidades Principais

### 📈 **Dashboard Web Interativo**
- **6 Abas Especializadas**: Análise geral, desenvolvedores, PRs, comparações, SQL e chat
- **Interface Moderna**: Streamlit com CSS customizado e alinhamento profissional
- **Métricas em Tempo Real**: Dados atualizados com cache inteligente

### 🤖 **Chat com IA**
- **Linguagem Natural**: Faça perguntas em português sobre seus repositórios
- **Multi-repositório**: Analise todos os repos ou focar em um específico
- **MCP Server**: Integração com Model Context Protocol para processamento avançado

### 📊 **Análises Avançadas**
- **Métricas de Desenvolvedores**: Produtividade, commits, PRs por desenvolvedor
- **Insights de Pull Requests**: Análise de merge rate, tempo de review
- **Comparações**: Compare desenvolvedores e repositórios lado a lado
- **SQL Personalizado**: Execute suas próprias consultas no banco

### 🔧 **Extração de Dados**
- **CLI Completa**: Comandos para extrair dados do GitHub
- **PostgreSQL via Docker**: Armazenamento containerizado e otimizado
- **Rate Limit**: Gerenciamento inteligente da API GitHub
- **Multi-repositório**: Suporte para análise de múltiplos projetos

## 🚀 Instalação Rápida

### 1️⃣ **Setup Automático**
```bash
# Clone o repositório
git clone <url-do-repo>
cd github-analytics

# Execute o setup automático
chmod +x setup.sh
./setup.sh
```

### 2️⃣ **Configuração Segura**
```bash
# Gere configuração com senhas seguras
./generate_config.sh

# Configure seu GitHub Token
# Edite o arquivo .env e adicione:
# GITHUB_TOKEN=seu_token_aqui
```

### 3️⃣ **Iniciar Dashboard**
```bash
# Inicie tudo de uma vez
./start_dashboard.sh

# Acesse: http://localhost:8501
```

## 🔑 **Token GitHub (Obrigatório)**

1. **Criar Token**: https://github.com/settings/tokens
2. **Permissões necessárias**: `repo`, `read:user`, `read:org`  
3. **Configurar**: Adicione `GITHUB_TOKEN=seu_token` no arquivo `.env`

📚 **Guia detalhado**: [docs/GITHUB_TOKEN.md](docs/GITHUB_TOKEN.md)

## 📊 **Extração de Dados**

```bash
# Ativar ambiente virtual
source .venv/bin/activate

# Extrair dados de um repositório
python -m github_analytics extract --repo facebook/react --days 30

# Extrair com mais detalhes
python -m github_analytics extract --repo microsoft/vscode --days 90 --include-prs --include-issues
```

## 🏗️ **Arquitetura do Sistema**

### **Componentes Principais:**
- **`streamlit_app.py`**: Interface web principal
- **`mcp_client.py`**: Cliente para comunicação com IA
- **`mcp_server/`**: Servidor MCP para processamento de dados
- **`src/github_analytics/`**: Módulos de extração e análise

### **Scripts de Automação:**
- **`setup.sh`**: Instalação completa do ambiente
- **`start_dashboard.sh`**: Inicialização com PostgreSQL Docker
- **`stop_dashboard.sh`**: Parada segura dos serviços
- **`generate_config.sh`**: Geração de configuração segura

### **Configuração:**
- **`.env`**: Variáveis de ambiente (DATABASE_URL, GITHUB_TOKEN)
- **`docker-compose.yml`**: Orquestração do PostgreSQL
- **`requirements.txt`**: Dependências Python

## 🔒 **Segurança**

- ✅ **Variáveis de Ambiente**: Credenciais nunca no código
- ✅ **Senhas Automáticas**: Geração segura com `generate_config.sh`
- ✅ **Docker Isolation**: PostgreSQL isolado em container
- ✅ **Token Management**: GitHub Token protegido em `.env`

## 📚 **Documentação Completa**

- 📖 **[Documentação Principal](docs/README.md)** - Índice completo
- 🤖 **[Guia do Chat IA](docs/BOT_GUIDE.md)** - Como usar o chat
- 💡 **[Exemplos Práticos](docs/EXAMPLES.md)** - Casos de uso reais
- 🔧 **[Resolução de Problemas](docs/TROUBLESHOOTING.md)** - Soluções comuns
- 🌐 **[Guia Streamlit](docs/README_STREAMLIT.md)** - Interface web
## 🎯 **Guia de Uso Rápido**

### **1. Extrair Dados**
```bash
source .venv/bin/activate
python -m github_analytics extract --repo facebook/react --days 30
```

### **2. Iniciar Dashboard**
```bash
./start_dashboard.sh
# Acesse: http://localhost:8501
```

### **3. Fazer Perguntas no Chat IA**
- "Quais são os top 5 desenvolvedores mais ativos?"
- "Mostre as métricas de pull requests do último mês"
- "Compare a produtividade entre João e Maria"

## 🛠️ **Gerenciamento**

### **Parar Serviços**
```bash
./stop_dashboard.sh
```

### **Logs e Debug**
```bash
docker logs github-analytics-db
```

### **Reconfigurar**
```bash
./generate_config.sh  # Nova configuração segura
```

## 🔄 **Atualizações**

Para manter o sistema atualizado:
```bash
git pull origin main
pip install -r requirements.txt --upgrade
./setup.sh  # Apenas se necessário
```

## 🤝 **Contribuindo**

1. Fork o repositório
2. Crie sua feature branch: `git checkout -b feature/nova-funcionalidade`
3. Commit suas mudanças: `git commit -m 'Adiciona nova funcionalidade'`
4. Push para a branch: `git push origin feature/nova-funcionalidade`
5. Abra um Pull Request

## 📄 **Licença**

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🏢 **Integração Backstage**

O projeto inclui configuração completa para [Backstage](https://backstage.io/):

- **📋 Catalog**: Componente registrado com metadados completos
- **🔗 Dependencies**: Mapeamento automático de dependências
- **📚 TechDocs**: Documentação integrada ao portal
- **🏷️ Tags**: python, streamlit, github-api, analytics, dashboard

**Registrar no Backstage:**
```yaml
# URL do catalog-info.yaml
https://github.com/aloula/github_analytics/blob/main/catalog-info.yaml
```

📖 **Guia completo:** [docs/BACKSTAGE.md](docs/BACKSTAGE.md)

---

**🚀 Pronto para começar?** Execute `./setup.sh` e comece a analisar seus repositórios GitHub! 

**💬 Dúvidas?** Consulte a [documentação completa](docs/README.md) ou abra uma [issue](../../issues).
