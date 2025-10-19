import click
import logging
import sys
from datetime import datetime
from typing import Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.panel import Panel

from .config import Config
from .models import create_tables, create_database_engine, DatabaseManager
from .extractors import GitHubExtractor
from .reports import ReportGenerator, MetricsCalculator

console = Console()

def setup_logging(level: str = "INFO"):
    """Configura logging da aplicação"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('github_analytics.log')
        ]
    )

@click.group()
@click.option('--log-level', default='INFO', 
              type=click.Choice(['DEBUG', 'INFO', 'WARNING', 'ERROR']),
              help='Nível de log')
def cli(log_level):
    """GitHub Analytics - Extração e análise de dados do GitHub"""
    setup_logging(log_level)
    
    try:
        Config.validate()
    except ValueError as e:
        console.print(f"[red]Erro de configuração: {e}[/red]")
        console.print("[yellow]Verifique o arquivo .env[/yellow]")
        sys.exit(1)

@cli.command()
@click.option('--repo', required=True, help='Repositório no formato owner/repo')
@click.option('--days', default=30, help='Dias para analisar (padrão: 30)')
@click.option('--force', is_flag=True, help='Força nova extração mesmo se dados existirem')
def extract(repo: str, days: int, force: bool):
    """Extrai dados de um repositório GitHub"""
    
    console.print(Panel.fit(
        f"[bold blue]Extraindo dados do repositório {repo}[/bold blue]\n"
        f"Período: {days} dias\n"
        f"Força extração: {'Sim' if force else 'Não'}",
        title="GitHub Analytics"
    ))
    
    try:
        # Cria tabelas se necessário
        engine = create_database_engine(Config.DATABASE_URL)
        create_tables(engine)
        
        # Cria extractor
        extractor = GitHubExtractor(Config.GITHUB_TOKEN, Config.DATABASE_URL)
        
        # Verifica rate limit
        rate_limit = extractor.get_rate_limit()
        remaining = rate_limit['core']['remaining']
        
        if remaining < 100:
            console.print(f"[yellow]Aviso: Apenas {remaining} requests restantes na API[/yellow]")
            if not click.confirm("Continuar?"):
                return
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Extraindo dados...", total=None)
            
            # Executa extração
            stats = extractor.extract_repository_data(repo, days)
            
            progress.update(task, description="Extração concluída!")
        
        # Mostra estatísticas
        table = Table(title="Estatísticas da Extração")
        table.add_column("Métrica", style="cyan")
        table.add_column("Valor", style="magenta")
        
        table.add_row("Repositório", stats['repository'])
        table.add_row("Período", stats['period'])
        table.add_row("Commits extraídos", str(stats['commits_extracted']))
        table.add_row("Pull Requests extraídos", str(stats['pull_requests_extracted']))
        table.add_row("Reviews extraídas", str(stats['reviews_extracted']))
        table.add_row("Desenvolvedores processados", str(stats['developers_processed']))
        
        console.print(table)
        console.print("[green]✓ Extração concluída com sucesso![/green]")
        
    except Exception as e:
        console.print(f"[red]Erro na extração: {e}[/red]")
        logging.error(f"Erro na extração: {e}", exc_info=True)
        sys.exit(1)

@cli.command()
@click.option('--repo', required=True, help='Repositório no formato owner/repo')
@click.option('--days', default=30, help='Período em dias (padrão: 30)')
@click.option('--format', 'output_format', default='text', 
              type=click.Choice(['text', 'html', 'json']),
              help='Formato do relatório')
@click.option('--output', help='Arquivo de saída (opcional)')
@click.option('--top', default=10, help='Número de desenvolvedores no ranking')
def report(repo: str, days: int, output_format: str, output: Optional[str], top: int):
    """Gera relatório de desempenho dos desenvolvedores"""
    
    console.print(Panel.fit(
        f"[bold green]Gerando relatório para {repo}[/bold green]\n"
        f"Período: {days} dias\n"
        f"Formato: {output_format}",
        title="Relatório de Desempenho"
    ))
    
    try:
        generator = ReportGenerator(Config.DATABASE_URL)
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Calculando métricas...", total=None)
            
            # Gera relatório
            report_content = generator.generate_performance_report(
                repo, days, output_format
            )
            
            progress.update(task, description="Relatório gerado!")
        
        # Salva ou exibe relatório
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                f.write(report_content)
            console.print(f"[green]✓ Relatório salvo em: {output}[/green]")
        else:
            if output_format == 'text':
                console.print(report_content)
            else:
                console.print("[yellow]Use --output para salvar relatórios HTML/JSON[/yellow]")
                console.print(report_content[:500] + "..." if len(report_content) > 500 else report_content)
        
    except Exception as e:
        console.print(f"[red]Erro ao gerar relatório: {e}[/red]")
        logging.error(f"Erro ao gerar relatório: {e}", exc_info=True)
        sys.exit(1)

@cli.command()
@click.option('--repo', required=True, help='Repositório no formato owner/repo')
@click.option('--days', default=30, help='Período em dias (padrão: 30)')
@click.option('--top', default=5, help='Top N desenvolvedores')
def ranking(repo: str, days: int, top: int):
    """Mostra ranking de desenvolvedores"""
    
    try:
        calculator = MetricsCalculator(Config.DATABASE_URL)
        metrics = calculator.calculate_developer_metrics(repo, days)
        
        if not metrics:
            console.print("[yellow]Nenhum desenvolvedor encontrado no período[/yellow]")
            return
        
        # Cria tabela de ranking
        table = Table(title=f"Top {top} Desenvolvedores - {repo}")
        table.add_column("Pos", justify="center", style="cyan")
        table.add_column("Desenvolvedor", style="green")
        table.add_column("Score Geral", justify="center", style="bold magenta")
        table.add_column("Produtividade", justify="center", style="blue")
        table.add_column("Qualidade", justify="center", style="yellow")
        table.add_column("Colaboração", justify="center", style="red")
        table.add_column("Commits", justify="center")
        table.add_column("PRs", justify="center")
        table.add_column("Reviews", justify="center")
        
        for i, dev in enumerate(metrics[:top], 1):
            name = dev['developer_name'] or dev['developer_login']
            table.add_row(
                str(i),
                f"{name}\n@{dev['developer_login']}",
                f"{dev['overall_score']:.1f}",
                f"{dev['productivity_score']:.1f}",
                f"{dev['quality_score']:.1f}",
                f"{dev['collaboration_score']:.1f}",
                str(dev['total_commits']),
                str(dev['total_prs']),
                str(dev['total_reviews'])
            )
        
        console.print(table)
        
    except Exception as e:
        console.print(f"[red]Erro ao gerar ranking: {e}[/red]")
        logging.error(f"Erro ao gerar ranking: {e}", exc_info=True)
        sys.exit(1)

@cli.command()
def init():
    """Inicializa o banco de dados"""
    console.print("[blue]Inicializando banco de dados...[/blue]")
    
    try:
        engine = create_database_engine(Config.DATABASE_URL)
        create_tables(engine)
        console.print("[green]✓ Banco de dados inicializado com sucesso![/green]")
        
    except Exception as e:
        console.print(f"[red]Erro ao inicializar banco: {e}[/red]")
        sys.exit(1)

@cli.command()
def status():
    """Mostra status da configuração e conexões"""
    console.print(Panel.fit(
        "[bold blue]GitHub Analytics - Status[/bold blue]",
        title="Status do Sistema"
    ))
    
    try:
        # Testa conexão com GitHub
        extractor = GitHubExtractor(Config.GITHUB_TOKEN, Config.DATABASE_URL)
        rate_limit = extractor.get_rate_limit()
        
        # Testa conexão com banco
        engine = create_database_engine(Config.DATABASE_URL)
        
        # Mostra informações
        table = Table()
        table.add_column("Componente", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Details", style="yellow")
        
        table.add_row("GitHub API", "✓ Conectado", 
                     f"Rate limit: {rate_limit['core']['remaining']}/{rate_limit['core']['limit']}")
        table.add_row("Banco de Dados", "✓ Conectado", 
                     f"URL: {Config.DATABASE_URL[:50]}...")
        table.add_row("Log Level", "✓ Configurado", Config.LOG_LEVEL)
        
        console.print(table)
        
    except Exception as e:
        console.print(f"[red]Erro no status: {e}[/red]")
        sys.exit(1)

@cli.command()
def cleanup():
    """Fecha todas as conexões do banco de dados"""
    console.print("[blue]Fechando conexões do banco de dados...[/blue]")
    
    try:
        # Força fechamento de todas as conexões SQLite
        db_manager = DatabaseManager(Config.DATABASE_URL)
        db_manager.close_all_connections()
        
        console.print("[green]✓ Todas as conexões foram fechadas![/green]")
        console.print("[yellow]Agora você pode acessar o banco pelo DBeaver[/yellow]")
        
    except Exception as e:
        console.print(f"[red]Erro ao fechar conexões: {e}[/red]")
        sys.exit(1)

@cli.command()
def unlock():
    """Força desbloqueio do banco SQLite"""
    console.print("[blue]Forçando desbloqueio do banco SQLite...[/blue]")
    
    try:
        import sqlite3
        import os
        from pathlib import Path
        
        # Localiza o banco de dados
        db_path = "github_analytics.db"
        if not os.path.exists(db_path):
            console.print(f"[red]Banco de dados não encontrado: {db_path}[/red]")
            return
        
        # Fecha todas as conexões da aplicação
        db_manager = DatabaseManager(Config.DATABASE_URL)
        db_manager.close_all_connections()
        
        # Força desbloqueio com SQLite nativo
        try:
            conn = sqlite3.connect(db_path, timeout=30)
            conn.execute("BEGIN IMMEDIATE;")
            conn.rollback()
            conn.close()
            console.print("[green]✓ Desbloqueio bem-sucedido (Método 1)[/green]")
        except Exception as e:
            console.print(f"[yellow]Método 1 falhou: {e}[/yellow]")
            
            # Remove arquivos de lock se existirem
            lock_files = [
                f"{db_path}-shm",
                f"{db_path}-wal", 
                f"{db_path}-journal"
            ]
            
            removed = []
            for lock_file in lock_files:
                if os.path.exists(lock_file):
                    try:
                        os.remove(lock_file)
                        removed.append(lock_file)
                        console.print(f"[yellow]Removido: {lock_file}[/yellow]")
                    except Exception as e2:
                        console.print(f"[red]Erro ao remover {lock_file}: {e2}[/red]")
            
            if removed:
                console.print(f"[green]✓ Arquivos de lock removidos: {len(removed)}[/green]")
            else:
                console.print("[yellow]Nenhum arquivo de lock encontrado[/yellow]")
        
        # Testa o acesso final
        try:
            conn = sqlite3.connect(db_path, timeout=5)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM sqlite_master;")
            count = cursor.fetchone()[0]
            conn.close()
            console.print(f"[green]✓ Banco acessível! {count} objetos encontrados[/green]")
            console.print("[cyan]Agora você pode usar o DBeaver sem problemas[/cyan]")
        except Exception as e:
            console.print(f"[red]Ainda há problemas: {e}[/red]")
            console.print("[yellow]Tente fechar todos os programas que usam o banco[/yellow]")
        
    except Exception as e:
        console.print(f"[red]Erro no desbloqueio: {e}[/red]")
        sys.exit(1)

if __name__ == '__main__':
    cli()