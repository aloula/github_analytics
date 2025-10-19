# Configuração do Token GitHub

## Escopos Mínimos Necessários

Para o **GitHub Analytics** funcionar corretamente, você precisa criar um **Personal Access Token** com os seguintes escopos:

### ✅ Escopos Obrigatórios

**Para repositórios públicos:**
- `public_repo` - Acesso a repositórios públicos

**Para repositórios privados:**
- `repo` - Acesso completo a repositórios privados (inclui public_repo)

**Para informações de usuários:**
- `read:user` - Ler informações básicas do perfil de usuários

### 📋 Como Criar o Token

1. **Acesse:** [GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)](https://github.com/settings/tokens)

2. **Clique em:** "Generate new token (classic)"

3. **Configure:**
   - **Note:** `GitHub Analytics Token`
   - **Expiration:** Escolha um período apropriado
   - **Select scopes:** Marque os escopos necessários

4. **Escopos a selecionar:**
   ```
   ✅ repo (se precisar de repos privados)
   OU
   ✅ public_repo (apenas repos públicos)
   
   ✅ read:user
   ```

5. **Clique em:** "Generate token"

6. **Copie o token** (você só verá uma vez!)

### 🔒 Escopos por Caso de Uso

| Caso de Uso | Escopos Necessários |
|-------------|-------------------|
| **Apenas repos públicos** | `public_repo`, `read:user` |
| **Repos privados da sua org** | `repo`, `read:user` |
| **Análise completa** | `repo`, `read:user` |

### ⚠️ Importantes

- **Rate Limit:** Com token você tem 5.000 requests/hora (vs 60 sem token)
- **Segurança:** Nunca commite o token no git - use o arquivo `.env`
- **Permissões:** O token herda as permissões da sua conta GitHub
- **Renovação:** Configure expiração adequada para sua necessidade

### 🚀 Exemplo de Configuração

No arquivo `.env` (raiz do projeto):
```bash
GITHUB_TOKEN=ghp_1234567890abcdef1234567890abcdef12345678
DATABASE_URL=postgresql://user:pass@localhost:5432/github_analytics
LOG_LEVEL=INFO
```

### 🔍 Verificação

Teste se o token está funcionando:
```bash
python -m github_analytics status
```

Deve mostrar:
```
✓ GitHub API: Conectado
Rate limit: 4999/5000
```