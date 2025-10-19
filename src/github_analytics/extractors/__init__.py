from github import Github
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Any
import logging
from ..models import (
    Repository, Developer, Commit, PullRequest, Review,
    get_session, create_database_engine, DatabaseManager
)
from ..config import Config

logger = logging.getLogger(__name__)


class GitHubExtractor:
    """Extrator de dados do GitHub"""
    
    def __init__(self, github_token: str, database_url: str):
        self.github = Github(github_token)
        self.db_manager = DatabaseManager(database_url)
        
    def extract_repository_data(self, repo_full_name: str, days_back: int = 30) -> Dict[str, Any]:
        """
        Extrai dados completos de um repositório
        
        Args:
            repo_full_name: Nome completo do repo (owner/repo)
            days_back: Quantos dias para trás buscar dados
            
        Returns:
            Dicionário com estatísticas da extração
        """
        logger.info(f"Iniciando extração de dados para {repo_full_name}")
        
        session = self.db_manager.get_session()
        try:
            # Busca o repositório no GitHub
            github_repo = self.github.get_repo(repo_full_name)
            
            # Salva/atualiza dados do repositório
            repo = self._save_repository(session, github_repo)
            
            # Define período de análise
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)
            
            stats = {
                'repository': repo_full_name,
                'period': f"{start_date.date()} to {end_date.date()}",
                'commits_extracted': 0,
                'pull_requests_extracted': 0,
                'developers_processed': 0,
                'reviews_extracted': 0
            }
            
            # Extrai commits
            stats['commits_extracted'] = self._extract_commits(
                session, github_repo, repo, start_date, end_date
            )
            
            # Extrai pull requests e reviews
            pr_stats = self._extract_pull_requests(
                session, github_repo, repo, start_date, end_date
            )
            stats['pull_requests_extracted'] = pr_stats['prs']
            stats['reviews_extracted'] = pr_stats['reviews']
            
            # Conta desenvolvedores únicos
            stats['developers_processed'] = session.query(Developer).count()
            
            # Atualiza timestamp da última análise
            repo.last_analyzed = datetime.utcnow()
            session.commit()
            
            logger.info(f"Extração concluída: {stats}")
            return stats
            
        except Exception as e:
            session.rollback()
            logger.error(f"Erro na extração: {e}")
            raise
        finally:
            session.close()
            # Fecha todas as conexões para evitar locks
            self.db_manager.close_all_connections()
    
    def _save_repository(self, session: Session, github_repo) -> Repository:
        """Salva ou atualiza dados do repositório"""
        repo = session.query(Repository).filter_by(github_id=github_repo.id).first()
        
        if not repo:
            # Trata datas timezone
            created_at = github_repo.created_at
            updated_at = github_repo.updated_at
            if created_at and created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            if updated_at and updated_at.tzinfo is None:
                updated_at = updated_at.replace(tzinfo=timezone.utc)
                
            repo = Repository(
                github_id=github_repo.id,
                name=github_repo.name,
                full_name=github_repo.full_name,
                owner=github_repo.owner.login,
                description=github_repo.description,
                created_at=created_at,
                updated_at=updated_at
            )
            session.add(repo)
        else:
            # Trata data timezone na atualização
            updated_at = github_repo.updated_at
            if updated_at and updated_at.tzinfo is None:
                updated_at = updated_at.replace(tzinfo=timezone.utc)
            repo.updated_at = updated_at
            repo.description = github_repo.description
        
        session.commit()
        return repo
    
    def _save_developer(self, session: Session, github_user) -> Developer:
        """Salva ou atualiza dados do desenvolvedor"""
        if not github_user:
            return None
            
        dev = session.query(Developer).filter_by(github_id=github_user.id).first()
        
        if not dev:
            # Trata datas timezone
            created_at = github_user.created_at
            updated_at = github_user.updated_at
            if created_at and created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            if updated_at and updated_at.tzinfo is None:
                updated_at = updated_at.replace(tzinfo=timezone.utc)
                
            dev = Developer(
                github_id=github_user.id,
                login=github_user.login,
                name=github_user.name,
                email=github_user.email,
                avatar_url=github_user.avatar_url,
                created_at=created_at,
                updated_at=updated_at
            )
            session.add(dev)
        else:
            # Trata data timezone na atualização
            updated_at = github_user.updated_at
            if updated_at and updated_at.tzinfo is None:
                updated_at = updated_at.replace(tzinfo=timezone.utc)
                
            dev.name = github_user.name
            dev.email = github_user.email
            dev.avatar_url = github_user.avatar_url
            dev.updated_at = updated_at
        
        session.commit()
        return dev
    
    def _extract_commits(self, session: Session, github_repo, repo: Repository, 
                        start_date: datetime, end_date: datetime) -> int:
        """Extrai commits do período especificado"""
        logger.info(f"Extraindo commits de {start_date} até {end_date}")
        
        commits_count = 0
        commits = github_repo.get_commits(since=start_date, until=end_date)
        
        for github_commit in commits:
            try:
                # Verifica se já existe
                existing = session.query(Commit).filter_by(sha=github_commit.sha).first()
                if existing:
                    continue
                
                # Salva o autor
                author = self._save_developer(session, github_commit.author)
                if not author:
                    continue
                
                # Cria o commit (garante timezone)
                commit_date = github_commit.commit.committer.date
                if commit_date.tzinfo is None:
                    commit_date = commit_date.replace(tzinfo=timezone.utc)
                    
                commit = Commit(
                    sha=github_commit.sha,
                    message=github_commit.commit.message,
                    committed_at=commit_date,
                    repository_id=repo.id,
                    author_id=author.id
                )
                
                # Adiciona estatísticas se disponíveis
                if github_commit.stats:
                    commit.additions = github_commit.stats.additions
                    commit.deletions = github_commit.stats.deletions
                    commit.changed_files = len(github_commit.files) if github_commit.files else 0
                
                session.add(commit)
                commits_count += 1
                
                if commits_count % 50 == 0:
                    session.commit()
                    logger.info(f"Processados {commits_count} commits")
                    
            except Exception as e:
                logger.warning(f"Erro ao processar commit {github_commit.sha}: {e}")
                continue
        
        session.commit()
        logger.info(f"Total de commits extraídos: {commits_count}")
        return commits_count
    
    def _extract_pull_requests(self, session: Session, github_repo, repo: Repository,
                              start_date: datetime, end_date: datetime) -> Dict[str, int]:
        """Extrai pull requests e reviews do período"""
        logger.info(f"Extraindo PRs de {start_date} até {end_date}")
        
        prs_count = 0
        reviews_count = 0
        
        # Busca PRs fechados no período
        prs = github_repo.get_pulls(
            state='all',
            sort='updated',
            direction='desc'
        )
        
        for github_pr in prs:
            try:
                # Filtra por data (converte para timezone-aware se necessário)
                pr_updated = github_pr.updated_at
                pr_created = github_pr.created_at
                
                # Adiciona timezone UTC se as datas não tiverem timezone
                if pr_updated.tzinfo is None:
                    pr_updated = pr_updated.replace(tzinfo=timezone.utc)
                if pr_created.tzinfo is None:
                    pr_created = pr_created.replace(tzinfo=timezone.utc)
                
                # Garante que start_date e end_date tenham timezone
                if start_date.tzinfo is None:
                    start_date = start_date.replace(tzinfo=timezone.utc)
                if end_date.tzinfo is None:
                    end_date = end_date.replace(tzinfo=timezone.utc)
                
                if pr_updated < start_date:
                    break
                
                if pr_created > end_date:
                    continue
                
                # Verifica se já existe
                existing = session.query(PullRequest).filter_by(
                    github_id=github_pr.id
                ).first()
                
                if existing:
                    continue
                
                # Salva o autor
                author = self._save_developer(session, github_pr.user)
                if not author:
                    continue
                
                # Cria o PR (trata datas timezone)
                created_at = github_pr.created_at
                updated_at = github_pr.updated_at
                closed_at = github_pr.closed_at
                merged_at = github_pr.merged_at
                
                if created_at and created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=timezone.utc)
                if updated_at and updated_at.tzinfo is None:
                    updated_at = updated_at.replace(tzinfo=timezone.utc)
                if closed_at and closed_at.tzinfo is None:
                    closed_at = closed_at.replace(tzinfo=timezone.utc)
                if merged_at and merged_at.tzinfo is None:
                    merged_at = merged_at.replace(tzinfo=timezone.utc)
                    
                pr = PullRequest(
                    github_id=github_pr.id,
                    number=github_pr.number,
                    title=github_pr.title,
                    body=github_pr.body,
                    state=github_pr.state,
                    created_at=created_at,
                    updated_at=updated_at,
                    closed_at=closed_at,
                    merged_at=merged_at,
                    repository_id=repo.id,
                    author_id=author.id
                )
                
                # Adiciona estatísticas
                if github_pr.additions is not None:
                    pr.additions = github_pr.additions
                if github_pr.deletions is not None:
                    pr.deletions = github_pr.deletions
                if github_pr.changed_files is not None:
                    pr.changed_files = github_pr.changed_files
                if github_pr.commits is not None:
                    pr.commits_count = github_pr.commits
                
                session.add(pr)
                prs_count += 1
                
                # Extrai reviews do PR
                reviews_count += self._extract_reviews(session, github_pr, pr)
                
                if prs_count % 25 == 0:
                    session.commit()
                    logger.info(f"Processados {prs_count} PRs")
                    
            except Exception as e:
                logger.warning(f"Erro ao processar PR #{github_pr.number}: {e}")
                continue
        
        session.commit()
        logger.info(f"Total de PRs extraídos: {prs_count}, Reviews: {reviews_count}")
        
        return {'prs': prs_count, 'reviews': reviews_count}
    
    def _extract_reviews(self, session: Session, github_pr, pr: PullRequest) -> int:
        """Extrai reviews de um pull request"""
        reviews_count = 0
        
        try:
            reviews = github_pr.get_reviews()
            
            for github_review in reviews:
                try:
                    # Verifica se já existe
                    existing = session.query(Review).filter_by(
                        github_id=github_review.id
                    ).first()
                    
                    if existing:
                        continue
                    
                    # Salva o reviewer
                    reviewer = self._save_developer(session, github_review.user)
                    if not reviewer:
                        continue
                    
                    # Cria o review (trata data timezone)
                    submitted_at = github_review.submitted_at
                    if submitted_at and submitted_at.tzinfo is None:
                        submitted_at = submitted_at.replace(tzinfo=timezone.utc)
                        
                    review = Review(
                        github_id=github_review.id,
                        state=github_review.state,
                        body=github_review.body,
                        submitted_at=submitted_at,
                        pull_request_id=pr.id,
                        reviewer_id=reviewer.id
                    )
                    
                    session.add(review)
                    reviews_count += 1
                    
                except Exception as e:
                    logger.warning(f"Erro ao processar review: {e}")
                    continue
                    
        except Exception as e:
            logger.warning(f"Erro ao buscar reviews do PR #{github_pr.number}: {e}")
        
        return reviews_count
    
    def get_rate_limit(self) -> Dict[str, Any]:
        """Retorna informações sobre rate limit da API"""
        rate_limit = self.github.get_rate_limit()
        return {
            'core': {
                'remaining': rate_limit.core.remaining,
                'limit': rate_limit.core.limit,
                'reset': rate_limit.core.reset
            },
            'search': {
                'remaining': rate_limit.search.remaining,
                'limit': rate_limit.search.limit,
                'reset': rate_limit.search.reset
            }
        }