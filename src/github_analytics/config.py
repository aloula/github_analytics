import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega variáveis de ambiente
config_dir = Path(__file__).parent.parent.parent / "config"
env_file = config_dir / ".env"
if env_file.exists():
    load_dotenv(env_file)
else:
    # Tenta carregar do diretório atual também
    current_env = Path.cwd() / "config" / ".env"
    if current_env.exists():
        load_dotenv(current_env)

class Config:
    """Configurações da aplicação"""
    
    # GitHub API
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    GITHUB_API_REQUESTS_PER_HOUR = int(os.getenv("GITHUB_API_REQUESTS_PER_HOUR", "5000"))
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///github_analytics.db")
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    # Reports
    DEFAULT_REPORT_PERIOD_DAYS = int(os.getenv("DEFAULT_REPORT_PERIOD_DAYS", "30"))
    
    @classmethod
    def validate(cls):
        """Valida configurações obrigatórias"""
        errors = []
        
        if not cls.GITHUB_TOKEN:
            errors.append("GITHUB_TOKEN é obrigatório")
        
        if not cls.DATABASE_URL:
            errors.append("DATABASE_URL é obrigatório")
            
        if errors:
            raise ValueError(f"Configurações inválidas: {'; '.join(errors)}")
        
        return True