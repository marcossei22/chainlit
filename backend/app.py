"""
Chainlit app with conversation history enabled.

This example demonstrates:
- SQLite database for persistent storage
- User authentication
- Thread/conversation history
- Message persistence
"""

import os
from typing import Optional

import chainlit as cl
from chainlit.data.sql_alchemy import SQLAlchemyDataLayer
from chainlit.data.storage_clients.base import BaseStorageClient
from chainlit.types import ThreadDict


# Configure SQLite database for conversation storage
storage_client: Optional[BaseStorageClient] = None

# Use SQLite database (creates a file in the current directory)
# Using aiosqlite for async SQLAlchemy support
DATABASE_URL = "sqlite+aiosqlite:///./chainlit.db"

# Initialize the data layer with SQLAlchemy
cl.data_layer = SQLAlchemyDataLayer(
    conninfo=DATABASE_URL,
    storage_provider=storage_client,
)


@cl.password_auth_callback
async def auth_callback(username: str, password: str):
    """
    Simple authentication callback.
    In production, you should verify against a real user database.
    """
    # For demonstration purposes, accept any username/password
    # In production, verify credentials against your user database
    if username and password:
        return cl.User(
            identifier=username,
            metadata={"role": "user", "provider": "credentials"}
        )
    else:
        return None


@cl.on_chat_start
async def start():
    """
    Called when a new chat session starts.
    """
    user = cl.user_session.get("user")

    await cl.Message(
        content=f"Olá, **{user.identifier}**! 👋\n\n"
                "Bem-vindo ao Chainlit com histórico de conversas habilitado!\n\n"
                "Suas conversas serão automaticamente salvas e você pode:\n"
                "- ✅ Ver o histórico de conversas na barra lateral esquerda\n"
                "- ✅ Retomar conversas anteriores\n"
                "- ✅ Renomear conversas\n"
                "- ✅ Deletar conversas\n\n"
                "Experimente enviar algumas mensagens e depois abra a barra lateral "
                "para ver seu histórico!"
    ).send()


@cl.on_message
async def main(message: cl.Message):
    """
    Called every time a user sends a message.
    """
    # Simulate some processing
    await cl.sleep(1)

    # Echo the message back with some context
    response = f"Você disse: **{message.content}**\n\n"
    response += "Esta mensagem foi salva no histórico de conversas. "
    response += "Você pode ver todas as suas conversas na barra lateral! 📚"

    await cl.Message(content=response).send()


@cl.on_chat_resume
async def on_chat_resume(thread: ThreadDict):
    """
    Called when a user resumes a previous conversation.
    """
    user = cl.user_session.get("user")
    thread_name = thread.get("name", "Conversa sem título")

    await cl.Message(
        content=f"Bem-vindo de volta, **{user.identifier}**! 🔄\n\n"
                f"Você retomou a conversa: **{thread_name}**\n\n"
                f"Esta conversa tem **{len(thread.get('steps', []))}** mensagens no histórico."
    ).send()
