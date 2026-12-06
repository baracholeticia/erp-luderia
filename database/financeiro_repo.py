"""Queries da tabela `lancamentos_financeiros`."""

from sqlalchemy.engine import Connection
from sqlalchemy import text
from database.connection import run_query


def inserir_lancamento(
    conn: Connection,
    id_usuario: int,
    tipo: str,
    categoria: str,
    descricao: str,
    valor: float,
    origem: str,
    status: str = "PENDENTE",
    forma_pagamento: str | None = None,
    data_pagamento=None,
    id_compra: int | None = None,
    id_venda: int | None = None,
    id_encomenda: int | None = None,
) -> int:
    """Insere um lançamento financeiro. Recebe uma `Connection` já aberta
    (dentro da mesma transação da compra/venda/encomenda de origem) para que
    o lançamento nunca fique dessincronizado da operação que o gerou.

    Respeita `chk_financeiro_pago` (se `status='PAGO'`, `forma_pagamento` e
    `data_pagamento` são obrigatórios) e `num_nonnulls(id_compra, id_venda,
    id_encomenda) <= 1` — cabe a quem chama garantir que só um dos três
    identificadores de origem seja informado.
    """
    result = conn.execute(
        text(
            """
            INSERT INTO lancamentos_financeiros
                (id_usuario, tipo, categoria, descricao, valor, forma_pagamento,
                 status, origem, id_compra, id_venda, id_encomenda, data_pagamento)
            VALUES
                (:id_usuario, :tipo, :categoria, :descricao, :valor, :forma_pagamento,
                 :status, :origem, :id_compra, :id_venda, :id_encomenda, :data_pagamento)
            RETURNING id
            """
        ),
        {
            "id_usuario": id_usuario,
            "tipo": tipo,
            "categoria": categoria,
            "descricao": descricao,
            "valor": valor,
            "forma_pagamento": forma_pagamento,
            "status": status,
            "origem": origem,
            "id_compra": id_compra,
            "id_venda": id_venda,
            "id_encomenda": id_encomenda,
            "data_pagamento": data_pagamento,
        },
    )
    return result.first()[0]


def cancelar_lancamento_por_venda(conn: Connection, id_venda: int):
    conn.execute(
        text("UPDATE lancamentos_financeiros SET status = 'CANCELADO' WHERE id_venda = :id"),
        {"id": id_venda},
    )


def cancelar_lancamento_por_encomenda(conn: Connection, id_encomenda: int):
    conn.execute(
        text("UPDATE lancamentos_financeiros SET status = 'CANCELADO' WHERE id_encomenda = :id"),
        {"id": id_encomenda},
    )


def somar_a_receber_encomendas() -> float:
    """Soma dos lançamentos de RECEITA ainda PENDENTES com origem ENCOMENDA
    — usado no card "A Receber" do dashboard de Encomendas."""
    sql = """
        SELECT COALESCE(SUM(valor), 0) AS total FROM lancamentos_financeiros
        WHERE origem = 'ENCOMENDA' AND status = 'PENDENTE'
    """
    df = run_query(sql)
    return float(df.iloc[0]["total"])
