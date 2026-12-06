"""Queries da tabela `clientes`."""

from sqlalchemy import text
from database.connection import get_engine, run_query


def listar_clientes(termo_busca: str | None = None):
    if termo_busca:
        sql = """
            SELECT * FROM clientes
            WHERE nome ILIKE :termo OR telefone ILIKE :termo OR email ILIKE :termo
            ORDER BY nome
        """
        return run_query(sql, {"termo": f"%{termo_busca}%"})
    else:
        return run_query("SELECT * FROM clientes ORDER BY nome")


def buscar_cliente_por_id(cliente_id: int):
    df = run_query("SELECT * FROM clientes WHERE id = :id", {"id": cliente_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def criar_cliente(nome: str, telefone: str, email: str | None, endereco: str | None) -> int:
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(
            text(
                """
                INSERT INTO clientes (nome, telefone, email, endereco)
                VALUES (:nome, :telefone, :email, :endereco)
                RETURNING id
                """
            ),
            {"nome": nome, "telefone": telefone, "email": email, "endereco": endereco},
        )
        row = result.first()
    return row[0]


def atualizar_cliente(cliente_id: int, nome: str, telefone: str, email: str | None, endereco: str | None):
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                UPDATE clientes
                SET nome = :nome, telefone = :telefone, email = :email, endereco = :endereco
                WHERE id = :id
                """
            ),
            {
                "id": cliente_id,
                "nome": nome,
                "telefone": telefone,
                "email": email,
                "endereco": endereco,
            },
        )


def excluir_cliente(cliente_id: int):
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM clientes WHERE id = :id"), {"id": cliente_id})


def cliente_possui_movimentos(cliente_id: int) -> bool:
    """Verifica se o cliente já possui vendas ou encomendas (histórico)."""
    sql = """
        SELECT
            (SELECT COUNT(*) FROM vendas WHERE id_cliente = :id) +
            (SELECT COUNT(*) FROM encomendas WHERE id_cliente = :id) AS total
    """
    df = run_query(sql, {"id": cliente_id})
    return bool(df.iloc[0]["total"] > 0)
