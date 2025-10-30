# Histórico de Conversas - Chainlit

## ✅ Implementação Completa

O histórico de conversas foi implementado com sucesso no Chainlit! Esta funcionalidade permite que os usuários:

- 📚 **Vejam todas as conversas anteriores** na barra lateral esquerda
- 🔄 **Retomem conversas** clicando em qualquer conversa do histórico
- ✏️ **Renomeiem conversas** para melhor organização
- 🗑️ **Deletem conversas** que não precisam mais
- 🔍 **Busquem conversas** usando a barra de pesquisa
- 📅 **Conversas agrupadas por tempo** (Hoje, Ontem, Últimos 7 dias, Últimos 30 dias)

## 🚀 Como Usar

### 1. Iniciar o Servidor

```bash
cd backend
.venv/bin/chainlit run app.py -w
```

O servidor estará disponível em: **http://localhost:8000**

### 2. Fazer Login

Quando você acessar o aplicativo, verá uma tela de login.

**Para este exemplo de demonstração:**
- Qualquer **username** e **password** são aceitos
- Em produção, você deve implementar verificação real de credenciais

### 3. Usar o Histórico

#### Criar Conversas
1. Envie mensagens no chat
2. Cada sessão de chat cria automaticamente uma nova conversa
3. A conversa é salva automaticamente no banco de dados SQLite

#### Visualizar Histórico
1. Clique no ícone **☰** (menu hambúrguer) no canto superior esquerdo
2. A barra lateral mostrará todas as suas conversas organizadas por tempo

#### Retomar uma Conversa
1. Na barra lateral, clique em qualquer conversa anterior
2. O chat carregará todo o histórico dessa conversa
3. Você pode continuar conversando de onde parou

#### Renomear uma Conversa
1. Na barra lateral, passe o mouse sobre uma conversa
2. Clique no ícone **⋮** (três pontos)
3. Selecione "Renomear"
4. Digite o novo nome e confirme

#### Deletar uma Conversa
1. Na barra lateral, passe o mouse sobre uma conversa
2. Clique no ícone **⋮** (três pontos)
3. Selecione "Deletar"
4. Confirme a exclusão

#### Buscar Conversas
1. Na barra lateral, use a barra de pesquisa no topo
2. Digite palavras-chave para filtrar conversas
3. As conversas serão filtradas em tempo real

## 🏗️ Arquitetura Implementada

### Backend (`app.py`)

```python
# 1. Database Configuration
DATABASE_URL = "sqlite+aiosqlite:///./chainlit.db"
cl.data_layer = SQLAlchemyDataLayer(conninfo=DATABASE_URL, storage_provider=None)

# 2. Authentication
@cl.password_auth_callback
async def auth_callback(username: str, password: str):
    # Simples auth para demonstração
    return cl.User(identifier=username, metadata={"role": "user"})

# 3. Conversation Start
@cl.on_chat_start
async def start():
    # Mensagem de boas-vindas explicando as funcionalidades

# 4. Message Handler
@cl.on_message
async def main(message: cl.Message):
    # Processa mensagens (automaticamente salvas no banco)

# 5. Resume Handler
@cl.on_chat_resume
async def on_chat_resume(thread: ThreadDict):
    # Executado quando usuário retoma uma conversa anterior
```

### Banco de Dados

O sistema usa **SQLite** com o driver **aiosqlite** para persistência assíncrona:

```
chainlit.db (criado automaticamente)
├── users          # Usuários do sistema
├── threads        # Conversas/threads
├── steps          # Mensagens dentro das conversas
└── feedbacks      # Feedback dos usuários
```

### Frontend (Já Implementado)

O Chainlit já possui todos os componentes de UI necessários:

- **ThreadHistory.tsx** - Lista de conversas com scroll infinito
- **ThreadList.tsx** - Renderização agrupada por tempo
- **Search.tsx** - Busca de conversas
- **ThreadOptions.tsx** - Menu de ações (renomear, deletar, compartilhar)

## 🔐 Autenticação

### Desenvolvimento (Atual)

O exemplo aceita qualquer username/password para demonstração:

```python
@cl.password_auth_callback
async def auth_callback(username: str, password: str):
    if username and password:
        return cl.User(identifier=username, metadata={"role": "user"})
    return None
```

### Produção (Recomendado)

Para produção, implemente verificação real:

```python
@cl.password_auth_callback
async def auth_callback(username: str, password: str):
    # Verificar contra banco de dados real
    user = await verify_user_credentials(username, password)
    if user:
        return cl.User(
            identifier=user.email,
            metadata={"role": user.role, "name": user.name}
        )
    return None
```

## 📊 Recursos Avançados

### 1. Metadata de Threads

