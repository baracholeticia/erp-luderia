"""Queries das tabelas `vendas` e `itens_venda`."""

from sqlalchemy.engine import Connection
from sqlalchemy import text
from database.connection import get_engine, run_query


def inserir_venda(
    conn: Connection,
    id_cliente: int | None,
    id_usuario: int,
    valor_total: float,
    forma_pagamento: str,
    status: str = "CONCLUIDA",
) -> int:
    result = conn.execute(
        text(
            """
            INSERT INTO vendas (id_cliente, id_usuario, valor_total, forma_pagamento, status)
            VALUES (:id_cliente, :id_usuario, :valor_total, :forma_pagamento, :status)
            RETURNING id
            """
        ),
        {
            "id_cliente": id_cliente,
            "id_usuario": id_usuario,
            "valor_total": valor_total,
            "forma_pagamento": forma_pagamento,
            "status": status,
        },
    )
    return result.first()[0]


def inserir_item_venda(
    conn: Connection, id_venda: int, id_produto: int, quantidade: int, preco_unitario: float, subtotal: float
):
    conn.execute(
        text(
            """
            INSERT INTO itens_venda (id_venda, id_produto, quantidade, preco_unitario, subtotal)
            VALUES (:id_venda, :id_produto, :quantidade, :preco_unitario, :subtotal)
            """
        ),
        {
            "id_venda": id_venda,
            "id_produto": id_produto,
            "quantidade": quantidade,
            "preco_unitario": preco_unitario,
            "subtotal": subtotal,
        },
    )


def atualizar_status_venda(conn: Connection, id_venda: int, status: str):
    conn.execute(text("UPDATE vendas SET status = :status WHERE id = :id"), {"status": status, "id": id_venda})


def listar_vendas(termo_busca: str | None = None, limite: int = 300):
    condicoes = []
    params: dict = {"limite": limite}

    if termo_busca:
        condicoes.append("COALESCE(cli.nome, 'Venda balcão') ILIKE :termo")
        params["termo"] = f"%{termo_busca}%"

    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)
    else:
        where_sql = ""

    sql = f"""
        SELECT
            v.id, v.data_venda, v.valor_total, v.forma_pagamento, v.status,
            cli.nome AS cliente, u.nome AS usuario
        FROM vendas v
        LEFT JOIN clientes cli ON cli.id = v.id_cliente
        JOIN usuarios u ON u.id = v.id_usuario
        {where_sql}
        ORDER BY v.data_venda DESC, v.id DESC
        LIMIT :limite
    """
    return run_query(sql, params)


def buscar_venda_por_id(venda_id: int):
    sql = """
        SELECT
            v.id, v.data_venda, v.valor_total, v.forma_pagamento, v.status,
            v.id_cliente, cli.nome AS cliente, u.nome AS usuario
        FROM vendas v
        LEFT JOIN clientes cli ON cli.id = v.id_cliente
        JOIN usuarios u ON u.id = v.id_usuario
        WHERE v.id = :id
    """
    df = run_query(sql, {"id": venda_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def listar_itens_venda(venda_id: int):
    sql = """
        SELECT iv.id, iv.quantidade, iv.preco_unitario, iv.subtotal,
               p.id AS id_produto, p.nome AS produto, p.tipo AS tipo_produto
        FROM itens_venda iv
        JOIN produtos p ON p.id = iv.id_produto
        WHERE iv.id_venda = :id
        ORDER BY iv.id
    """
    return run_query(sql, {"id": venda_id})
