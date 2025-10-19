"""
GitHub Analytics Dashboard - Versão Simplificada e Funcional
"""
import streamlit as st
import os
from pathlib import Path
from mcp_client import MCPClient

# Carrega variáveis de ambiente de arquivos .env se existirem
def load_env_file(file_path):
    """Carrega variáveis de ambiente de um arquivo .env"""
    if Path(file_path).exists():
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    if key not in os.environ:  # Não sobrescreve se já existe
                        os.environ[key] = value

# Tenta carregar .env da raiz do projeto
for env_file in ['.env']:
    load_env_file(env_file)

# Configura o banco a partir de variável de ambiente
DATABASE_URL = os.getenv('DATABASE_URL')
if not DATABASE_URL:
    st.error("❌ Variável de ambiente DATABASE_URL não configurada!")
    st.info("Configure DATABASE_URL no arquivo .env ou como variável de ambiente")
    st.stop()

@st.cache_resource
def get_mcp_client():
    """Inicializa o cliente MCP"""
    return MCPClient(DATABASE_URL)

@st.cache_data(ttl=300)  # Cache por 5 minutos
def get_developers_list(_client, repo_name):
    """Busca lista de desenvolvedores do repositório"""
    try:
        # Query SQL dinâmica baseada no repositório selecionado
        query = f"SELECT DISTINCT login FROM developers d JOIN commits c ON d.id = c.author_id JOIN repositories r ON c.repository_id = r.id WHERE r.full_name = '{repo_name}' ORDER BY login LIMIT 50"
        
        result = _client.call_tool_sync('query_custom_sql', {'query': query})
        
        if result and result.get('isSuccess'):
            content = result.get('content', [{}])[0].get('text', '')
            
            # Extrai os desenvolvedores da tabela markdown
            developers = []
            lines = content.split('\n')
            
            for line in lines:
                # Procura linhas que contém dados (formato: | nome |)
                if '|' in line and not line.startswith('|---') and not line.startswith('| login') and line.strip() != '|---|':
                    parts = line.split('|')
                    if len(parts) >= 2:
                        dev_name = parts[1].strip()
                        if dev_name and dev_name not in ['login', '', '---']:
                            developers.append(dev_name)
            
            # Remove duplicatas e ordena
            unique_developers = sorted(list(set(developers)))
            
            if unique_developers:
                return ["Selecione um desenvolvedor..."] + unique_developers
            else:
                return ["Nenhum desenvolvedor encontrado"]
                
        else:
            return ["Erro ao carregar dados"]
            
    except Exception as e:
        return ["Erro: " + str(e)]

@st.cache_data(ttl=600)  # Cache por 10 minutos
def get_repositories_list(_client):
    """Busca lista de repositórios disponíveis no banco"""
    try:
        result = _client.call_tool_sync('query_custom_sql', {
            'query': 'SELECT full_name FROM repositories ORDER BY full_name'
        })
        
        if result and result.get('isSuccess'):
            content = result.get('content', [{}])[0].get('text', '')
            
            # Extrai os repositórios da tabela markdown
            repositories = []
            lines = content.split('\n')
            
            for line in lines:
                if '|' in line and not line.startswith('|---') and not line.startswith('| full_name') and line.strip() != '|---|':
                    parts = line.split('|')
                    if len(parts) >= 2:
                        repo_name = parts[1].strip()
                        if repo_name and repo_name not in ['full_name', '', '---']:
                            repositories.append(repo_name)
            
            return repositories if repositories else ["Nenhum repositório encontrado"]
                
        else:
            return ["Erro ao carregar repositórios"]
            
    except Exception as e:
        return ["Erro: " + str(e)]

