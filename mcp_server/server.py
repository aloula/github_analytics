"""
GitHub Analytics MCP Server

Servidor MCP para consultar dados analíticos do GitHub armazenados no banco de dados.
Permite fazer perguntas naturais sobre métricas de desenvolvedores, commits, PRs, etc.
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Sequence
from sqlalchemy import text, func, and_, or_
from sqlalchemy.orm import sessionmaker

from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
)

# Importa os modelos da aplicação principal
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.github_analytics.models import (
    Repository, Developer, Commit, PullRequest, Review, DeveloperMetric,
    DatabaseManager
)
from src.github_analytics.config import Config

logger = logging.getLogger(__name__)

class GitHubAnalyticsMCPServer:
    """Servidor MCP para GitHub Analytics"""
    
    def __init__(self):
        self.db_manager = DatabaseManager(Config.DATABASE_URL)
        self.server = Server("github-analytics")
        self._setup_tools()
        self._setup_resources()
    
    def _setup_tools(self):
        """Configura as ferramentas disponíveis"""
        
        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """Lista todas as ferramentas disponíveis"""
            return [
                Tool(
                    name="query_developer_metrics",
                    description="Consulta métricas de desenvolvedores com filtros avançados",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "repo_name": {
                                "type": "string",
                                "description": "Nome do repositório (owner/repo)"
                            },
                            "developer_login": {
                                "type": "string",
                                "description": "Login do desenvolvedor (opcional)"
                            },
                            "period_days": {
                                "type": "integer",
                                "description": "Período em dias (padrão: 30)",
                                "default": 30
                            },
                            "min_commits": {
                                "type": "integer", 
                                "description": "Mínimo de commits (opcional)"
                            },
                            "sort_by": {
                                "type": "string",
                                "enum": ["productivity", "quality", "collaboration", "commits", "prs"],
                                "description": "Critério de ordenação",
                                "default": "productivity"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Limite de resultados (padrão: 10)",
                                "default": 10
                            }
                        },
                        "required": ["repo_name"]
                    }
                ),
                Tool(
                    name="analyze_repository_activity",
                    description="Analisa atividade geral de um repositório",
                    inputSchema={
                        "type": "object", 
                        "properties": {
                            "repo_name": {
                                "type": "string",
                                "description": "Nome do repositório (owner/repo)"
                            },
                            "period_days": {
                                "type": "integer",
                                "description": "Período em dias (padrão: 30)",
                                "default": 30
                            }
                        },
                        "required": ["repo_name"]
                    }
                ),
                Tool(
                    name="compare_developers",
                    description="Compara métricas entre desenvolvedores específicos",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "repo_name": {
                                "type": "string", 
                                "description": "Nome do repositório"
                            },
                            "developer_logins": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Lista de logins dos desenvolvedores"
                            },
                            "period_days": {
                                "type": "integer",
                                "description": "Período em dias (padrão: 30)",
                                "default": 30
                            }
                        },
                        "required": ["repo_name", "developer_logins"]
                    }
                ),
                Tool(
                    name="get_pull_request_insights",
                    description="Analisa padrões de pull requests",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "repo_name": {
                                "type": "string",
                                "description": "Nome do repositório"
                            },
                            "period_days": {
                                "type": "integer", 
                                "description": "Período em dias (padrão: 30)",
                                "default": 30
                            },
                            "state": {
                                "type": "string",
                                "enum": ["all", "open", "closed", "merged"],
                                "description": "Estado dos PRs",
                                "default": "all"
                            }
                        },
                        "required": ["repo_name"]
                    }
                ),
                Tool(
                    name="query_custom_sql",
                    description="Executa consulta SQL personalizada (apenas SELECT)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Query SQL (apenas SELECT permitido)"
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Limite de resultados (padrão: 100)",
                                "default": 100
                            }
                        },
                        "required": ["query"]
                    }
                )
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Executa uma ferramenta"""
            try:
                if name == "query_developer_metrics":
                    result = await self._query_developer_metrics(**arguments)
                elif name == "analyze_repository_activity":
                    result = await self._analyze_repository_activity(**arguments)
                elif name == "compare_developers":
                    result = await self._compare_developers(**arguments)
                elif name == "get_pull_request_insights":
                    result = await self._get_pull_request_insights(**arguments)
                elif name == "query_custom_sql":
                    result = await self._query_custom_sql(**arguments)
                else:
                    result = f"Ferramenta desconhecida: {name}"
                
                return [TextContent(type="text", text=str(result))]
                
            except Exception as e:
                logger.error(f"Erro ao executar ferramenta {name}: {e}")
                return [TextContent(type="text", text=f"Erro: {str(e)}")]

    def _setup_resources(self):
        """Configura recursos disponíveis"""
        
        @self.server.list_resources()
        async def handle_list_resources() -> List[Resource]:
            """Lista recursos disponíveis"""
            return [
                Resource(
                    uri="github-analytics://schema",
                    name="Database Schema",
                    description="Esquema do banco de dados com tabelas e colunas",
                    mimeType="application/json"
                ),
                Resource(
                    uri="github-analytics://repositories",
                    name="Repositories List", 
                    description="Lista de repositórios analisados",
                    mimeType="application/json"
                )
            ]
        
        @self.server.read_resource()
        async def handle_read_resource(uri: str) -> str:
            """Lê um recurso específico"""
            if uri == "github-analytics://schema":
                return await self._get_database_schema()
            elif uri == "github-analytics://repositories":
                return await self._get_repositories_list()
            else:
                raise ValueError(f"Recurso desconhecido: {uri}")

    async def _query_developer_metrics(
        self, 
        repo_name: str,
        developer_login: Optional[str] = None,
        period_days: int = 30,
        min_commits: Optional[int] = None,
        sort_by: str = "productivity",
        limit: int = 10
    ) -> str:
        """Consulta métricas de desenvolvedores"""
        session = self.db_manager.get_session()
        
        try:
            # Busca o repositório
            repo = session.query(Repository).filter_by(full_name=repo_name).first()
            if not repo:
                return f"Repositório '{repo_name}' não encontrado no banco de dados."
            
            # Define período
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=period_days)
            
            # Query base
            query = session.query(
                Developer.login,
                Developer.name,
                func.count(Commit.id).label('total_commits'),
                func.coalesce(func.sum(Commit.additions), 0).label('total_additions'),
                func.coalesce(func.sum(Commit.deletions), 0).label('total_deletions'),
                func.count(PullRequest.id).label('total_prs')
            ).select_from(Developer)\
            .outerjoin(Commit, and_(
                Commit.author_id == Developer.id,
                Commit.repository_id == repo.id,
                Commit.committed_at >= start_date,
                Commit.committed_at <= end_date
            ))\
            .outerjoin(PullRequest, and_(
                PullRequest.author_id == Developer.id,
                PullRequest.repository_id == repo.id,
                PullRequest.created_at >= start_date,
                PullRequest.created_at <= end_date
            ))
            
            # Filtros
            if developer_login:
                query = query.filter(Developer.login == developer_login)
            
            query = query.group_by(Developer.id, Developer.login, Developer.name)
            
            if min_commits:
                query = query.having(func.count(Commit.id) >= min_commits)
            
            # Ordenação
            if sort_by == "commits":
                query = query.order_by(func.count(Commit.id).desc())
            elif sort_by == "prs":
                query = query.order_by(func.count(PullRequest.id).desc())
            else:
                # Para outros casos, ordena por commits como fallback
                query = query.order_by(func.count(Commit.id).desc())
            
            results = query.limit(limit).all()
            
            if not results:
                return f"Nenhum desenvolvedor encontrado para o repositório '{repo_name}' no período de {period_days} dias."
            
            # Formata resultado
            output = [f"# Métricas de Desenvolvedores - {repo_name}"]
            output.append(f"**Período:** {period_days} dias ({start_date.strftime('%Y-%m-%d')} a {end_date.strftime('%Y-%m-%d')})")
            output.append(f"**Total de desenvolvedores:** {len(results)}")
            output.append("")
            
            for i, dev in enumerate(results, 1):
                name = dev.name or dev.login
                total_changes = dev.total_additions + dev.total_deletions
                output.append(f"## {i}. {name} (@{dev.login})")
                output.append(f"- **Commits:** {dev.total_commits}")
                output.append(f"- **Pull Requests:** {dev.total_prs}")
                output.append(f"- **Linhas adicionadas:** {dev.total_additions:,}")
                output.append(f"- **Linhas removidas:** {dev.total_deletions:,}")
                output.append(f"- **Total de mudanças:** {total_changes:,}")
                output.append("")
            
            return "\n".join(output)
            
        finally:
            session.close()

    async def _analyze_repository_activity(self, repo_name: str, period_days: int = 30) -> str:
        """Analisa atividade geral do repositório"""
        session = self.db_manager.get_session()
        
        try:
            repo = session.query(Repository).filter_by(full_name=repo_name).first()
            if not repo:
                return f"Repositório '{repo_name}' não encontrado."
            
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=period_days)
            
            # Estatísticas gerais
            total_commits = session.query(Commit).filter(
                Commit.repository_id == repo.id,
                Commit.committed_at >= start_date,
                Commit.committed_at <= end_date
            ).count()
            
            total_prs = session.query(PullRequest).filter(
                PullRequest.repository_id == repo.id,
                PullRequest.created_at >= start_date,
                PullRequest.created_at <= end_date
            ).count()
            
            merged_prs = session.query(PullRequest).filter(
                PullRequest.repository_id == repo.id,
                PullRequest.created_at >= start_date,
                PullRequest.created_at <= end_date,
                PullRequest.merged_at.isnot(None)
            ).count()
            
            active_developers = session.query(Developer.id).join(Commit).filter(
                Commit.repository_id == repo.id,
                Commit.committed_at >= start_date,
                Commit.committed_at <= end_date
            ).distinct().count()
            
            # Soma de adições e deleções
            changes_sum = session.query(
                func.coalesce(func.sum(Commit.additions), 0).label('total_additions'),
                func.coalesce(func.sum(Commit.deletions), 0).label('total_deletions')
            ).filter(
                Commit.repository_id == repo.id,
                Commit.committed_at >= start_date,
                Commit.committed_at <= end_date
            ).first()
            
            total_additions = changes_sum.total_additions if changes_sum else 0
            total_deletions = changes_sum.total_deletions if changes_sum else 0
            
            # Taxa de merge
            merge_rate = (merged_prs / total_prs * 100) if total_prs > 0 else 0
            
            output = [f"# Análise de Atividade - {repo_name}"]
            output.append(f"**Período:** {period_days} dias ({start_date.strftime('%Y-%m-%d')} a {end_date.strftime('%Y-%m-%d')})")
            output.append("")
            output.append("## 📊 Estatísticas Gerais")
            output.append(f"- **Total de commits:** {total_commits:,}")
            output.append(f"- **Total de PRs:** {total_prs}")
            output.append(f"- **PRs merged:** {merged_prs} ({merge_rate:.1f}%)")
            output.append(f"- **Desenvolvedores ativos:** {active_developers}")
            output.append("")
            output.append("## 📝 Mudanças no Código")
            output.append(f"- **Linhas adicionadas:** {total_additions:,}")
            output.append(f"- **Linhas removidas:** {total_deletions:,}")
            output.append(f"- **Total de mudanças:** {total_additions + total_deletions:,}")
            output.append("")
            
            if total_commits > 0:
                avg_commits_per_day = total_commits / period_days
                output.append("## 📈 Médias")
                output.append(f"- **Commits por dia:** {avg_commits_per_day:.1f}")
                if active_developers > 0:
                    avg_commits_per_dev = total_commits / active_developers
                    output.append(f"- **Commits por desenvolvedor:** {avg_commits_per_dev:.1f}")
            
            return "\n".join(output)
            
        finally:
            session.close()

    async def _compare_developers(self, repo_name: str, developer_logins: List[str], period_days: int = 30) -> str:
        """Compara métricas entre desenvolvedores"""
        session = self.db_manager.get_session()
        
        try:
            repo = session.query(Repository).filter_by(full_name=repo_name).first()
            if not repo:
                return f"Repositório '{repo_name}' não encontrado."
            
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=period_days)
            
            developers_data = []
            
            for login in developer_logins:
                dev = session.query(Developer).filter_by(login=login).first()
                if not dev:
                    developers_data.append({
                        'login': login,
                        'name': 'Não encontrado',
                        'commits': 0,
                        'prs': 0,
                        'additions': 0,
                        'deletions': 0,
                        'reviews': 0
                    })
                    continue
                
                # Commits
                commits = session.query(Commit).filter(
                    Commit.author_id == dev.id,
                    Commit.repository_id == repo.id,
                    Commit.committed_at >= start_date,
                    Commit.committed_at <= end_date
                ).all()
                
                total_commits = len(commits)
                total_additions = sum(c.additions or 0 for c in commits)
                total_deletions = sum(c.deletions or 0 for c in commits)
                
                # PRs
                total_prs = session.query(PullRequest).filter(
                    PullRequest.author_id == dev.id,
                    PullRequest.repository_id == repo.id,
                    PullRequest.created_at >= start_date,
                    PullRequest.created_at <= end_date
                ).count()
                
                # Reviews
                total_reviews = session.query(Review).join(PullRequest).filter(
                    Review.reviewer_id == dev.id,
                    PullRequest.repository_id == repo.id,
                    Review.submitted_at >= start_date,
                    Review.submitted_at <= end_date
                ).count()
                
                developers_data.append({
                    'login': login,
                    'name': dev.name or login,
                    'commits': total_commits,
                    'prs': total_prs,
                    'additions': total_additions,
                    'deletions': total_deletions,
                    'reviews': total_reviews
                })
            
            output = [f"# Comparação de Desenvolvedores - {repo_name}"]
            output.append(f"**Período:** {period_days} dias")
            output.append("")
            
            # Tabela comparativa
            output.append("| Desenvolvedor | Commits | PRs | Linhas+ | Linhas- | Reviews |")
            output.append("|---------------|---------|-----|---------|---------|---------|")
            
            for dev_data in developers_data:
                name = dev_data['name'][:20] + "..." if len(dev_data['name']) > 20 else dev_data['name']
                output.append(f"| {name} | {dev_data['commits']} | {dev_data['prs']} | {dev_data['additions']:,} | {dev_data['deletions']:,} | {dev_data['reviews']} |")
            
            output.append("")
            
            # Insights
            if len(developers_data) > 1:
                output.append("## 🔍 Insights")
                
                # Maior número de commits
                max_commits_dev = max(developers_data, key=lambda x: x['commits'])
                if max_commits_dev['commits'] > 0:
                    output.append(f"- **Mais commits:** {max_commits_dev['name']} ({max_commits_dev['commits']} commits)")
                
                # Maior número de PRs
                max_prs_dev = max(developers_data, key=lambda x: x['prs'])
                if max_prs_dev['prs'] > 0:
                    output.append(f"- **Mais PRs:** {max_prs_dev['name']} ({max_prs_dev['prs']} PRs)")
                
                # Maior número de mudanças
                for dev_data in developers_data:
                    dev_data['total_changes'] = dev_data['additions'] + dev_data['deletions']
                
                max_changes_dev = max(developers_data, key=lambda x: x['total_changes'])
                if max_changes_dev['total_changes'] > 0:
                    output.append(f"- **Mais mudanças no código:** {max_changes_dev['name']} ({max_changes_dev['total_changes']:,} linhas)")
                
                # Mais reviews
                max_reviews_dev = max(developers_data, key=lambda x: x['reviews'])
                if max_reviews_dev['reviews'] > 0:
                    output.append(f"- **Mais reviews:** {max_reviews_dev['name']} ({max_reviews_dev['reviews']} reviews)")
            
            return "\n".join(output)
            
        finally:
            session.close()

    async def _get_pull_request_insights(self, repo_name: str, period_days: int = 30, state: str = "all") -> str:
        """Analisa padrões de pull requests"""
        session = self.db_manager.get_session()
        
        try:
            repo = session.query(Repository).filter_by(full_name=repo_name).first()
            if not repo:
                return f"Repositório '{repo_name}' não encontrado."
            
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=period_days)
            
            # Query base
            query = session.query(PullRequest).filter(
                PullRequest.repository_id == repo.id,
                PullRequest.created_at >= start_date,
                PullRequest.created_at <= end_date
            )
            
            # Filtro por estado
            if state != "all":
                if state == "merged":
                    query = query.filter(PullRequest.merged_at.isnot(None))
                elif state == "closed":
                    query = query.filter(
                        PullRequest.closed_at.isnot(None),
                        PullRequest.merged_at.is_(None)
                    )
                elif state == "open":
                    query = query.filter(PullRequest.closed_at.is_(None))
            
            prs = query.all()
            
            if not prs:
                return f"Nenhum PR encontrado para {repo_name} no período especificado."
            
            # Análises
            total_prs = len(prs)
            merged_prs = len([pr for pr in prs if pr.merged_at])
            closed_prs = len([pr for pr in prs if pr.closed_at and not pr.merged_at])
            open_prs = len([pr for pr in prs if not pr.closed_at])
            
            # Tamanhos dos PRs
            pr_sizes = []
            merge_times = []
            
            for pr in prs:
                size = (pr.additions or 0) + (pr.deletions or 0)
                if size > 0:
                    pr_sizes.append(size)
                
                if pr.merged_at and pr.created_at:
                    delta = pr.merged_at - pr.created_at
                    merge_times.append(delta.total_seconds() / 3600)  # em horas
            
            avg_size = sum(pr_sizes) / len(pr_sizes) if pr_sizes else 0
            avg_merge_time = sum(merge_times) / len(merge_times) if merge_times else 0
            
            # Top contribuidores de PRs
            pr_authors = {}
            for pr in prs:
                author_login = session.query(Developer.login).filter_by(id=pr.author_id).scalar()
                if author_login:
                    pr_authors[author_login] = pr_authors.get(author_login, 0) + 1
            
            top_authors = sorted(pr_authors.items(), key=lambda x: x[1], reverse=True)[:5]
            
            output = [f"# Análise de Pull Requests - {repo_name}"]
            output.append(f"**Período:** {period_days} dias")
            output.append(f"**Estado filtrado:** {state}")
            output.append("")
            
            output.append("## 📊 Estatísticas Gerais")
            output.append(f"- **Total de PRs:** {total_prs}")
            output.append(f"- **PRs merged:** {merged_prs} ({merged_prs/total_prs*100:.1f}%)")
            output.append(f"- **PRs fechados (não merged):** {closed_prs} ({closed_prs/total_prs*100:.1f}%)")
            output.append(f"- **PRs abertos:** {open_prs} ({open_prs/total_prs*100:.1f}%)")
            output.append("")
            
            if pr_sizes:
                output.append("## 📏 Tamanho dos PRs")
                output.append(f"- **Tamanho médio:** {avg_size:.0f} linhas")
                output.append(f"- **Menor PR:** {min(pr_sizes)} linhas")
                output.append(f"- **Maior PR:** {max(pr_sizes):,} linhas")
                output.append("")
            
            if merge_times:
                output.append("## ⏰ Tempo para Merge")
                output.append(f"- **Tempo médio:** {avg_merge_time:.1f} horas")
                output.append(f"- **Mais rápido:** {min(merge_times):.1f} horas")
                output.append(f"- **Mais lento:** {max(merge_times):.1f} horas")
                output.append("")
            
            if top_authors:
                output.append("## 👥 Top Contribuidores")
                for i, (author, count) in enumerate(top_authors, 1):
                    output.append(f"{i}. **@{author}** - {count} PRs")
                output.append("")
            
            return "\n".join(output)
            
        finally:
            session.close()

    async def _query_custom_sql(self, query: str, limit: int = 100) -> str:
        """Executa consulta SQL personalizada"""
        
        # Segurança: apenas SELECT permitido
        query_clean = query.strip().upper()
        if not query_clean.startswith('SELECT'):
            return "Erro: Apenas consultas SELECT são permitidas."
        
        # Bloqueia comandos perigosos
        dangerous_commands = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE']
        for cmd in dangerous_commands:
            if cmd in query_clean:
                return f"Erro: Comando '{cmd}' não é permitido."
        
        session = self.db_manager.get_session()
        
        try:
            # Adiciona LIMIT se não existir
            if 'LIMIT' not in query_clean:
                query += f" LIMIT {limit}"
            
            result = session.execute(text(query))
            rows = result.fetchall()
            
            if not rows:
                return "Consulta executada com sucesso, mas nenhum resultado encontrado."
            
            # Formata resultado
            columns = result.keys()
            output = [f"# Resultado da Consulta SQL"]
            output.append(f"**Registros encontrados:** {len(rows)}")
            output.append("")
            
            # Cabeçalho da tabela
            header = "| " + " | ".join(str(col) for col in columns) + " |"
            separator = "|" + "|".join("---" for _ in columns) + "|"
            output.append(header)
            output.append(separator)
            
            # Dados
            for row in rows:
                row_data = "| " + " | ".join(str(val) if val is not None else "NULL" for val in row) + " |"
                output.append(row_data)
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Erro ao executar consulta: {str(e)}"
        finally:
            session.close()

    async def _get_database_schema(self) -> str:
        """Retorna esquema do banco de dados"""
        schema = {
            "repositories": {
                "description": "Repositórios GitHub analisados",
                "columns": {
                    "id": "ID único",
                    "github_id": "ID do GitHub",
                    "name": "Nome do repositório",
                    "full_name": "Nome completo (owner/repo)",
                    "owner": "Proprietário",
                    "description": "Descrição",
                    "created_at": "Data de criação",
                    "updated_at": "Última atualização",
                    "last_analyzed": "Última análise"
                }
            },
            "developers": {
                "description": "Desenvolvedores",
                "columns": {
                    "id": "ID único",
                    "github_id": "ID do GitHub",
                    "login": "Login/username",
                    "name": "Nome real",
                    "email": "Email",
                    "avatar_url": "URL do avatar"
                }
            },
            "commits": {
                "description": "Commits individuais",
                "columns": {
                    "id": "ID único",
                    "sha": "Hash do commit",
                    "message": "Mensagem",
                    "committed_at": "Data do commit",
                    "additions": "Linhas adicionadas",
                    "deletions": "Linhas removidas",
                    "changed_files": "Arquivos modificados",
                    "repository_id": "ID do repositório",
                    "author_id": "ID do autor"
                }
            },
            "pull_requests": {
                "description": "Pull Requests",
                "columns": {
                    "id": "ID único",
                    "github_id": "ID do GitHub",
                    "number": "Número do PR",
                    "title": "Título",
                    "state": "Estado (open/closed/merged)",
                    "created_at": "Data de criação",
                    "merged_at": "Data de merge",
                    "additions": "Linhas adicionadas",
                    "deletions": "Linhas removidas",
                    "repository_id": "ID do repositório",
                    "author_id": "ID do autor"
                }
            },
            "reviews": {
                "description": "Reviews de pull requests",
                "columns": {
                    "id": "ID único",
                    "github_id": "ID do GitHub",
                    "state": "Estado (APPROVED/CHANGES_REQUESTED/COMMENTED)",
                    "body": "Comentário",
                    "submitted_at": "Data de submissão",
                    "pull_request_id": "ID do PR",
                    "reviewer_id": "ID do reviewer"
                }
            }
        }
        
        return json.dumps(schema, indent=2, ensure_ascii=False)

    async def _get_repositories_list(self) -> str:
        """Retorna lista de repositórios"""
        session = self.db_manager.get_session()
        
        try:
            repos = session.query(Repository).all()
            repos_list = []
            
            for repo in repos:
                repos_list.append({
                    "full_name": repo.full_name,
                    "owner": repo.owner,
                    "name": repo.name,
                    "description": repo.description,
                    "last_analyzed": repo.last_analyzed.isoformat() if repo.last_analyzed else None
                })
            
            return json.dumps(repos_list, indent=2, ensure_ascii=False, default=str)
            
        finally:
            session.close()

    async def run(self):
        """Executa o servidor MCP"""
        async with stdio_server() as streams:
            await self.server.run(
                streams[0], streams[1], InitializationOptions(
                    server_name="github-analytics",
                    server_version="1.0.0",
                    capabilities=self.server.get_capabilities(
                        notification_options=None,
                        experimental_capabilities={}
                    )
                )
            )

async def main():
    """Função principal"""
    logging.basicConfig(level=logging.INFO)
    server = GitHubAnalyticsMCPServer()
    await server.run()

if __name__ == "__main__":
    asyncio.run(main())