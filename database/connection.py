"""
Camada de conexão com o PostgreSQL
"""

import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.pool import NullPool
import pandas as pd


@st.cache_resource(show_spinner=False)
def get_engine() -> Engine:
    """Cria o engine do SQLAlchemy para o Postgres do Supabase."""
    database_url = st.secrets["database"]["url"]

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
    """Executa um INSERT/UPDATE/DELETE isolado e retorna as linhas afetadas."""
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
