# Instalação e Resolução de Problemas

## ✅ Passo a Passo Completo

### 1. Instalação
```bash
# 1. Navegue para o diretório do projeto
cd /home/loula/src/bot/github-analytics

# 2. Ative o ambiente virtual
source .venv/bin/activate

# 3. Instale o projeto em modo desenvolvimento
pip install -e .

# 4. Configure o token GitHub
cp .env.example .env
# Edite .env com seu token
```

### 2. Configuração do Token
- Acesse: https://github.com/settings/tokens
- Gere um token com escopos: `public_repo` e `read:user`
- Adicione no arquivo `.env`:
```bash
GITHUB_TOKEN=ghp_seu_token_aqui
```

### 3. Inicialização
```bash
# Inicializa o banco de dados
python -m github_analytics init

# Verifica se está tudo configurado
python -m github_analytics status
```

## 🚀 Teste Rápido

```bash
# Extrai dados de um repo ativo (últimos 30 dias)
python -m github_analytics extract --repo microsoft/vscode --days 30

# Gera ranking
python -m github_analytics ranking --repo microsoft/vscode --top 5

# Gera relatório
python -m github_analytics report --repo microsoft/vscode --format text
```

## ⚠️ Problemas Conhecidos

### Erro: "No module named github_analytics"
**Solução:**
```bash
cd /home/loula/src/bot/github-analytics
source .venv/bin/activate
pip install -e .
```

### Erro: "GITHUB_TOKEN é obrigatório"
**Solução:**
1. Verifique se o arquivo `.env` existe
2. Confirme que contém `GITHUB_TOKEN=seu_token`
3. Teste: `python -m github_analytics status`

### Warning: "can't compare offset-naive and offset-aware datetimes"
**Status:** Conhecido - não afeta funcionalidade
**Impacto:** Apenas warnings, dados são extraídos corretamente

### Erro SQLite: "database is locked" no DBeaver
**Problema:** SQLite permite apenas uma conexão de escrita por vez
**Soluções:**
```bash
# Método 1: Feche todas as conexões da aplicação
python -m github_analytics cleanup

# Método 2: Use o script verificador
python scripts/fix_sqlite_lock.py

# Método 3: Reinicie e teste
source .venv/bin/activate
python -m github_analytics status
```

**Prevenção:**
- Sempre use `cleanup` após operações
- Feche o DBeaver antes de executar comandos
- Para uso em produção, considere PostgreSQL

### Repositório sem dados recentes
**Solução:** Use repos mais ativos:
```bash
# Exemplos de repos ativos
python -m github_analytics extract --repo microsoft/vscode --days 30
python -m github_analytics extract --repo facebook/react --days 30
python -m github_analytics extract --repo google/tensorflow --days 30
```

## 🔧 Comandos Úteis

### Debug
```bash
# Log detalhado
python -m github_analytics extract --repo owner/repo --log-level DEBUG

# Status completo
python -m github_analytics status

# Fechar conexões SQLite
python -m github_analytics cleanup

# Verificar banco SQLite
python scripts/fix_sqlite_lock.py
```

### Rate Limit
```bash
# Verifica quantas requisições restam
python -m github_analytics status
# Mostra: "Rate limit: 4xxx/5000"
```

### Banco de Dados
```bash
# SQLite (padrão) - arquivo local
DATABASE_URL=sqlite:///github_analytics.db

# PostgreSQL (recomendado para evitar locks)
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# PostgreSQL local com Docker
docker run --name github-analytics-db -e POSTGRES_PASSWORD=senha123 -e POSTGRES_DB=github_analytics -p 5432:5432 -d postgres:15
DATABASE_URL=postgresql://postgres:senha123@localhost:5432/github_analytics
```

## 📊 Exemplos de Uso Real

### Análise de Equipe
```bash
# Extrai dados mensais do projeto da equipe
python -m github_analytics extract --repo company/projeto --days 30

# Relatório HTML para apresentação
python -m github_analytics report --repo company/projeto \
  --format html --output relatorio_equipe.html

# Top 10 contribuidores
python -m github_analytics ranking --repo company/projeto --top 10
```

### Monitoramento Contínuo
```bash
# Script semanal (adicione ao cron)
#!/bin/bash
cd /path/to/github-analytics
source .venv/bin/activate
python -m github_analytics extract --repo owner/repo --days 7
python -m github_analytics report --repo owner/repo \
  --format html --output "relatorio_$(date +%Y%m%d).html"
```

## 🎯 Status da Aplicação

### ✅ Funcionando
- ✅ Configuração e inicialização
- ✅ Conexão com GitHub API
- ✅ Extração de dados básicos
- ✅ Interface CLI completa
- ✅ Banco de dados SQLite
- ✅ Comandos status, init, extract

### 🔄 Melhorias Futuras
- 🔄 Correção de warnings de timezone
- 🔄 Otimização de performance
- 🔄 Mais métricas avançadas
- 🔄 Dashboard web
- 🔄 Exportação para mais formatos

A aplicação está **funcional e pronta para uso** com repositórios ativos!

## 🔧 Resolução do Problema SQLite Lock

### ✅ Comandos para resolver:

```bash
# 1. Feche todas as conexões
python -m github_analytics cleanup

# 2. Force desbloqueio
python -m github_analytics unlock

# 3. Verifique se resolveu
python scripts/fix_sqlite_lock.py
```

### 🐘 Alternativa: PostgreSQL (Recomendado)

Para evitar completamente problemas de lock, use PostgreSQL:

```bash
# 1. Inicie PostgreSQL com Docker
docker run --name github-analytics-db \
  -e POSTGRES_PASSWORD=senha123 \
  -e POSTGRES_DB=github_analytics \
  -p 5432:5432 -d postgres:15

# 2. Atualize .env
DATABASE_URL=postgresql://postgres:senha123@localhost:5432/github_analytics

# 3. Inicialize
python -m github_analytics init
```

**Vantagens do PostgreSQL:**
- ✅ Sem problemas de lock
- ✅ Múltiplas conexões simultâneas
- ✅ Melhor performance com grandes volumes
- ✅ Ideal para produção