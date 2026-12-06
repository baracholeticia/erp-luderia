"""
Camada de conexão com o PostgreSQL (Supabase).

A URL de conexão vem de `st.secrets["database"]["url"]`, exatamente como
configurado em `.streamlit/secrets.toml`. Nenhuma outra forma de conexão
é usada, para preservar a configuração já existente do projeto.
"""

import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool
import pandas as pd


@st.cache_resource(show_spinner=False)
def get_engine() -> Engine:
    """Cria (uma única vez por sessão de servidor) o engine do SQLAlchemy
    apontando para o PostgreSQL do Supabase, usando a URL definida em secrets.
    """
    database_url = st.secrets["database"]["url"]

    # NullPool: cada execução abre e fecha sua própria conexão. Isso evita
    # problemas de conexões "penduradas" no pooler do Supabase quando o
    # Streamlit Cloud reinicia processos ou mantém várias sessões ativas.
    engine = create_engine(database_url, poolclass=NullPool, pool_pre_ping=True)
    return engine


def run_query(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Executa um SELECT e retorna o resultado como DataFrame."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        rows = result.fetchall()
        columns = result.keys()
    return pd.DataFrame(rows, columns=columns)


def run_scalar(sql: str, params: dict | None = None):
    """Executa um SELECT e retorna um único valor escalar (ou None)."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        row = result.first()
    if row is None:
        return None
    return row[0]


def run_execute(sql: str, params: dict | None = None) -> int:
    """Executa um comando de escrita simples (INSERT/UPDATE/DELETE) fora de
    uma transação maior e retorna o número de linhas afetadas.
    Usado apenas para operações que não exigem atomicidade com outra tabela.
    """
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(text(sql), params or {})
        return result.rowcount


def run_insert_returning_id(sql: str, params: dict | None = None):
    """Executa um INSERT ... RETURNING id e devolve o id gerado."""
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(text(sql), params or {})
        row = result.first()
    return row[0] if row else None
