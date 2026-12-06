"""Regras de negócio do módulo de Compras.

Uma compra sempre grava, na mesma transação: o cabeçalho em `compras`, os
itens em `itens_compra`, a entrada em `movimentacoes_estoque` (origem
COMPRA), o novo `preco_custo` do produto e a despesa correspondente em
`lancamentos_financeiros`.
"""

from datetime import datetime

from database.connection import get_engine
from database import compras_repo, estoque_repo, financeiro_repo, produtos_repo


def validar_itens(itens: list[dict]) -> str | None:
    if not itens:
        return "Adicione ao menos um item à compra."

    for item in itens:
        if item["quantidade"] is None or item["quantidade"] <= 0:
            return "Todas as quantidades devem ser maiores que zero."
        elif item["preco_unitario"] is None or item["preco_unitario"] < 0:
            return "Todos os preços unitários devem ser maiores ou iguais a zero."

    return None


def criar_compra(
    id_fornecedor: int,
    id_usuario: int,
    itens: list[dict],
    status_pagamento: str,
    forma_pagamento: str | None,
):
    """`itens`: lista de dicts com `id_produto`, `nome_produto`, `quantidade`,
    `preco_unitario`. `status_pagamento`: 'PAGO' ou 'PENDENTE'."""
    if id_fornecedor is None:
        return False, "Selecione um fornecedor."

    erro_itens = validar_itens(itens)
    if erro_itens is not None:
        return False, erro_itens

    if status_pagamento == "PAGO" and not forma_pagamento:
        return False, "Informe a forma de pagamento para uma compra já paga."

    valor_total = sum(item["quantidade"] * item["preco_unitario"] for item in itens)

    if status_pagamento == "PAGO":
        data_pagamento = datetime.now()
        forma_pagamento_lancamento = forma_pagamento
    else:
        data_pagamento = None
        forma_pagamento_lancamento = None

    engine = get_engine()
    with engine.begin() as conn:
        id_compra = compras_repo.inserir_compra(conn, id_fornecedor, id_usuario, valor_total, "CONCLUIDA")

        for item in itens:
            compras_repo.inserir_item_compra(
                conn, id_compra, item["id_produto"], item["quantidade"], item["preco_unitario"]
            )
            estoque_repo.inserir_movimentacao(
                conn,
                id_produto=item["id_produto"],
                id_usuario=id_usuario,
                tipo="ENTRADA",
                quantidade=item["quantidade"],
                origem="COMPRA",
                id_compra=id_compra,
            )
            estoque_repo.ajustar_estoque_produto(conn, item["id_produto"], item["quantidade"])
            produtos_repo.atualizar_preco_custo(conn, item["id_produto"], item["preco_unitario"])

        descricao = f"Compra #{id_compra}"
        financeiro_repo.inserir_lancamento(
            conn,
            id_usuario=id_usuario,
            tipo="DESPESA",
            categoria="COMPRA_FORNECEDOR",
            descricao=descricao,
            valor=valor_total,
            origem="COMPRA",
            status=status_pagamento,
            forma_pagamento=forma_pagamento_lancamento,
            data_pagamento=data_pagamento,
            id_compra=id_compra,
        )

    return True, f"Compra #{id_compra} registrada com sucesso."


def listar(termo_busca: str | None = None):
    return compras_repo.listar_compras(termo_busca)


def obter_detalhada(compra_id: int):
    compra = compras_repo.buscar_compra_por_id(compra_id)
    if compra is None:
        return None, None
    itens = compras_repo.listar_itens_compra(compra_id)
    return compra, itens
