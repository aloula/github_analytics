"""
GitHub Analytics MCP Server - Configuração

Arquivo de configuração para execução do servidor MCP
"""

import sys
import os

# Adiciona o caminho dos módulos da aplicação principal
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, '..', 'src')
sys.path.insert(0, src_dir)

# Agora importa o servidor
from .server import main

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())