@st.cache_data(ttl=600)  # Cache por 10 minutos
def analyze_all_repositories(_client, period_days=30):
    """Análise comparativa de todos os repositórios"""
    try:
        # Query simplificada e corrigida
        result = _client.call_tool_sync('query_custom_sql', {
            'query': '''
            SELECT 
                r.full_name as repositorio,
                COUNT(DISTINCT c.id) as total_commits,
                COUNT(DISTINCT pr.id) as total_prs,
                COUNT(DISTINCT CASE 
                    WHEN c.author_id IS NOT NULL THEN c.author_id 
                    WHEN pr.author_id IS NOT NULL THEN pr.author_id 
                END) as total_desenvolvedores
            FROM repositories r
            LEFT JOIN commits c ON r.id = c.repository_id 
            LEFT JOIN pull_requests pr ON r.id = pr.repository_id 
            GROUP BY r.full_name, r.id
            ORDER BY total_commits DESC
            '''
        })
        
        if result and result.get('isSuccess'):
            content = result.get('content', [{}])[0].get('text', '')
            return f'<div style="text-align: left !important; width: 100%;"><h1>📊 Análise Comparativa de Todos os Repositórios</h1></div>\n\n{content}\n\n**💡 Análise:** Esta tabela mostra a atividade geral de cada repositório no sistema, ordenada por número de commits.'
        else:
            return "Erro ao analisar todos os repositórios"
            
    except Exception as e:
        return f"Erro: {str(e)}"

@st.cache_data(ttl=600)
def get_repositories_summary(_client):
    """Resumo simples de todos os repositórios"""
    try:
        # Query super simples para estatísticas básicas
        result = _client.call_tool_sync('query_custom_sql', {
            'query': '''
            SELECT 
                r.full_name as repositorio,
                r.description as descricao,
                r.created_at as criado_em
            FROM repositories r
            ORDER BY r.full_name
            '''
        })
        
        if result and result.get('isSuccess'):
            content = result.get('content', [{}])[0].get('text', '')
            return f'<div style="text-align: left !important; width: 100%;"><h1>📦 Repositórios no Sistema</h1></div>\n\n{content}\n\n**Total:** {len(content.split("|")) // 4} repositórios cadastrados.'
        else:
            return "Erro ao buscar repositórios"
            
    except Exception as e:
        return f"Erro: {str(e)}"

