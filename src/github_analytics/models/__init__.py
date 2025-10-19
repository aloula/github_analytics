from sqlalchemy import create_engine, Column, Integer, BigInteger, String, DateTime, Text, Boolean, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from typing import Optional

Base = declarative_base()

class Repository(Base):
    """Modelo para repositórios GitHub"""
    __tablename__ = 'repositories'
    
    id = Column(Integer, primary_key=True)
    github_id = Column(BigInteger, unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    full_name = Column(String(512), nullable=False)
    owner = Column(String(255), nullable=False)
    description = Column(Text)
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    last_analyzed = Column(DateTime)
    
    # Relacionamentos
    commits = relationship("Commit", back_populates="repository")
    pull_requests = relationship("PullRequest", back_populates="repository")


class Developer(Base):
    """Modelo para desenvolvedores"""
    __tablename__ = 'developers'
    
    id = Column(Integer, primary_key=True)
    github_id = Column(BigInteger, unique=True, nullable=False)
    login = Column(String(255), nullable=False)
    name = Column(String(255))
    email = Column(String(255))
    avatar_url = Column(String(512))
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    
    # Relacionamentos
    commits = relationship("Commit", back_populates="author")
    pull_requests = relationship("PullRequest", back_populates="author")
    reviews = relationship("Review", back_populates="reviewer")


class Commit(Base):
    """Modelo para commits"""
    __tablename__ = 'commits'
    
    id = Column(Integer, primary_key=True)
    sha = Column(String(40), unique=True, nullable=False)
    message = Column(Text, nullable=False)
    committed_at = Column(DateTime, nullable=False)
    additions = Column(Integer, default=0)
    deletions = Column(Integer, default=0)
    changed_files = Column(Integer, default=0)
    
    # Chaves estrangeiras
    repository_id = Column(Integer, ForeignKey('repositories.id'), nullable=False)
    author_id = Column(Integer, ForeignKey('developers.id'), nullable=False)
    
    # Relacionamentos
    repository = relationship("Repository", back_populates="commits")
    author = relationship("Developer", back_populates="commits")


class PullRequest(Base):
    """Modelo para pull requests"""
    __tablename__ = 'pull_requests'
    
    id = Column(Integer, primary_key=True)
    github_id = Column(BigInteger, nullable=False)
    number = Column(Integer, nullable=False)
    title = Column(String(512), nullable=False)
    body = Column(Text)
    state = Column(String(20), nullable=False)  # open, closed, merged
    created_at = Column(DateTime, nullable=False)
    updated_at = Column(DateTime, nullable=False)
    closed_at = Column(DateTime)
    merged_at = Column(DateTime)
    additions = Column(Integer, default=0)
    deletions = Column(Integer, default=0)
    changed_files = Column(Integer, default=0)
    commits_count = Column(Integer, default=0)
    
    # Chaves estrangeiras
    repository_id = Column(Integer, ForeignKey('repositories.id'), nullable=False)
    author_id = Column(Integer, ForeignKey('developers.id'), nullable=False)
    
    # Relacionamentos
    repository = relationship("Repository", back_populates="pull_requests")
    author = relationship("Developer", back_populates="pull_requests")
    reviews = relationship("Review", back_populates="pull_request")


class Review(Base):
    """Modelo para reviews de pull requests"""
    __tablename__ = 'reviews'
    
    id = Column(Integer, primary_key=True)
    github_id = Column(BigInteger, nullable=False)
    state = Column(String(20), nullable=False)  # APPROVED, CHANGES_REQUESTED, COMMENTED
    body = Column(Text)
    submitted_at = Column(DateTime, nullable=False)
    
    # Chaves estrangeiras
    pull_request_id = Column(Integer, ForeignKey('pull_requests.id'), nullable=False)
    reviewer_id = Column(Integer, ForeignKey('developers.id'), nullable=False)
    
    # Relacionamentos
    pull_request = relationship("PullRequest", back_populates="reviews")
    reviewer = relationship("Developer", back_populates="reviews")


class DeveloperMetric(Base):
    """Modelo para métricas agregadas de desenvolvedores"""
    __tablename__ = 'developer_metrics'
    
    id = Column(Integer, primary_key=True)
    developer_id = Column(Integer, ForeignKey('developers.id'), nullable=False)
    repository_id = Column(Integer, ForeignKey('repositories.id'), nullable=False)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    
    # Métricas de commits
    total_commits = Column(Integer, default=0)
    total_additions = Column(Integer, default=0)
    total_deletions = Column(Integer, default=0)
    total_files_changed = Column(Integer, default=0)
    
    # Métricas de PRs
    total_prs = Column(Integer, default=0)
    merged_prs = Column(Integer, default=0)
    avg_pr_size = Column(Float, default=0.0)
    avg_time_to_merge = Column(Float, default=0.0)  # em horas
    
    # Métricas de reviews
    total_reviews = Column(Integer, default=0)
    approved_reviews = Column(Integer, default=0)
    changes_requested_reviews = Column(Integer, default=0)
    
    # Métricas calculadas
    productivity_score = Column(Float, default=0.0)
    quality_score = Column(Float, default=0.0)
    collaboration_score = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    developer = relationship("Developer")
    repository = relationship("Repository")


def create_database_engine(database_url: str):
    """Cria engine do banco de dados"""
    if database_url.startswith('sqlite'):
        # Configurações específicas para SQLite para evitar locks
        engine = create_engine(
            database_url, 
            echo=False,
            pool_timeout=20,
            pool_recycle=-1,
            connect_args={
                'timeout': 30,
                'check_same_thread': False,
                'isolation_level': None  # Autocommit mode
            }
        )
    else:
        engine = create_engine(database_url, echo=False)
    return engine


def create_tables(engine):
    """Cria todas as tabelas no banco"""
    Base.metadata.create_all(engine)


def get_session(engine):
    """Cria uma sessão do banco de dados"""
    Session = sessionmaker(bind=engine)
    return Session()


class DatabaseManager:
    """Gerenciador de conexões do banco de dados"""
    
    def __init__(self, database_url: str):
        self.database_url = database_url
        self.engine = None
    
    def get_engine(self):
        """Obtém engine do banco, criando se necessário"""
        if self.engine is None:
            self.engine = create_database_engine(self.database_url)
        return self.engine
    
    def get_session(self):
        """Cria uma nova sessão"""
        engine = self.get_engine()
        Session = sessionmaker(bind=engine)
        return Session()
    
    def close_all_connections(self):
        """Fecha todas as conexões"""
        if self.engine:
            self.engine.dispose()
            self.engine = None