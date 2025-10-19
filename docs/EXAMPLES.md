# Exemplos de Uso do GitHub Analytics

Este documento apresenta exemplos práticos de como usar a aplicação GitHub Analytics.

## Configuração Inicial

1. **Copie o arquivo de configuração:**
```bash
cp .env.example .env
```

2. **Edite o arquivo `.env` com suas configurações:**
```bash
GITHUB_TOKEN=ghp_your_token_here
DATABASE_URL=postgresql://user:password@localhost:5432/github_analytics
LOG_LEVEL=INFO
```

3. **Inicialize o banco de dados:**
```bash
python -m github_analytics init
```

## Exemplos de Comandos

### 1. Verificar Status do Sistema
```bash
python -m github_analytics status
```

### 2. Extrair Dados de um Repositório
```bash
# Extrai dados dos últimos 30 dias
python -m github_analytics extract --repo microsoft/vscode

# Extrai dados dos últimos 90 dias
python -m github_analytics extract --repo facebook/react --days 90

# Força nova extração mesmo se dados existirem
python -m github_analytics extract --repo google/tensorflow --days 60 --force
```

### 3. Gerar Relatórios

#### Relatório em Texto (padrão)
```bash
python -m github_analytics report --repo microsoft/vscode --days 30
```

#### Relatório HTML
```bash
python -m github_analytics report --repo facebook/react --format html --output relatorio.html
```

#### Relatório JSON
```bash
python -m github_analytics report --repo google/tensorflow --format json --output dados.json
```

### 4. Visualizar Rankings
```bash
# Top 5 desenvolvedores (padrão)
python -m github_analytics ranking --repo microsoft/vscode

# Top 10 desenvolvedores dos últimos 60 dias  
python -m github_analytics ranking --repo facebook/react --days 60 --top 10
```

## Exemplos de Métricas Calculadas

### Scores de Desempenho (0-100)

**Produtividade:**
- Baseada em número de commits, PRs e tamanho das alterações
- Commits frequentes e PRs consistentes aumentam o score

**Qualidade:**
- Taxa de sucesso dos PRs (% de PRs merged)
- Tempo médio para merge (menor = melhor)
- Reviews positivas recebidas

**Colaboração:**
- Número de reviews realizadas
- Taxa de resposta em reviews
- Diversidade de atividades (commits + reviews)

### Exemplo de Saída - Ranking
```
┏━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━┳━━━━━━━━━┓
┃ Pos ┃ Desenvolvedor     ┃ Score Geral ┃ Produtividade ┃ Qualidade ┃ Colaboração  ┃ Commits ┃ PRs  ┃ Reviews ┃
┡━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━╇━━━━━━━━━┩
│  1  │ João Silva        │    85.2     │     88.1      │   82.5    │    85.0      │   45    │  12  │   28    │
│     │ @joaosilva        │             │               │           │              │         │      │         │
│  2  │ Maria Santos      │    78.9     │     75.4      │   85.2    │    76.2      │   32    │   8  │   35    │
│     │ @mariasantos      │             │               │           │              │         │      │         │
└─────┴───────────────────┴─────────────┴───────────────┴───────────┴──────────────┴─────────┴──────┴─────────┘
```

## Casos de Uso Comuns

### 1. Avaliação de Performance da Equipe
```bash
# Extrai dados mensais
python -m github_analytics extract --repo company/projeto --days 30

# Gera relatório detalhado
python -m github_analytics report --repo company/projeto --format html --output relatorio_mensal.html
```

### 2. Análise de Contribuições Individuais
```bash
# Ranking trimestral
python -m github_analytics ranking --repo company/projeto --days 90 --top 20
```

### 3. Acompanhamento de Qualidade
```bash
# Relatório focado em qualidade (últimos 14 dias)
python -m github_analytics report --repo company/projeto --days 14 --format json --output qualidade.json
```

### 4. Análise de Projetos Open Source
```bash
# Análise semestral de projeto open source
python -m github_analytics extract --repo kubernetes/kubernetes --days 180
python -m github_analytics ranking --repo kubernetes/kubernetes --days 180 --top 50
```

## Automatização com Scripts

### Script de Relatório Semanal
```bash
#!/bin/bash
# relatorio_semanal.sh

REPO="company/projeto"
DATA=$(date +"%Y-%m-%d")
ARQUIVO="relatorio_semanal_${DATA}.html"

echo "Gerando relatório semanal para $REPO..."

python -m github_analytics extract --repo $REPO --days 7
python -m github_analytics report --repo $REPO --days 7 --format html --output $ARQUIVO

echo "Relatório salvo em: $ARQUIVO"
```

### Cron Job para Extração Diária
```bash
# Adicione ao crontab (crontab -e)
0 2 * * * cd /path/to/github-analytics && python -m github_analytics extract --repo company/projeto --days 1
```

## Troubleshooting

### Rate Limit da API GitHub
```bash
# Verifique o status do rate limit
python -m github_analytics status

# Se o rate limit estiver baixo, aguarde ou use múltiplos tokens
```

### Problemas de Conexão com Banco
```bash
# Teste a conexão
python -m github_analytics status

# Reinicialize o banco se necessário
python -m github_analytics init
```

### Debug de Erros
```bash
# Execute com log detalhado
python -m github_analytics extract --repo owner/repo --log-level DEBUG
```