# 🚀 GitHub Analytics - Frontend Streamlit

Interface web interativa para análise de dados do GitHub usando nosso MCP Server.

## 📊 Recursos

### 🎯 **Abas Principais**

1. **📊 Análise Geral**
   - Visão geral da atividade do repositório
   - Estatísticas de commits, PRs e reviews
   - Métricas de produtividade

2. **👥 Desenvolvedores**
   - Lista de desenvolvedores ativos
   - Análise individual de desenvolvedores
   - Métricas de desempenho

3. **🔍 Pull Requests**
   - Insights detalhados de PRs
   - Filtros por estado (open, closed, merged)
   - Análise de tempo de review

4. **📈 Comparações**
   - Comparação entre desenvolvedores
   - Métricas lado a lado
   - Análise competitiva

5. **🗃️ Consulta SQL**
   - Consultas personalizadas
   - Acesso direto ao banco de dados
   - Resultados em formato tabular

### 🛠️ **Funcionalidades**

- ✅ **Interface intuitiva** - Design limpo e responsivo
- ✅ **Consultas em tempo real** - Conecta diretamente ao MCP Server
- ✅ **Filtros avançados** - Período, repositório, desenvolvedor
- ✅ **Resultados formatados** - Markdown com tabelas e métricas
- ✅ **Cache inteligente** - Performance otimizada
- ✅ **Tratamento de erros** - Feedback claro para o usuário

## 🚀 Como Usar

### 1. **Iniciar a Aplicação**

```bash
# Ative o ambiente virtual
source .venv/bin/activate

# Configure a URL do banco
export DATABASE_URL="postgresql://postgres:senha123@localhost:5432/github_analytics"

# Inicie o Streamlit
streamlit run streamlit_app.py --server.port 8502
```

### 2. **Acessar a Interface**

Abra seu navegador em: `http://localhost:8502`

### 3. **Usar as Funcionalidades**

#### 📁 **Configurar Repositório**
1. Digite o nome do repositório no formato `owner/repo` (ex: `facebook/react`)
2. Selecione o período de análise (1-90 dias)
3. Opcionalmente, especifique um desenvolvedor

#### 🔍 **Fazer Consultas**

**Análise Geral:**
- Clique em "🔄 Analisar Repositório" para ver estatísticas gerais

**Desenvolvedores:**
- "📋 Listar Desenvolvedores" - Lista todos os desenvolvedores ativos
- "🔍 Analisar Desenvolvedor" - Análise específica de um desenvolvedor

**Pull Requests:**
- Configure filtros (estado, limite)
- Clique em "📊 Analisar Pull Requests"

**Comparações:**
- Digite dois logins de desenvolvedores
- Clique em "⚖️ Comparar Desenvolvedores"

**SQL Personalizado:**
- Digite sua consulta SQL
- Use as tabelas: `repositories`, `developers`, `commits`, `pull_requests`, `reviews`

## 🎨 Exemplos de Uso

### 📊 **Consultas SQL Úteis**

**Top 10 desenvolvedores por commits:**
```sql
SELECT 
    d.login,
    COUNT(c.id) as total_commits,
    SUM(c.additions) as total_additions,
    SUM(c.deletions) as total_deletions
FROM developers d
LEFT JOIN commits c ON d.id = c.author_id
GROUP BY d.login
ORDER BY total_commits DESC
LIMIT 10;
```

**PRs por estado:**
```sql
SELECT 
    state,
    COUNT(*) as total_prs,
    AVG(additions) as avg_additions,
    AVG(deletions) as avg_deletions
FROM pull_requests
GROUP BY state
ORDER BY total_prs DESC;
```

**Atividade por dia da semana:**
```sql
SELECT 
    EXTRACT(DOW FROM created_at) as dia_semana,
    COUNT(*) as total_commits
FROM commits
GROUP BY dia_semana
ORDER BY dia_semana;
```

### 🚀 **Fluxo de Trabalho Recomendado**

1. **Extrair Dados:**
   ```bash
   python -m github_analytics extract --repo facebook/react --days 30
   ```

2. **Abrir Dashboard:**
   ```bash
   streamlit run streamlit_app.py
   ```

3. **Explorar Dados:**
   - Comece com "Análise Geral"
   - Explore desenvolvedores individuais
   - Compare performers
   - Faça consultas personalizadas

## 🐛 Troubleshooting

### **Problemas Comuns:**

1. **Erro de importação do MCP Server:**
   - Verifique se o ambiente virtual está ativo
   - Confirme que todas as dependências estão instaladas

2. **Erro de conexão com banco:**
   - Verifique se o PostgreSQL está rodando
   - Confirme as credenciais na `DATABASE_URL`

3. **Interface não carrega:**
   - Verifique se a porta está disponível
   - Tente uma porta diferente: `--server.port 8503`

4. **Consultas sem resultado:**
   - Confirme que há dados no repositório especificado
   - Verifique se o período selecionado tem atividade

### **Logs e Debug:**

Para ver logs detalhados:
```bash
streamlit run streamlit_app.py --logger.level debug
```

## 📚 Estrutura do Projeto

```
github-analytics/
├── streamlit_app.py       # Interface principal Streamlit
├── mcp_client.py          # Cliente para MCP Server
├── mcp_server/
│   └── server.py         # Servidor MCP
├── src/
│   └── github_analytics/ # Aplicação principal
└── README_STREAMLIT.md   # Esta documentação
```

## 🎯 Próximos Passos

- [ ] Adicionar gráficos interativos com Plotly
- [ ] Implementar cache mais avançado
- [ ] Criar dashboards personalizáveis
- [ ] Adicionar exportação de relatórios
- [ ] Integrar notificações em tempo real

---

**Desenvolvido com ❤️ usando Streamlit + MCP Server**