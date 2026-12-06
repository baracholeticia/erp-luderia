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


def somar_por_tipo_status(tipo: str, status: str, apenas_mes_atual: bool = False) -> float:
    """Soma o `valor` dos lançamentos de um `tipo` (RECEITA/DESPESA) e
    `status` (PENDENTE/PAGO/CANCELADO) — base dos cards de KPI do módulo
    Financeiro e dos cards de resumo do mês na Visão Geral. Quando
    `apenas_mes_atual=True`, restringe aos lançamentos pagos dentro do mês
    corrente (com base em `data_pagamento`)."""
    condicoes = ["tipo = :tipo", "status = :status"]
    params = {"tipo": tipo, "status": status}

    if apenas_mes_atual:
        condicoes.append("date_trunc('month', data_pagamento) = date_trunc('month', CURRENT_DATE)")

    where_sql = " AND ".join(condicoes)
    sql = f"SELECT COALESCE(SUM(valor), 0) AS total FROM lancamentos_financeiros WHERE {where_sql}"
    df = run_query(sql, params)
    return float(df.iloc[0]["total"])


def listar_lancamentos(
    tipo: str | None = None,
    status: str | None = None,
    origem: str | None = None,
    limite: int = 300,
):
    """Lista unificada de `lancamentos_financeiros` (receitas e despesas,
    de qualquer origem), usada na tabela principal do módulo Financeiro."""
    condicoes = []
    params: dict = {"limite": limite}

    if tipo:
        condicoes.append("l.tipo = :tipo")
        params["tipo"] = tipo

    if status:
        condicoes.append("l.status = :status")
        params["status"] = status

    if origem:
        condicoes.append("l.origem = :origem")
        params["origem"] = origem

    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)
    else:
        where_sql = ""

    sql = f"""
        SELECT
            l.id, l.tipo, l.categoria, l.descricao, l.valor, l.forma_pagamento,
            l.status, l.origem, l.data_vencimento, l.data_pagamento, l.criado_em,
            u.nome AS usuario
        FROM lancamentos_financeiros l
        JOIN usuarios u ON u.id = l.id_usuario
        {where_sql}
        ORDER BY l.data_vencimento DESC, l.id DESC
        LIMIT :limite
    """
    return run_query(sql, params)


def buscar_lancamento_por_id(lancamento_id: int):
    sql = """
        SELECT id, tipo, categoria, descricao, valor, forma_pagamento,
               status, origem, data_vencimento, data_pagamento
        FROM lancamentos_financeiros
        WHERE id = :id
    """
    df = run_query(sql, {"id": lancamento_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def marcar_como_pago(conn: Connection, lancamento_id: int, forma_pagamento: str) -> int:
    """Dá baixa em um lançamento PENDENTE: grava `forma_pagamento`, marca
    `status='PAGO'` e `data_pagamento=CURRENT_TIMESTAMP`, respeitando
    `chk_financeiro_pago`. Só afeta a linha se ela ainda estiver PENDENTE
    (protege contra dupla baixa por condição de corrida). Retorna o número
    de linhas afetadas (0 ou 1)."""
    resultado = conn.execute(
        text(
            """
            UPDATE lancamentos_financeiros
            SET status = 'PAGO', forma_pagamento = :forma_pagamento, data_pagamento = CURRENT_TIMESTAMP
            WHERE id = :id AND status = 'PENDENTE'
            """
        ),
        {"id": lancamento_id, "forma_pagamento": forma_pagamento},
    )
    return resultado.rowcount
