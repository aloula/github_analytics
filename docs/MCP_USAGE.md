# Como Usar o Servidor MCP GitHub Analytics

## 🎯 Visão Geral

O servidor MCP permite fazer perguntas em **linguagem natural** sobre os dados do GitHub Analytics através de **tools/funções** específicas. Cada tool aceita parâmetros em linguagem natural e retorna respostas formatadas.

## 🔧 Configuração no Claude Desktop

1. **Instale as dependências MCP:**
```bash
cd /home/loula/src/bot/github-analytics
source .venv/bin/activate
pip install mcp
```

2. **Configure o Claude Desktop** (`~/.config/claude-desktop/claude_desktop_config.json`):
```json
{
  "mcpServers": {
    "github-analytics": {
      "command": "/home/loula/src/bot/github-analytics/.venv/bin/python",
      "args": ["/home/loula/src/bot/github-analytics/mcp_server/server.py"],
      "env": {
        "PYTHONPATH": "/home/loula/src/bot/github-analytics/src"
      }
    }
  }
}
```

3. **Reinicie o Claude Desktop**

## 🗣️ Exemplos de Perguntas em Linguagem Natural

### 📊 Consultas sobre Desenvolvedores

**Pergunta:** "Quais são os desenvolvedores mais produtivos do microsoft/vscode nos últimos 30 dias?"

**O que acontece:** Claude vai usar a função `query_developer_metrics` com:
```json
{
  "repo_name": "microsoft/vscode",
  "period_days": 30,
  "sort_by": "productivity",
  "limit": 10
}
```

**Outras variações:**
- "Me mostre os top 5 desenvolvedores do facebook/react no último trimestre"
- "Quem fez mais commits no kubernetes/kubernetes nas últimas 2 semanas?"
- "Analise a produtividade dos desenvolvedores do meu repositório company/projeto"

### 🔍 Análise de Repositório

**Pergunta:** "Como está a atividade geral do repositório microsoft/vscode?"

**Função usada:** `analyze_repository_activity`

**Outras variações:**
- "Qual foi a atividade do facebook/react no último mês?"
- "Me dê um resumo da atividade do meu projeto nos últimos 90 dias"
- "Quantos commits e PRs tivemos esta semana?"

### ⚖️ Comparação de Desenvolvedores

**Pergunta:** "Compare as métricas entre @john_doe e @jane_smith no repositório company/projeto"

**Função usada:** `compare_developers`
```json
{
  "repo_name": "company/projeto",
  "developer_logins": ["john_doe", "jane_smith"],
  "period_days": 30
}
```

**Outras variações:**
- "Quem é mais produtivo entre @dev1, @dev2 e @dev3?"
- "Compare os 3 principais desenvolvedores do último sprint"
- "Analise as diferenças entre os membros da equipe A e B"

### 📋 Análise de Pull Requests

**Pergunta:** "Como estão os pull requests do microsoft/vscode? Qual o tempo médio para merge?"

**Função usada:** `get_pull_request_insights`

**Outras variações:**
- "Quantos PRs foram merged na última semana?"
- "Qual o tamanho médio dos PRs abertos?"
- "Quem está criando mais pull requests?"

### 🔎 Consultas SQL Personalizadas

**Pergunta:** "Mostre os 10 commits com mais mudanças de código"

**Claude traduz para SQL:**
```sql
SELECT c.sha, c.message, c.additions + c.deletions as total_changes, d.login
FROM commits c 
JOIN developers d ON c.author_id = d.id 
ORDER BY total_changes DESC 
LIMIT 10
```

**Outras variações:**
- "Quais desenvolvedores fizeram commits nos fins de semana?"
- "Mostre os PRs que demoraram mais de 7 dias para ser merged"
- "Liste os repositórios por número de commits"

## 💡 Exemplos Práticos de Conversas

### Exemplo 1: Análise de Equipe
```
Você: "Preciso analisar a produtividade da minha equipe no projeto company/api-backend nos últimos 30 dias"

Claude irá:
1. Usar query_developer_metrics para listar todos os desenvolvedores
2. Mostrar métricas de commits, PRs, linhas de código
3. Identificar os mais produtivos
4. Sugerir insights sobre a equipe
```

### Exemplo 2: Review de Sprint
```
Você: "Como foi o desempenho do nosso sprint? Compare os desenvolvedores @alice, @bob e @charlie"

Claude irá:
1. Usar compare_developers
2. Mostrar tabela comparativa
3. Destacar pontos fortes de cada um
4. Sugerir melhorias
```

### Exemplo 3: Análise de Qualidade
```
Você: "Os pull requests estão demorando muito para ser aprovados. Me mostre as métricas de PR do último mês"

Claude irá:
1. Usar get_pull_request_insights
2. Mostrar tempo médio de merge
3. Identificar gargalos
4. Sugerir otimizações no processo
```

### Exemplo 4: Investigação Específica
```
Você: "Preciso ver todos os commits feitos após às 22h ou nos fins de semana para avaliar work-life balance"

Claude irá:
1. Usar query_custom_sql
2. Criar consulta SQL adequada
3. Filtrar por horários/dias
4. Apresentar resultado formatado
```

## 🛠️ Tools Disponíveis

| Tool | Descrição | Uso em Linguagem Natural |
|------|-----------|---------------------------|
| `query_developer_metrics` | Métricas de desenvolvedores | "Quem são os desenvolvedores mais ativos?" |
| `analyze_repository_activity` | Atividade geral do repo | "Como está a atividade do projeto?" |
| `compare_developers` | Compara desenvolvedores | "Compare @user1 e @user2" |
| `get_pull_request_insights` | Análise de PRs | "Como estão os pull requests?" |
| `query_custom_sql` | Consultas personalizadas | "Mostre commits com mais de 1000 linhas" |

## 🎯 Recursos Disponíveis

| Recurso | Descrição | Uso |
|---------|-----------|-----|
| `github-analytics://schema` | Esquema do banco | "Qual a estrutura do banco?" |
| `github-analytics://repositories` | Lista de repos | "Quais repositórios temos?" |

## 🚀 Começando

1. **Configure o servidor MCP** (instruções acima)
2. **Faça sua primeira pergunta:** "Quais repositórios estão sendo analisados?"
3. **Explore os dados:** "Me mostre a atividade do microsoft/vscode"
4. **Analise desenvolvedores:** "Quem são os top 5 desenvolvedores mais produtivos?"

O servidor MCP transforma suas perguntas naturais em consultas técnicas e retorna insights valiosos sobre o desempenho da equipe de desenvolvimento! 🎉