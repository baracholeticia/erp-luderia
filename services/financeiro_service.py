"""Regras de negócio do módulo Financeiro.
Consulta unificada de `lancamentos_financeiros`, KPIs, baixa manual de
um lançamento PENDENTE e o lançamento de despesas fixas manuais.
"""

from datetime import datetime

from database.connection import get_engine
from database import financeiro_repo

FORMAS_PAGAMENTO = ("PIX", "CREDITO", "DEBITO", "DINHEIRO", "TRANSFERENCIA")


def obter_kpis() -> dict:
    """KPIs do módulo Financeiro: receitas/despesas pagas, saldo e total a receber."""
    receitas_pagas = financeiro_repo.somar_por_tipo_status("RECEITA", "PAGO")
    despesas_pagas = financeiro_repo.somar_por_tipo_status("DESPESA", "PAGO")
    a_receber = financeiro_repo.somar_por_tipo_status("RECEITA", "PENDENTE")

    return {
        "receitas_pagas": receitas_pagas,
        "despesas_pagas": despesas_pagas,
        "saldo_atual": receitas_pagas - despesas_pagas,
        "a_receber": a_receber,
    }


def obter_resumo_mes() -> dict:
    """Resumo financeiro do mês corrente (apenas lançamentos já pagos), cards da Visão Geral."""
    receitas_mes = financeiro_repo.somar_por_tipo_status("RECEITA", "PAGO", apenas_mes_atual=True)
    despesas_mes = financeiro_repo.somar_por_tipo_status("DESPESA", "PAGO", apenas_mes_atual=True)

    return {
        "receitas_mes": receitas_mes,
        "despesas_mes": despesas_mes,
        "saldo_mes": receitas_mes - despesas_mes,
    }


def listar(tipo: str | None = None, status: str | None = None, origem: str | None = None):
    return financeiro_repo.listar_lancamentos(tipo=tipo, status=status, origem=origem)


def obter_lancamento(lancamento_id: int):
    return financeiro_repo.buscar_lancamento_por_id(lancamento_id)


def dar_baixa(lancamento_id: int, forma_pagamento: str):
    if not forma_pagamento:
        return False, "Selecione a forma de pagamento."

    lancamento = financeiro_repo.buscar_lancamento_por_id(lancamento_id)
    if lancamento is None:
        return False, "Lançamento não encontrado."
    elif lancamento["status"] != "PENDENTE":
        return False, "Este lançamento não está mais pendente."

    engine = get_engine()
    with engine.begin() as conn:
        linhas_afetadas = financeiro_repo.marcar_como_pago(conn, lancamento_id, forma_pagamento)

    if linhas_afetadas == 0:
        return False, "Não foi possível dar baixa neste lançamento (ele pode já ter sido pago)."

    return True, f"Lançamento #{lancamento_id} marcado como pago."


def criar_despesa_manual(
    id_usuario: int,
    descricao: str,
    valor: float,
    ja_paga: bool,
    forma_pagamento: str | None,
):
    """Lançamento manual de despesa fixa (origem='MANUAL', categoria='DESPESA_FIXA')."""
    if not descricao or not descricao.strip():
        return False, "Informe a descrição da despesa."

    if valor is None or valor <= 0:
        return False, "O valor deve ser maior que zero."

    if ja_paga and not forma_pagamento:
        return False, "Informe a forma de pagamento para uma despesa já paga."

    if ja_paga:
        status = "PAGO"
        data_pagamento = datetime.now()
        forma_pagamento_lancamento = forma_pagamento
    else:
        status = "PENDENTE"
        data_pagamento = None
        forma_pagamento_lancamento = None

    engine = get_engine()
    with engine.begin() as conn:
        id_lancamento = financeiro_repo.inserir_lancamento(
            conn,
            id_usuario=id_usuario,
            tipo="DESPESA",
            categoria="DESPESA_FIXA",
            descricao=descricao.strip(),
            valor=valor,
            origem="MANUAL",
            status=status,
            forma_pagamento=forma_pagamento_lancamento,
            data_pagamento=data_pagamento,
        )

    return True, f"Despesa #{id_lancamento} registrada com sucesso."
