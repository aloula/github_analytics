"""
Cliente para conectar ao MCP Server de forma simplificada
"""
import asyncio
import sys
import os
from typing import Dict, Any, Optional

# Adiciona o caminho do projeto
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

try:
    from mcp_server.server import GitHubAnalyticsMCPServer
except ImportError:
    print("Erro ao importar GitHubAnalyticsMCPServer")
    GitHubAnalyticsMCPServer = None

class MCPClient:
    """Cliente simplificado para o MCP Server"""
    
    def __init__(self, database_url: str):
        if GitHubAnalyticsMCPServer is None:
            raise ImportError("Não foi possível importar GitHubAnalyticsMCPServer")
        
        # Define a URL do banco nas variáveis de ambiente
        os.environ['DATABASE_URL'] = database_url
        
        self.server = GitHubAnalyticsMCPServer()
        self.loop = None
    
    def _get_or_create_loop(self):
        """Obtém o loop de eventos atual ou cria um novo"""
        try:
            # Tenta obter o loop atual
            loop = asyncio.get_running_loop()
            return loop
        except RuntimeError:
            # Se não há loop rodando, cria um novo
            try:
                loop = asyncio.get_event_loop()
                if loop.is_closed():
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                return loop
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                return loop
    
    def call_tool_sync(self, tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Chama uma ferramenta do MCP Server de forma síncrona"""
        try:
            # Verifica se estamos em um loop já rodando (como no Streamlit)
            try:
                # Se já há um loop rodando, usa asyncio.create_task
                loop = asyncio.get_running_loop()
                # Cria uma task para rodar de forma assíncrona
                import nest_asyncio
                nest_asyncio.apply()
                return asyncio.run(self.call_tool_async(tool_name, arguments))
            except:
                # Se não há loop rodando, usa run_until_complete
                loop = self._get_or_create_loop()
                return loop.run_until_complete(self.call_tool_async(tool_name, arguments))
        except Exception as e:
            print(f"Erro ao chamar ferramenta {tool_name}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    async def call_tool_async(self, tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """Chama uma ferramenta do MCP Server de forma assíncrona"""
        try:
            if arguments is None:
                arguments = {}
            
            # Chama diretamente os métodos da classe
            if tool_name == "query_developer_metrics":
                result = await self.server._query_developer_metrics(**arguments)
            elif tool_name == "analyze_repository_activity":
                result = await self.server._analyze_repository_activity(**arguments)
            elif tool_name == "compare_developers":
                result = await self.server._compare_developers(**arguments)
            elif tool_name == "get_pull_request_insights":
                result = await self.server._get_pull_request_insights(**arguments)
            elif tool_name == "query_custom_sql":
                result = await self.server._query_custom_sql(**arguments)
            else:
                result = f"Ferramenta desconhecida: {tool_name}"
            
            return {"isSuccess": True, "content": [{"text": result}]}
        except Exception as e:
            print(f"Erro ao chamar ferramenta {tool_name}: {e}")
            import traceback
            traceback.print_exc()
            return {"isSuccess": False, "error": str(e)}
    
    def get_available_tools(self) -> list:
        """Retorna a lista de ferramentas disponíveis"""
        return [
            {
                "name": "query_developer_metrics",
                "description": "Consulta métricas de desenvolvedores"
            },
            {
                "name": "analyze_repository_activity", 
                "description": "Analisa atividade do repositório"
            },
            {
                "name": "compare_developers",
                "description": "Compara dois desenvolvedores"
            },
            {
                "name": "get_pull_request_insights",
                "description": "Obtém insights de pull requests"
            },
            {
                "name": "query_custom_sql",
                "description": "Executa consulta SQL personalizada"
            }
        ]
    
    def format_result(self, result: Dict[str, Any]) -> str:
        """Formata o resultado do MCP Server para exibição"""
        if not result or not result.get("isSuccess"):
            return "❌ Erro ao processar a consulta."
        
        content = result.get("content", [])
        if not content:
            return "ℹ️ Nenhum resultado encontrado."
        
        return content[0].get("text", "ℹ️ Resultado sem conteúdo.")