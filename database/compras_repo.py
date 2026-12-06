"""Queries das tabelas `compras` e `itens_compra`."""

from sqlalchemy.engine import Connection
from sqlalchemy import text
from database.connection import get_engine, run_query


def inserir_compra(conn: Connection, id_fornecedor: int, id_usuario: int, valor_total: float, status: str) -> int:
    """Insere o cabeçalho da compra. Recebe uma `Connection` já aberta (dentro
    de uma transação) para que compra, itens, estoque e financeiro sejam
    gravados de forma atômica. Ver `services/compra_service.py`."""
    result = conn.execute(
        text(
            """
            INSERT INTO compras (id_fornecedor, id_usuario, valor_total, status)
            VALUES (:id_fornecedor, :id_usuario, :valor_total, :status)
            RETURNING id
            """
        ),
        {
            "id_fornecedor": id_fornecedor,
            "id_usuario": id_usuario,
            "valor_total": valor_total,
            "status": status,
        },
    )
    return result.first()[0]


def inserir_item_compra(conn: Connection, id_compra: int, id_produto: int, quantidade: int, preco_unitario: float):
    conn.execute(
        text(
            """
            INSERT INTO itens_compra (id_compra, id_produto, quantidade, preco_unitario)
            VALUES (:id_compra, :id_produto, :quantidade, :preco_unitario)
            """
        ),
        {
            "id_compra": id_compra,
            "id_produto": id_produto,
            "quantidade": quantidade,
            "preco_unitario": preco_unitario,
        },
    )


def listar_compras(termo_busca: str | None = None, limite: int = 300):
    condicoes = []
    params: dict = {"limite": limite}

    if termo_busca:
        condicoes.append("f.nome ILIKE :termo")
        params["termo"] = f"%{termo_busca}%"

    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)
    else:
        where_sql = ""

    sql = f"""
        SELECT
            c.id, c.data_compra, c.valor_total, c.status,
            f.nome AS fornecedor, u.nome AS usuario
        FROM compras c
        JOIN fornecedores f ON f.id = c.id_fornecedor
        JOIN usuarios u ON u.id = c.id_usuario
        {where_sql}
        ORDER BY c.data_compra DESC, c.id DESC
        LIMIT :limite
    """
    return run_query(sql, params)


def buscar_compra_por_id(compra_id: int):
    sql = """
        SELECT
            c.id, c.data_compra, c.valor_total, c.status,
            c.id_fornecedor, f.nome AS fornecedor, u.nome AS usuario
        FROM compras c
        JOIN fornecedores f ON f.id = c.id_fornecedor
        JOIN usuarios u ON u.id = c.id_usuario
        WHERE c.id = :id
    """
    df = run_query(sql, {"id": compra_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def listar_itens_compra(compra_id: int):
    sql = """
        SELECT ic.id, ic.quantidade, ic.preco_unitario,
               (ic.quantidade * ic.preco_unitario) AS subtotal,
               p.nome AS produto, p.tipo AS tipo_produto
        FROM itens_compra ic
        JOIN produtos p ON p.id = ic.id_produto
        WHERE ic.id_compra = :id
        ORDER BY ic.id
    """
    return run_query(sql, {"id": compra_id})