def main():
    st.title("🚀 GitHub Analytics Dashboard")
    st.markdown("### Análise de dados do GitHub com consultas em linguagem natural")
    
    # CSS personalizado para alinhar respostas à esquerda (versão funcional)
    st.markdown("""
    <style>
    /* Alinhamento específico para respostas - SEM quebrar controles */
    .stMarkdown {
        text-align: left !important;
    }
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        text-align: left !important;
    }
    
    .stMarkdown p {
        text-align: left !important;
    }
    
    .stMarkdown ul, .stMarkdown ol {
        text-align: left !important;
    }
    
    .stMarkdown table {
        text-align: left !important;
    }
    
    .stMarkdown table th, .stMarkdown table td {
        text-align: left !important;
    }
    
    div[data-testid="stMarkdownContainer"] {
        text-align: left !important;
    }
    
    .element-container {
        text-align: left !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Inicializa o cliente MCP
    client = get_mcp_client()

    # Sidebar para configurações
    with st.sidebar:
        st.header("⚙️ Configurações")
        
        # Lista dinâmica de repositórios
        repos_list = get_repositories_list(client)
        
        if repos_list and repos_list[0] not in ["Erro", "Nenhum repositório encontrado"]:
            st.success(f"📦 {len(repos_list)} repositórios disponíveis")
            repo_input = st.selectbox(
                "Repositório",
                repos_list,
                index=0 if "facebook/react" not in repos_list else repos_list.index("facebook/react")
            )
        else:
            st.error("❌ Não foi possível carregar repositórios")
            repo_input = "facebook/react"  # fallback
        
        days = st.slider("Período (dias)", 7, 90, 30)
    
    # Tabs principais
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Análise Geral", 
        "👨‍💻 Desenvolvedores", 
        "🔄 Pull Requests", 
        "⚖️ Comparações",
        "💬 Chat IA"
    ])
    
    with tab1:
        st.header("📊 Análise Geral do Repositório")
        
        if repo_input:
            if st.button("🔄 Analisar Repositório", key="analyze_repo"):
                with st.spinner("Analisando dados do repositório..."):
                    result = client.call_tool_sync(
                        "analyze_repository_activity",
                        {"repo_name": repo_input, "period_days": days}
                    )
                    
                    if result and result.get('isSuccess'):
                        content = result.get('content', [{}])[0].get('text', '')
                        st.markdown(content)
                    else:
                        st.error("Erro ao analisar repositório")
    
    with tab2:
        st.header("👨‍💻 Análise de Desenvolvedores")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📋 Listar Desenvolvedores", key="list_devs"):
                if repo_input:
                    with st.spinner("Buscando desenvolvedores..."):
                        result = client.call_tool_sync(
                            "query_developer_metrics",
                            {
                                "repo_name": repo_input,
                                "period_days": days,
                                "limit": 20
                            }
                        )
                        
                        if result and result.get('isSuccess'):
                            content = result.get('content', [{}])[0].get('text', '')
                            st.markdown(content)
                        else:
                            st.error("Erro ao buscar desenvolvedores")
                else:
                    st.warning("Selecione um repositório primeiro.")
        
        with col2:
            if repo_input:
                developers = get_developers_list(client, repo_input)
                if developers and developers[0] != "Nenhum desenvolvedor encontrado":
                    developer_selected = st.selectbox(
                        "Selecionar desenvolvedor", 
                        [""] + developers,
                        format_func=lambda x: "Escolha um desenvolvedor" if x == "" else x
                    )
                    
                    if developer_selected and st.button("🔍 Analisar Desenvolvedor", key="analyze_dev"):
                        with st.spinner(f"Analisando {developer_selected}..."):
                            result = client.call_tool_sync(
                                "query_developer_metrics",
                                {
                                    "repo_name": repo_input,
                                    "developer_login": developer_selected,
                                    "period_days": days
                                }
                            )
                            
                            if result and result.get('isSuccess'):
                                content = result.get('content', [{}])[0].get('text', '')
                                st.markdown(content)
                            else:
                                st.error(f"Erro ao analisar {developer_selected}")
                else:
                    st.info("Carregando lista de desenvolvedores...")
            else:
                st.warning("Selecione um repositório primeiro.")
    
    with tab3:
        st.header("🔄 Análise de Pull Requests")
        
        col1, col2 = st.columns(2)
        
        with col1:
            pr_state = st.selectbox("Status dos PRs", ["all", "open", "closed", "merged"], index=0)
        
        if st.button("📊 Analisar Pull Requests", key="analyze_prs"):
            if repo_input:
                with st.spinner("Analisando pull requests..."):
                    result = client.call_tool_sync(
                        "get_pull_request_insights",
                        {
                            "repo_name": repo_input,
                            "state": pr_state,
                            "period_days": days
                        }
                    )
                    
                    if result and result.get('isSuccess'):
                        content = result.get('content', [{}])[0].get('text', '')
                        st.markdown(content)
                    else:
                        st.error("Erro ao analisar pull requests")
            else:
                st.warning("Selecione um repositório primeiro.")
    
    with tab4:
        st.header("📈 Comparações entre Desenvolvedores")
        
        if repo_input:
            developers = get_developers_list(client, repo_input)
            if developers and developers[0] != "Nenhum desenvolvedor encontrado":
                col1, col2 = st.columns(2)
                
                with col1:
                    dev1 = st.selectbox(
                        "Desenvolvedor 1", 
                        [""] + developers,
                        format_func=lambda x: "Escolha o primeiro desenvolvedor" if x == "" else x,
                        key="dev1_select"
                    )
                
                with col2:
                    dev2 = st.selectbox(
                        "Desenvolvedor 2", 
                        [""] + developers,
                        format_func=lambda x: "Escolha o segundo desenvolvedor" if x == "" else x,
                        key="dev2_select"
                    )
                
                if st.button("⚖️ Comparar Desenvolvedores", key="compare_devs"):
                    if dev1 and dev2 and dev1 != dev2:
                        with st.spinner(f"Comparando {dev1} vs {dev2}..."):
                            result = client.call_tool_sync(
                                "compare_developers",
                                {
                                    "repo_name": repo_input,
                                    "developer_logins": [dev1, dev2],
                                    "period_days": days
                                }
                            )
                            
                            if result and result.get('isSuccess'):
                                content = result.get('content', [{}])[0].get('text', '')
                                # Força alinhamento à esquerda para comparações
                                st.markdown('<div style="text-align: left !important;">' + content + '</div>', unsafe_allow_html=True)
                            else:
                                st.error("Erro ao comparar desenvolvedores") 
                    elif dev1 == dev2:
                        st.warning("Selecione dois desenvolvedores diferentes.")
                    else:
                        st.warning("Selecione ambos os desenvolvedores.")
            else:
                st.info("Carregando lista de desenvolvedores...")
        else:
            st.warning("Selecione um repositório primeiro.")
    
    with tab5:
        st.header("💬 Chat com IA - Perguntas em Linguagem Natural")
        st.markdown("Faça perguntas sobre os dados do repositório em linguagem natural!")
        
        # Exemplos de perguntas
        with st.expander("💡 Exemplos de Perguntas"):
            st.markdown("""
            **Sobre Desenvolvedores:**
            - "Quais são os desenvolvedores mais ativos?"
            - "Mostre as métricas do desenvolvedor sebmarkbage"
            - "Compare gaearon e sebmarkbage"
            
            **Sobre Repositório:**
            - "Como está a atividade do repositório nos últimos 30 dias?"
            - "Quantos commits foram feitos este mês?"
            
            **Sobre Pull Requests:**
            - "Quais são os insights dos pull requests?"
            - "Mostre PRs abertos vs fechados"
            
            **Consultas Personalizadas:**
            - "Liste todos os repositórios"
            - "Mostre estatísticas gerais"
            - "Compare todos os repositórios"
            
            **Análise Multi-Repositório:**
            - "Qual repositório tem mais atividade?"
            - "Compare a atividade entre todos os projetos"
            """)
        
        # Seleção de escopo da análise
        scope = st.radio(
            "📋 Escopo da Análise:",
            ["🎯 Repositório Atual", "🌍 Todos os Repositórios"],
            horizontal=True
        )
        
        # Interface de chat
        if scope == "🎯 Repositório Atual" and repo_input:
            st.info(f"🎯 **Analisando:** {repo_input}")
        elif scope == "🌍 Todos os Repositórios":
            st.info("🌍 **Analisando:** Todos os repositórios do sistema")
        else:
            st.warning("⚠️ Selecione um repositório na sidebar primeiro!")
            
        if (scope == "🎯 Repositório Atual" and repo_input) or scope == "🌍 Todos os Repositórios":
            st.info(f"🎯 **Repositório Selecionado:** {repo_input}")
            
            # Campo de pergunta
            user_question = st.text_area(
                "Sua pergunta:",
                placeholder="Ex: Quais são os desenvolvedores mais ativos nos últimos 30 dias?",
                height=100,
                key="chat_input"
            )
            
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                if st.button("🚀 Perguntar", key="ask_question"):
                    if user_question.strip():
                        with st.spinner("🤖 Analisando sua pergunta..."):
                            # Analisa a pergunta e escolhe a ferramenta apropriada
                            question_lower = user_question.lower()
                            
                            # Verifica se é pergunta sobre todos os repositórios
                            if scope == "🌍 Todos os Repositórios" or any(word in question_lower for word in ["todos", "all", "compare repositórios", "qual repositório"]):
                                # Análise de todos os repositórios
                                try:
                                    result_text = analyze_all_repositories(client, days)
                                    # Verifica se houve erro na query complexa
                                    if "Erro:" in result_text or "não é permitido" in result_text:
                                        # Fallback para query simples
                                        result_text = get_repositories_summary(client)
                                except:
                                    # Fallback em caso de qualquer erro
                                    result_text = get_repositories_summary(client)
                                
                                st.markdown("### 🤖 Resposta da IA:")
                                st.markdown(f"**Pergunta:** {user_question}")
                                st.markdown("**Resposta:**")
                                # Força alinhamento à esquerda para comparações de repositórios
                                st.markdown('<div style="text-align: left !important; width: 100%;">' + result_text + '</div>', unsafe_allow_html=True)
                                result = {"success": True}  # Para controle de fluxo
                            
                            # Determina qual ferramenta usar baseado na pergunta (repositório específico)
                            elif any(word in question_lower for word in ["desenvolvedor", "developer", "dev", "programador", "autor"]):
                                if any(word in question_lower for word in ["comparar", "compare", "vs", "versus"]):
                                    # Pergunta sobre comparação - solicita nomes
                                    st.warning("💡 Para comparar desenvolvedores, use a aba 'Comparações' ou especifique os nomes na pergunta.")
                                    result = None
                                else:
                                    # Pergunta sobre desenvolvedores
                                    result = client.call_tool_sync(
                                        "query_developer_metrics",
                                        {
                                            "repo_name": repo_input if scope == "🎯 Repositório Atual" else "facebook/react",
                                            "period_days": days,
                                            "limit": 10
                                        }
                                    )
                            
                            elif any(word in question_lower for word in ["pull request", "pr", "merge", "review"]):
                                # Pergunta sobre pull requests
                                current_repo = repo_input if scope == "🎯 Repositório Atual" else "facebook/react"
                                result = client.call_tool_sync(
                                    "get_pull_request_insights",
                                    {
                                        "repo_name": current_repo,
                                        "period_days": days,
                                        "state": "all"
                                    }
                                )
                            
                            elif any(word in question_lower for word in ["atividade", "activity", "repositório", "repo", "geral", "overview"]):
                                # Pergunta sobre atividade do repositório
                                current_repo = repo_input if scope == "🎯 Repositório Atual" else "facebook/react"
                                result = client.call_tool_sync(
                                    "analyze_repository_activity",
                                    {
                                        "repo_name": current_repo,
                                        "period_days": days
                                    }
                                )
                            
                            else:
                                # Pergunta genérica - usa atividade do repositório como padrão
                                current_repo = repo_input if scope == "🎯 Repositório Atual" else "facebook/react"
                                result = client.call_tool_sync(
                                    "analyze_repository_activity",
                                    {
                                        "repo_name": current_repo,
                                        "period_days": days
                                    }
                                )
                            
                            # Exibe a resposta (apenas se não foi análise de todos os repositórios)
                            if result and result.get('isSuccess') and not result.get('success'):
                                content = result.get('content', [{}])[0].get('text', '')
                                
                                st.markdown('<div style="text-align: left !important; width: 100%;"><h3>🤖 Resposta da IA:</h3></div>', unsafe_allow_html=True)
                                st.markdown(f'<div style="text-align: left !important; width: 100%;"><strong>Pergunta:</strong> {user_question}</div>', unsafe_allow_html=True)
                                st.markdown('<div style="text-align: left !important; width: 100%;"><strong>Resposta:</strong></div>', unsafe_allow_html=True)
                                st.markdown('<div style="text-align: left !important; width: 100%;">' + content + '</div>', unsafe_allow_html=True)
                            elif result and not result.get('success') and not result.get('isSuccess'):
                                st.error("❌ Desculpe, não consegui processar sua pergunta. Tente reformular ou use as outras abas.")
                    else:
                        st.warning("Por favor, digite sua pergunta.")
            
            with col2:
                # Botões de perguntas rápidas
                st.write("**Perguntas Rápidas:**")
                
                if scope == "🌍 Todos os Repositórios":
                    if st.button("🌍 Comparar Repositórios", key="quick_all_repos"):
                        with st.spinner("Analisando todos os repositórios..."):
                            try:
                                result_text = analyze_all_repositories(client, days)
                                if "Erro:" in result_text or "não é permitido" in result_text:
                                    result_text = get_repositories_summary(client)
                            except:
                                result_text = get_repositories_summary(client)
                            st.markdown('<div style="text-align: left !important;"><h3>🌍 Comparação entre Repositórios:</h3></div>', unsafe_allow_html=True)
                            st.markdown('<div style="text-align: left !important; width: 100%;">' + result_text + '</div>', unsafe_allow_html=True)
                else:
                    if st.button("👥 Top Desenvolvedores", key="quick_devs"):
                        with st.spinner("Buscando desenvolvedores..."):
                            result = client.call_tool_sync(
                                "query_developer_metrics",
                                {"repo_name": repo_input, "period_days": days, "limit": 5}
                            )
                            if result and result.get('isSuccess'):
                                content = result.get('content', [{}])[0].get('text', '')
                                st.markdown('<div style="text-align: left !important; width: 100%;"><h3>👥 Top 5 Desenvolvedores:</h3></div>', unsafe_allow_html=True)
                                st.markdown('<div style="text-align: left !important; width: 100%;">' + content + '</div>', unsafe_allow_html=True)
                
                if st.button("📊 Atividade Geral", key="quick_activity"):
                    with st.spinner("Analisando atividade..."):
                        if scope == "🌍 Todos os Repositórios":
                            try:
                                result_text = analyze_all_repositories(client, days)
                                if "Erro:" in result_text or "não é permitido" in result_text:
                                    result_text = get_repositories_summary(client)
                            except:
                                result_text = get_repositories_summary(client)
                            st.markdown('<div style="text-align: left !important; width: 100%;"><h3>📊 Atividade de Todos os Repositórios:</h3></div>', unsafe_allow_html=True)
                            st.markdown('<div style="text-align: left !important; width: 100%;">' + result_text + '</div>', unsafe_allow_html=True)
                        else:
                            result = client.call_tool_sync(
                                "analyze_repository_activity",
                                {"repo_name": repo_input, "period_days": days}
                            )
                            if result and result.get('isSuccess'):
                                content = result.get('content', [{}])[0].get('text', '')
                                st.markdown('<div style="text-align: left !important; width: 100%;"><h3>📊 Atividade do Repositório:</h3></div>', unsafe_allow_html=True)
                                st.markdown('<div style="text-align: left !important; width: 100%;">' + content + '</div>', unsafe_allow_html=True)
            
            with col3:
                if scope != "🌍 Todos os Repositórios" and st.button("🔄 Insights de PRs", key="quick_prs"):
                    with st.spinner("Analisando PRs..."):
                        result = client.call_tool_sync(
                            "get_pull_request_insights",
                            {"repo_name": repo_input, "period_days": days, "state": "all"}
                        )
                        if result and result.get('isSuccess'):
                            content = result.get('content', [{}])[0].get('text', '')
                            st.markdown('<div style="text-align: left !important; width: 100%;"><h3>🔄 Pull Requests:</h3></div>', unsafe_allow_html=True)
                            st.markdown('<div style="text-align: left !important; width: 100%;">' + content + '</div>', unsafe_allow_html=True)
        else:
            st.warning("⚠️ Selecione um repositório na sidebar para começar a fazer perguntas!")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    **GitHub Analytics Dashboard** - Análise inteligente de repositórios GitHub
    
    ✨ **Funcionalidades:**
    - 📊 Análise geral de repositórios
    - 👨‍💻 Métricas de desenvolvedores
    - 🔄 Insights de pull requests
    - ⚖️ Comparações entre desenvolvedores
    - 💬 Chat com IA em linguagem natural
    """)

if __name__ == "__main__":
    main()