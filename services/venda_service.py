"""Regras de negócio do módulo de Vendas (Balcão).

Uma venda sempre grava, na mesma transação: o cabeçalho em `vendas`, os
itens em `itens_venda`, a saída em `movimentacoes_estoque` (origem VENDA)
e a receita correspondente em `lancamentos_financeiros` (já como PAGO,
pois venda de balcão é à vista). Cancelar uma venda estorna o estoque
(nova ENTRADA, origem AJUSTE) e marca o lançamento financeiro como
CANCELADO — nunca apaga o histórico já gravado.
"""

from datetime import datetime

from database.connection import get_engine
from database import vendas_repo, estoque_repo, financeiro_repo, produtos_repo

FORMAS_PAGAMENTO = ("PIX", "CREDITO", "DEBITO", "DINHEIRO")


def validar_itens(itens: list[dict]) -> str | None:
    if not itens:
        return "Adicione ao menos um item à venda."

    for item in itens:
        if item["quantidade"] is None or item["quantidade"] <= 0:
            return "Todas as quantidades devem ser maiores que zero."
        elif item["preco_unitario"] is None or item["preco_unitario"] < 0:
            return "Todos os preços unitários devem ser maiores ou iguais a zero."

    return None


def criar_venda(id_cliente: int | None, id_usuario: int, forma_pagamento: str, itens: list[dict]):
    """`itens`: lista de dicts com `id_produto`, `nome_produto`, `quantidade`,
    `preco_unitario` — apenas produtos ativos de tipo BALCAO."""
    if forma_pagamento not in FORMAS_PAGAMENTO:
        return False, "Selecione uma forma de pagamento válida."

    erro_itens = validar_itens(itens)
    if erro_itens is not None:
        return False, erro_itens

    for item in itens:
        produto = produtos_repo.buscar_produto_por_id(item["id_produto"])
        if produto is None:
            return False, "Um dos produtos selecionados não existe mais."
        elif produto["tipo"] != "BALCAO":
            return False, f"\"{produto['nome']}\" não é um produto de balcão."
        elif not produto["ativo"]:
            return False, f"\"{produto['nome']}\" está inativo."
        elif item["quantidade"] > produto["estoque_atual"]:
            return False, f"Estoque insuficiente de \"{produto['nome']}\" (disponível: {produto['estoque_atual']})."

    valor_total = sum(item["quantidade"] * item["preco_unitario"] for item in itens)
    data_pagamento = datetime.now()

    engine = get_engine()
    try:
        with engine.begin() as conn:
            id_venda = vendas_repo.inserir_venda(conn, id_cliente, id_usuario, valor_total, forma_pagamento)

            for item in itens:
                subtotal = item["quantidade"] * item["preco_unitario"]
                vendas_repo.inserir_item_venda(
                    conn, id_venda, item["id_produto"], item["quantidade"], item["preco_unitario"], subtotal
                )
                estoque_repo.baixar_estoque_seguro(conn, item["id_produto"], item["quantidade"])
                estoque_repo.inserir_movimentacao(
                    conn,
                    id_produto=item["id_produto"],
                    id_usuario=id_usuario,
                    tipo="SAIDA",
                    quantidade=item["quantidade"],
                    origem="VENDA",
                    id_venda=id_venda,
                )

            descricao = f"Venda #{id_venda}"
            financeiro_repo.inserir_lancamento(
                conn,
                id_usuario=id_usuario,
                tipo="RECEITA",
                categoria="VENDA_BALCAO",
                descricao=descricao,
                valor=valor_total,
                origem="VENDA",
                status="PAGO",
                forma_pagamento=forma_pagamento,
                data_pagamento=data_pagamento,
                id_venda=id_venda,
            )
    except ValueError as erro:
        return False, str(erro)

    return True, f"Venda #{id_venda} registrada com sucesso."


def cancelar_venda(venda_id: int, id_usuario: int):
    venda = vendas_repo.buscar_venda_por_id(venda_id)

    if venda is None:
        return False, "Venda não encontrada."
    elif venda["status"] != "CONCLUIDA":
        return False, "Esta venda já está cancelada."
    else:
        itens = vendas_repo.listar_itens_venda(venda_id)

        engine = get_engine()
        with engine.begin() as conn:
            vendas_repo.atualizar_status_venda(conn, venda_id, "CANCELADA")

            for _, item in itens.iterrows():
                estoque_repo.ajustar_estoque_produto(conn, int(item["id_produto"]), int(item["quantidade"]))
                estoque_repo.inserir_movimentacao(
                    conn,
                    id_produto=int(item["id_produto"]),
                    id_usuario=id_usuario,
                    tipo="ENTRADA",
                    quantidade=int(item["quantidade"]),
                    origem="AJUSTE",
                    observacao=f"Estorno da venda #{venda_id} cancelada",
                    id_venda=venda_id,
                )

            financeiro_repo.cancelar_lancamento_por_venda(conn, venda_id)

        return True, f"Venda #{venda_id} cancelada e estoque estornado."


def listar(termo_busca: str | None = None):
    return vendas_repo.listar_vendas(termo_busca)


def obter_detalhada(venda_id: int):
    venda = vendas_repo.buscar_venda_por_id(venda_id)
    if venda is None:
        return None, None
    itens = vendas_repo.listar_itens_venda(venda_id)
    return venda, itens
