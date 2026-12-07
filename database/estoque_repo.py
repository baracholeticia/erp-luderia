"""
Queries da tabela `movimentacoes_estoque`. Histórico imutável
"""

from sqlalchemy.engine import Connection
from sqlalchemy import text
from database.connection import run_query


def inserir_movimentacao(
    conn: Connection,
    id_produto: int,
    id_usuario: int,
    tipo: str,
    quantidade: int,
    origem: str,
    observacao: str | None = None,
    id_compra: int | None = None,
    id_venda: int | None = None,
    id_encomenda: int | None = None,
):
    """Insere a movimentação."""
    conn.execute(
        text(
            """
            INSERT INTO movimentacoes_estoque
                (id_produto, id_usuario, tipo, quantidade, origem,
                 observacao, id_compra, id_venda, id_encomenda)
            VALUES
                (:id_produto, :id_usuario, :tipo, :quantidade, :origem,
                 :observacao, :id_compra, :id_venda, :id_encomenda)
            """
        ),
        {
            "id_produto": id_produto,
            "id_usuario": id_usuario,
            "tipo": tipo,
            "quantidade": quantidade,
            "origem": origem,
            "observacao": observacao,
            "id_compra": id_compra,
            "id_venda": id_venda,
            "id_encomenda": id_encomenda,
        },
    )


def ajustar_estoque_produto(conn: Connection, id_produto: int, delta: int):
    """Soma (ou subtrai, se negativo) `delta` ao `estoque_atual` do produto,
    dentro da mesma transação da movimentação."""
    conn.execute(
        text("UPDATE produtos SET estoque_atual = estoque_atual + :delta WHERE id = :id"),
        {"delta": delta, "id": id_produto},
    )


def baixar_estoque_seguro(conn: Connection, id_produto: int, quantidade: int):
    """Subtrai `quantidade` do estoque em uma única instrução. Lança `ValueError` se não houver saldo suficiente."""
    resultado = conn.execute(
        text(
            """
            UPDATE produtos
            SET estoque_atual = estoque_atual - :quantidade
            WHERE id = :id AND estoque_atual >= :quantidade
            """
        ),
        {"quantidade": quantidade, "id": id_produto},
    )
    if resultado.rowcount == 0:
        raise ValueError(f"Estoque insuficiente para o produto de id {id_produto}.")


def listar_historico(
    produto_id: int | None = None,
    tipo: str | None = None,
    origem: str | None = None,
    limite: int = 500,
):
    condicoes = []
    params: dict = {"limite": limite}

    if produto_id:
        condicoes.append("m.id_produto = :produto_id")
        params["produto_id"] = produto_id

    if tipo:
        condicoes.append("m.tipo = :tipo")
        params["tipo"] = tipo

    if origem:
        condicoes.append("m.origem = :origem")
        params["origem"] = origem

    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)
    else:
        where_sql = ""

    sql = f"""
        SELECT
            m.id,
            m.data_hora,
            p.nome AS produto,
            p.tipo AS tipo_produto,
            m.tipo,
            m.quantidade,
            m.origem,
            u.nome AS usuario,
            m.observacao
        FROM movimentacoes_estoque m
        JOIN produtos p ON p.id = m.id_produto
        JOIN usuarios u ON u.id = m.id_usuario
        {where_sql}
        ORDER BY m.data_hora DESC, m.id DESC
        LIMIT :limite
    """
    return run_query(sql, params)
