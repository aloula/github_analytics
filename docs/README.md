# 📚 Documentação GitHub Analytics

Bem-vindo à documentação completa do GitHub Analytics Dashboard!

## � **Início Rápido**

### **Instalação em 3 Passos**
```bash
# 1. Setup automático
./setup.sh

# 2. Configuração segura  
./generate_config.sh

# 3. Iniciar dashboard
./start_dashboard.sh
```

📖 **Guia Completo**: [Instalação](../README.md#🚀-instalação-rápida)

## 📖 **Guias Disponíveis**

### 🔑 **Configuração Inicial**
- **[GitHub Token](GITHUB_TOKEN.md)** - Como obter e configurar seu token GitHub
- **[Instalação](../README.md)** - Guia principal de instalação e setup

### 🤖 **Chat com IA e Análises**
- **[Guia do Bot](BOT_GUIDE.md)** - Chat com IA: perguntas e exemplos
- **[MCP Usage](MCP_USAGE.md)** - Documentação técnica do servidor MCP
- **[Exemplos Práticos](EXAMPLES.md)** - Casos de uso reais do sistema

### 🏢 **Integração e DevOps**
- **[Backstage](BACKSTAGE.md)** - Configuração do portal de desenvolvedores
- **[Troubleshooting](TROUBLESHOOTING.md)** - Solução de problemas comuns

### 🌐 **Interface e Dashboard**
- **[Streamlit Guide](README_STREAMLIT.md)** - Guia completo do dashboard web
- **[Troubleshooting](TROUBLESHOOTING.md)** - Soluções para problemas comuns

## 🎯 **Por Onde Começar?**

### **👋 Primeiro Uso**
1. **[Setup](../README.md#🚀-instalação-rápida)** - Instalação básica
2. **[GitHub Token](GITHUB_TOKEN.md)** - Configurar acesso à API
3. **[Streamlit Guide](README_STREAMLIT.md)** - Usar o dashboard

### **🤖 Usando o Chat IA**
1. **[Bot Guide](BOT_GUIDE.md)** - Como fazer perguntas
2. **[Exemplos](EXAMPLES.md)** - Casos práticos
3. **[MCP Usage](MCP_USAGE.md)** - Documentação técnica

### **🔧 Problemas?**
1. **[Troubleshooting](TROUBLESHOOTING.md)** - Soluções comuns
2. **[Issues](../../issues)** - Reportar bugs
3. **[Discussions](../../discussions)** - Dúvidas da comunidade

## 📋 **Estrutura do Projeto**

```
github-analytics/
├── 📱 streamlit_app.py       # Dashboard principal
├── 🤖 mcp_client.py          # Cliente para chat IA
├── 🔧 setup.sh               # Instalação automática
├── 🚀 start_dashboard.sh     # Inicialização  
├── 🛑 stop_dashboard.sh      # Parada dos serviços
├── 🔐 generate_config.sh     # Configuração segura
├── 🧹 cleanup.sh             # Limpeza e otimização
├── 📚 docs/                  # Documentação completa
├── 🐳 docker-compose.yml     # PostgreSQL container
├── ⚙️ mcp_server/            # Servidor MCP
└── 📦 src/github_analytics/  # Módulos Python
```

## 🛠️ **Scripts Disponíveis**

| Script | Função | Uso |
|--------|--------|-----|
| `./setup.sh` | Instalação completa | `./setup.sh` |
| `./start_dashboard.sh` | Inicia dashboard | `./start_dashboard.sh` |
| `./stop_dashboard.sh` | Para serviços | `./stop_dashboard.sh` |
| `./generate_config.sh` | Config segura | `./generate_config.sh` |
| `./cleanup.sh` | Limpeza projeto | `./cleanup.sh` |

## 💡 **Dicas Úteis**

### **� Manutenção Regular**
```bash
# Limpeza e otimização
./cleanup.sh

# Atualizar dependências
pip install -r requirements.txt --upgrade
```

### **🐛 Debug**
```bash
# Logs do PostgreSQL
docker logs github-analytics-db

# Verificar status
docker ps | grep github-analytics
```

### **🔐 Segurança**
- ✅ Use `./generate_config.sh` para senhas seguras
- ✅ Mantenha `.env` fora do controle de versão
- ✅ Renove tokens GitHub periodicamente

## 🤝 **Contribuindo**

1. **Fork** o repositório
2. **Clone** seu fork
3. **Crie** uma branch: `git checkout -b feature/nova-funcionalidade`
4. **Commit**: `git commit -m 'Adiciona funcionalidade X'`
5. **Push**: `git push origin feature/nova-funcionalidade`
6. **Pull Request** no repositório original

## 📞 **Suporte**

- 📖 **Documentação**: Consulte os guias desta pasta
- 🐛 **Bugs**: [Abra uma issue](../../issues)
- 💬 **Dúvidas**: [Discussions](../../discussions)
- 📧 **Contato**: Veja informações no [README principal](../README.md)

---

**🎯 Escolha seu próximo passo:**
- **[🔑 Configurar Token](GITHUB_TOKEN.md)** - Primeiro acesso
- **[🤖 Chat com IA](BOT_GUIDE.md)** - Fazer perguntas  
- **[🌐 Dashboard](README_STREAMLIT.md)** - Usar interface
- **[💡 Exemplos](EXAMPLES.md)** - Ver casos práticos

## 🎯 Acesso Rápido

### Dashboard Web
```bash
streamlit run streamlit_app.py
# Acesse: http://localhost:8501
```

### Funcionalidades Principais
- 🏠 **Análise Geral**: Overview de todos os repositórios
- 👨‍💻 **Desenvolvedores**: Métricas individuais com dropdowns
- 🔄 **Pull Requests**: Insights detalhados sobre PRs
- ⚖️ **Comparações**: Compare desenvolvedores lado a lado
- 💻 **SQL**: Execute consultas personalizadas
- 💬 **Chat IA**: Perguntas em linguagem natural

### Exemplos de Perguntas para IA
- "Quais são os desenvolvedores mais ativos nos últimos 30 dias?"
- "Compare os PRs entre facebook/react e microsoft/vscode"
- "Mostre métricas do desenvolvedor hoxyq"
- "Quantos commits foram feitos esta semana?"

## 🛠️ Estrutura Técnica

### Componentes Principais
- **Streamlit App**: Interface web principal (`streamlit_app.py`)
- **MCP Server**: Processamento de linguagem natural (`mcp_server/`)
- **PostgreSQL**: Banco de dados para armazenamento
- **GitHub API**: Extração de dados dos repositórios

### Fluxo de Dados
1. **Extração**: CLI extrai dados do GitHub via API
2. **Armazenamento**: Dados salvos no PostgreSQL
3. **Interface**: Dashboard Streamlit apresenta os dados
4. **IA**: MCP Server processa perguntas em linguagem natural

## 🆘 Precisa de Ajuda?

1. **Problemas comuns**: Consulte [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. **Exemplos práticos**: Veja [EXAMPLES.md](EXAMPLES.md)
3. **Chat com IA**: Use [BOT_GUIDE.md](BOT_GUIDE.md)

---

**💡 Dica**: Comece pelo [README principal](../README.md) para instalação, depois explore os exemplos em [EXAMPLES.md](EXAMPLES.md)!