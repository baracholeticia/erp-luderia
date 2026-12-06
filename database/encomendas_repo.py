"""Queries das tabelas `encomendas` e `itens_encomenda`."""

from sqlalchemy.engine import Connection
from sqlalchemy import text
from database.connection import get_engine, run_query


def inserir_encomenda(
    conn: Connection,
    id_cliente: int,
    id_usuario: int,
    descricao_arranjo: str,
    mensagem_cartao: str | None,
    tipo_entrega: str,
    endereco_entrega: str | None,
    data_entrega,
    taxa_montagem: float,
    taxa_entrega: float,
    valor_total: float,
    status: str = "AGENDADA",
) -> int:
    result = conn.execute(
        text(
            """
            INSERT INTO encomendas
                (id_cliente, id_usuario, descricao_arranjo, mensagem_cartao, tipo_entrega,
                 endereco_entrega, data_entrega, taxa_montagem, taxa_entrega, valor_total, status)
            VALUES
                (:id_cliente, :id_usuario, :descricao_arranjo, :mensagem_cartao, :tipo_entrega,
                 :endereco_entrega, :data_entrega, :taxa_montagem, :taxa_entrega, :valor_total, :status)
            RETURNING id
            """
        ),
        {
            "id_cliente": id_cliente,
            "id_usuario": id_usuario,
            "descricao_arranjo": descricao_arranjo,
            "mensagem_cartao": mensagem_cartao,
            "tipo_entrega": tipo_entrega,
            "endereco_entrega": endereco_entrega,
            "data_entrega": data_entrega,
            "taxa_montagem": taxa_montagem,
            "taxa_entrega": taxa_entrega,
            "valor_total": valor_total,
            "status": status,
        },
    )
    return result.first()[0]


def inserir_item_encomenda(
    conn: Connection, id_encomenda: int, id_produto: int, quantidade: int, preco_unitario: float, subtotal: float
):
    conn.execute(
        text(
            """
            INSERT INTO itens_encomenda (id_encomenda, id_produto, quantidade, preco_unitario, subtotal)
            VALUES (:id_encomenda, :id_produto, :quantidade, :preco_unitario, :subtotal)
            """
        ),
        {
            "id_encomenda": id_encomenda,
            "id_produto": id_produto,
            "quantidade": quantidade,
            "preco_unitario": preco_unitario,
            "subtotal": subtotal,
        },
    )


def atualizar_status_encomenda(conn: Connection, id_encomenda: int, status: str):
    conn.execute(
        text("UPDATE encomendas SET status = :status WHERE id = :id"), {"status": status, "id": id_encomenda}
    )


def listar_encomendas(termo_busca: str | None = None, status: str | None = None, limite: int = 300):
    condicoes = []
    params: dict = {"limite": limite}

    if termo_busca:
        condicoes.append("cli.nome ILIKE :termo")
        params["termo"] = f"%{termo_busca}%"

    if status:
        condicoes.append("e.status = :status")
        params["status"] = status

    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)
    else:
        where_sql = ""

    sql = f"""
        SELECT
            e.id, e.data_pedido, e.data_entrega, e.descricao_arranjo, e.tipo_entrega,
            e.endereco_entrega, e.taxa_montagem, e.taxa_entrega, e.valor_total, e.status,
            cli.id AS id_cliente, cli.nome AS cliente, u.nome AS usuario
        FROM encomendas e
        JOIN clientes cli ON cli.id = e.id_cliente
        JOIN usuarios u ON u.id = e.id_usuario
        {where_sql}
        ORDER BY e.data_entrega ASC, e.id DESC
        LIMIT :limite
    """
    return run_query(sql, params)


def buscar_encomenda_por_id(encomenda_id: int):
    sql = """
        SELECT
            e.id, e.data_pedido, e.data_entrega, e.descricao_arranjo, e.mensagem_cartao, e.tipo_entrega,
            e.endereco_entrega, e.taxa_montagem, e.taxa_entrega, e.valor_total, e.status,
            cli.id AS id_cliente, cli.nome AS cliente, cli.endereco AS cliente_endereco, u.nome AS usuario
        FROM encomendas e
        JOIN clientes cli ON cli.id = e.id_cliente
        JOIN usuarios u ON u.id = e.id_usuario
        WHERE e.id = :id
    """
    df = run_query(sql, {"id": encomenda_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def listar_itens_encomenda(encomenda_id: int):
    sql = """
        SELECT ie.id, ie.quantidade, ie.preco_unitario, ie.subtotal,
               p.id AS id_produto, p.nome AS produto, p.tipo AS tipo_produto
        FROM itens_encomenda ie
        JOIN produtos p ON p.id = ie.id_produto
        WHERE ie.id_encomenda = :id
        ORDER BY ie.id
    """
    return run_query(sql, {"id": encomenda_id})


def listar_encomendas_hoje():
    """Lista as encomendas com entrega prevista para hoje (não canceladas)
    — usado na seção "Encomendas previstas para hoje" da Visão Geral."""
    sql = """
        SELECT
            e.id, e.data_entrega, e.tipo_entrega, e.status,
            cli.nome AS cliente
        FROM encomendas e
        JOIN clientes cli ON cli.id = e.id_cliente
        WHERE e.data_entrega::date = CURRENT_DATE AND e.status <> 'CANCELADA'
        ORDER BY e.data_entrega ASC
    """
    return run_query(sql)


def contar_encomendas_hoje():
    sql = "SELECT COUNT(*) AS total FROM encomendas WHERE data_entrega::date = CURRENT_DATE AND status <> 'CANCELADA'"
    df = run_query(sql)
    return int(df.iloc[0]["total"])


def contar_encomendas_em_montagem():
    df = run_query("SELECT COUNT(*) AS total FROM encomendas WHERE status = 'EM_MONTAGEM'")
    return int(df.iloc[0]["total"])


def contar_encomendas_entregues_mes():
    sql = """
        SELECT COUNT(*) AS total FROM encomendas
        WHERE status = 'ENTREGUE'
          AND date_trunc('month', data_entrega) = date_trunc('month', CURRENT_DATE)
    """
    df = run_query(sql)
    return int(df.iloc[0]["total"])


