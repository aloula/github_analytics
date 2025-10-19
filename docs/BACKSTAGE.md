# Configuração do Backstage

Este arquivo `catalog-info.yaml` configura o projeto GitHub Analytics no [Backstage](https://backstage.io/), uma plataforma de portal de desenvolvedores.

## 📋 Componentes Definidos

### 1. **Component: github-analytics**
- **Tipo:** Service
- **Descrição:** Dashboard principal do sistema
- **Dependências:** PostgreSQL, GitHub API
- **APIs:** Fornece MCP Server, consome GitHub REST API

### 2. **Resource: postgresql-database**
- **Tipo:** Database  
- **Descrição:** Banco de dados para armazenamento

### 3. **API: github-analytics-mcp**
- **Tipo:** gRPC
- **Descrição:** Model Context Protocol server

### 4. **System: analytics-platform**
- **Descrição:** Sistema que agrupa todos os componentes

## 🏷️ Tags e Metadados

- **Tags:** python, streamlit, github-api, analytics, dashboard, postgresql, docker, mcp-server
- **Links:** Repositório GitHub, Dashboard local, Documentação
- **Anotações:** Integração com GitHub, documentação técnica

## 🚀 Como Usar

1. **Registrar no Backstage:**
   ```bash
   # Registre o componente apontando para este arquivo
   https://github.com/aloula/github_analytics/blob/main/catalog-info.yaml
   ```

2. **Visualizar no Portal:**
   - Componentes aparecem no catálogo
   - Dependências são mapeadas automaticamente
   - Links para recursos externos funcionais

3. **Documentação Integrada:**
   - TechDocs gerado automaticamente dos arquivos em `docs/`
   - Links diretos para GitHub e dashboard local

## 🔧 Personalização

Para adaptar a outros projetos, modifique:
- `metadata.name` - Nome único do componente
- `annotations.github.com/project-slug` - Repositório GitHub
- `spec.owner` - Proprietário do componente
- `links` - URLs específicas do projeto
- `tags` - Tecnologias utilizadas

## 📚 Referências

- [Backstage Entity Model](https://backstage.io/docs/features/software-catalog/descriptor-format)
- [Component Definition](https://backstage.io/docs/features/software-catalog/descriptor-format#kind-component)
- [System Model](https://backstage.io/docs/features/software-catalog/system-model)