Você pode adicionar metadata customizado às conversas:

```python
@cl.on_chat_start
async def start():
    cl.user_session.set("thread_metadata", {
        "category": "support",
        "priority": "high",
        "tags": ["billing", "technical"]
    })
```

### 2. Conversas Compartilhadas

Para habilitar compartilhamento de conversas, configure no `config.toml`:

```toml
[features]
allow_thread_sharing = true
```

E implemente o callback:

```python
@cl.on_shared_thread_view
async def on_shared_thread_view(thread: ThreadDict):
    # Lógica para visualização de threads compartilhadas
    pass
```

### 3. Busca Avançada

A busca funciona automaticamente no nome das conversas. Para busca por conteúdo:

```python
# Implementar endpoint customizado
@app.get("/api/search")
async def search_messages(query: str):
    # Buscar nas mensagens usando data_layer
    pass
```

## 🗂️ Estrutura de Arquivos

```
backend/
├── app.py                          # Aplicativo com histórico habilitado
├── .env                            # Variáveis de ambiente (JWT secret)
├── chainlit.db                     # Banco SQLite (criado automaticamente)
├── .chainlit-app/
│   └── config.toml                 # Configuração personalizada
└── CONVERSATION_HISTORY_README.md  # Este arquivo
```

## 🐛 Troubleshooting

### Erro: "You must provide a JWT secret"

**Solução:** Execute `chainlit create-secret` e adicione ao `.env`:

```bash
.venv/bin/chainlit create-secret
# Copie a chave gerada para .env
```

### Erro: "The asyncio extension requires an async driver"

**Solução:** Use o prefixo correto no DATABASE_URL:

```python
DATABASE_URL = "sqlite+aiosqlite:///./chainlit.db"  # ✅ Correto
DATABASE_URL = "sqlite:///./chainlit.db"             # ❌ Errado
```

### Histórico não aparece na UI

**Verificações:**

1. Certifique-se de estar autenticado
2. Verifique se `cl.data_layer` está configurado
3. Confirme que o banco de dados foi criado (`chainlit.db`)
4. Envie pelo menos uma mensagem para criar uma conversa

### Banco de dados corrompido

**Solução:** Delete e recrie o banco:

```bash
rm chainlit.db
# O banco será recriado automaticamente no próximo start
```

## 🔄 Migração de Dados

Para migrar de outro sistema para o Chainlit:

```python
from chainlit.data.sql_alchemy import SQLAlchemyDataLayer

# Conectar ao data layer
data_layer = SQLAlchemyDataLayer(conninfo=DATABASE_URL)

# Criar thread
thread = await data_layer.create_thread({
    "name": "Conversa Importada",
    "userId": "user123",
    "createdAt": "2024-01-01T00:00:00Z",
    "metadata": {}
})

# Criar steps/mensagens
await data_layer.create_step({
    "threadId": thread["id"],
    "type": "user_message",
    "output": "Olá!",
    "createdAt": "2024-01-01T00:01:00Z"
})
```

## 📈 Próximos Passos

Para expandir a funcionalidade de histórico:

1. **Analytics**: Adicione métricas de uso das conversas
2. **Export**: Permita exportar conversas em PDF/JSON
3. **Search**: Implemente busca full-text no conteúdo
4. **Tags**: Sistema de tags/categorias para conversas
5. **Favorites**: Marcar conversas como favoritas
6. **Archive**: Arquivar conversas antigas

## 💡 Exemplos de Uso

### Chatbot de Suporte

```python
@cl.on_chat_start
async def start():
    await cl.Message(
        content="Olá! Como posso ajudar você hoje?"
    ).send()

@cl.on_message
async def main(message: cl.Message):
    # Processar com IA
    response = await process_with_ai(message.content)
    await cl.Message(content=response).send()

@cl.on_chat_resume
async def on_resume(thread: ThreadDict):
    context = f"Retomando conversa: {thread.get('name')}"
    await cl.Message(content=context).send()
```

### Assistente com Memória

```python
@cl.on_chat_resume
async def on_resume(thread: ThreadDict):
    # Carregar contexto anterior
    steps = thread.get("steps", [])
    context = "\n".join([
        f"{step['name']}: {step['output']}"
        for step in steps
        if "message" in step["type"]
    ])

    cl.user_session.set("conversation_context", context)
    await cl.Message(
        content=f"Bem-vindo de volta! Lembr
o de nossa última conversa sobre {summarize(context)}"
    ).send()
```

## 🎉 Conclusão

O histórico de conversas está totalmente funcional! Acesse http://localhost:8000, faça login com qualquer credencial, e experimente todas as funcionalidades.

Para mais informações, consulte a [documentação oficial do Chainlit](https://docs.chainlit.io).
