# 🤖 GitHub Analytics Bot com MCP

## 🎯 Visão Geral

O GitHub Analytics Bot permite fazer perguntas em **linguagem natural** sobre dados de desenvolvimento usando o protocolo MCP (Model Context Protocol). Você pode perguntar coisas como:

- "Quem são os desenvolvedores mais produtivos?"
- "Como está a atividade do repositório esta semana?"
- "Compare a performance entre dois desenvolvedores"
- "Mostre os pull requests que demoraram mais para ser aprovados"

## ⚙️ Configuração Completa

### 1. Configurar Claude Desktop

**Localize o arquivo de configuração:**
- **Linux:** `~/.config/claude-desktop/claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json` 
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

**Adicione a configuração:**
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

**⚠️ Importante:** Ajuste o caminho `/home/loula/src/bot/github-analytics` para o seu caminho absoluto.

### 2. Reiniciar Claude Desktop

Feche completamente e reabra o Claude Desktop para carregar a nova configuração.

### 3. Verificar Conexão

No Claude Desktop, você deve ver uma indicação de que o servidor MCP está conectado.

## 🚀 Como Usar

### Perguntas Básicas

```
Você: "Quais repositórios estão sendo analisados?"
Bot: [Lista todos os repositórios no banco de dados]

Você: "Como está a atividade do microsoft/vscode?"
Bot: [Análise completa: commits, PRs, desenvolvedores ativos, etc.]

Você: "Quem são os top 5 desenvolvedores mais produtivos do meu projeto?"
Bot: [Ranking com métricas detalhadas]
```

### Análises Específicas

```
Você: "Compare @alice e @bob no repositório company/api"
Bot: [Tabela comparativa com commits, PRs, linhas de código, reviews]

Você: "Mostre os pull requests que estão abertos há mais de 7 dias"
Bot: [Lista de PRs com tempo de espera e responsáveis]

Você: "Qual desenvolvedor fez mais commits nos fins de semana?"
Bot: [Consulta SQL personalizada com resultado formatado]
```

### Consultas Avançadas

```
Você: "Preciso de um relatório da sprint passada"
Bot: [Análise completa com insights e recomendações]

Você: "Identifique possíveis gargalos no nosso processo de code review"
Bot: [Análise de tempo de review, aprovações, etc.]

Você: "Qual é o padrão de commits da equipe ao longo do dia?"
Bot: [Análise temporal com horários de pico]
```

## 🛠️ Funcionalidades Disponíveis

### 📊 Métricas de Desenvolvedores
- Ranking por produtividade, qualidade, colaboração
- Filtros por período, repositório, desenvolvedor específico
- Comparação entre múltiplos desenvolvedores

### 📈 Análise de Repositório
- Atividade geral (commits, PRs, desenvolvedores ativos)
- Estatísticas de mudanças no código
- Métricas de colaboração e code review

### 🔍 Insights de Pull Requests
- Tempo médio para merge
- Taxa de aprovação
- Tamanho médio dos PRs
- Identificação de gargalos

### 🗃️ Consultas SQL Personalizadas
- Permite consultas específicas com linguagem natural
- Segurança: apenas SELECT permitido
- Resultados formatados automaticamente

### 📋 Recursos do Sistema
- Esquema do banco de dados
- Lista de repositórios analisados
- Metadados dos dados coletados

## 💡 Exemplos de Perguntas

### Para Gestores de Equipe
- "Como está a distribuição de trabalho na equipe?"
- "Quem precisa de mais suporte técnico?"
- "Qual desenvolvedor está fazendo mais code reviews?"
- "Temos algum gargalo no processo de desenvolvimento?"

### Para Tech Leads
- "Qual o padrão de qualidade dos PRs esta semana?"
- "Quais desenvolvedores estão colaborando mais?"
- "Há PRs grandes demais que precisam ser quebrados?"
- "Como está o tempo de resposta dos reviews?"

### Para Desenvolvedores
- "Como está minha produtividade comparada ao time?"
- "Quantos PRs eu criei este mês?"
- "Qual foi meu maior commit em linhas de código?"
- "Em quais horários eu sou mais produtivo?"

## 🎭 Comandos Especiais

### Análise de Período
```
"Análise dos últimos 90 dias do facebook/react"
"Atividade da última semana no nosso projeto"
"Comparação mensal entre desenvolvedores"
```

### Filtros Específicos
```
"Desenvolvedores com mais de 50 commits"
"PRs merged nos últimos 7 dias"
"Reviews aprovados por @senior_dev"
```

### Investigações Específicas
```
"Commits feitos fora do horário comercial"
"PRs que ficaram abertos por mais de 2 semanas"
"Desenvolvedores que mais fazem pequenos commits"
```

## 🔧 Troubleshooting

### Servidor não conecta
1. Verifique se o caminho no `claude_desktop_config.json` está correto
2. Teste: `python test_mcp.py`
3. Verifique logs no terminal do Claude Desktop

### Dados não aparecem
1. Execute primeiro a extração: `python -m github_analytics extract --repo owner/repo`
2. Verifique conexão com PostgreSQL
3. Teste: `python -m github_analytics status`

### Consultas lentas
1. Use filtros de período menores
2. Especifique repositórios específicos
3. Limite o número de resultados

## 🎉 Próximos Passos

1. **Configure o servidor MCP** seguindo as instruções
2. **Extraia dados** de seus repositórios principais
3. **Faça sua primeira pergunta:** "Que repositórios temos disponíveis?"
4. **Explore as análises:** Compare desenvolvedores, analise PRs, etc.
5. **Personalize consultas:** Use SQL para análises específicas

## 📚 Recursos Adicionais

- **MCP_USAGE.md**: Guia detalhado das funções
- **EXAMPLES.md**: Exemplos de comandos CLI
- **TROUBLESHOOTING.md**: Resolução de problemas

---

🤖 **Agora você tem um bot inteligente para analisar dados de desenvolvimento!** 

Faça perguntas naturais e obtenha insights valiosos sobre a produtividade da sua equipe.