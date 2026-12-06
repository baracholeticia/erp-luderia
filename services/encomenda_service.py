"""Regras de negócio do módulo operacional de Encomendas de Buquês.

Uma encomenda sempre grava, na mesma transação: o cabeçalho em
`encomendas`, os itens em `itens_encomenda` (apenas insumos de buquê), a
saída em `movimentacoes_estoque` (origem ENCOMENDA) e uma receita PENDENTE
em `lancamentos_financeiros`. Cancelar uma encomenda (permitido até antes
de ENTREGUE) estorna os insumos ao estoque e marca o lançamento financeiro
como CANCELADO.
"""

from database.connection import get_engine
from database import encomendas_repo, estoque_repo, financeiro_repo, produtos_repo

SEQUENCIA_STATUS = ["AGENDADA", "EM_MONTAGEM", "ENTREGUE"]


def validar_itens(itens: list[dict]) -> str | None:
    if not itens:
        return "Adicione ao menos um insumo ao buquê."

    for item in itens:
        if item["quantidade"] is None or item["quantidade"] <= 0:
            return "Todas as quantidades devem ser maiores que zero."
        elif item["preco_unitario"] is None or item["preco_unitario"] < 0:
            return "Todos os preços unitários devem ser maiores ou iguais a zero."

    return None


def resolver_regra_entrega(tipo_entrega: str, endereco_entrega: str | None, endereco_cliente: str | None):
    """Aplica a regra de `chk_encomendas_entrega`:
    - RETIRADA: `taxa_entrega` é forçada a 0 e o endereço é limpo (None).
    - ENTREGA: usa o endereço informado (ou o do cliente, se vazio) e exige
      que não fique em branco.
    Retorna `(endereco_final, taxa_entrega_forcada_zero, erro)`."""
    if tipo_entrega == "RETIRADA":
        return None, True, None
    else:
        if isinstance(endereco_entrega, str) and endereco_entrega.strip() != "":
            endereco_final = endereco_entrega.strip()
        elif isinstance(endereco_cliente, str) and endereco_cliente.strip() != "":
            endereco_final = endereco_cliente.strip()
        else:
            endereco_final = ""

        if endereco_final == "":
            return None, False, "Informe o endereço de entrega."
        else:
            return endereco_final, False, None


def criar_encomenda(
    id_cliente: int,
    id_usuario: int,
    descricao_arranjo: str,
    mensagem_cartao: str | None,
    tipo_entrega: str,
    endereco_entrega: str | None,
    endereco_cliente: str | None,
    data_entrega,
    taxa_montagem: float,
    taxa_entrega: float,
    itens: list[dict],
):
    if id_cliente is None:
        return False, "Selecione um cliente."

    if not descricao_arranjo or not descricao_arranjo.strip():
        return False, "Descreva o arranjo da encomenda."

    if data_entrega is None:
        return False, "Informe a data de entrega."

    erro_itens = validar_itens(itens)
    if erro_itens is not None:
        return False, erro_itens

    if taxa_montagem is None or taxa_montagem < 0:
        return False, "A taxa de montagem deve ser maior ou igual a zero."

    endereco_final, forcar_taxa_zero, erro_entrega = resolver_regra_entrega(
        tipo_entrega, endereco_entrega, endereco_cliente
    )
    if erro_entrega is not None:
        return False, erro_entrega

    if forcar_taxa_zero:
        taxa_entrega_final = 0
    else:
        if taxa_entrega is None or taxa_entrega < 0:
            return False, "A taxa de entrega deve ser maior ou igual a zero."
        taxa_entrega_final = taxa_entrega

    for item in itens:
        produto = produtos_repo.buscar_produto_por_id(item["id_produto"])
        if produto is None:
            return False, "Um dos insumos selecionados não existe mais."
        elif produto["tipo"] != "INSUMO_BUQUE":
            return False, f"\"{produto['nome']}\" não é um insumo de buquê."
        elif not produto["ativo"]:
            return False, f"\"{produto['nome']}\" está inativo."
        elif item["quantidade"] > produto["estoque_atual"]:
            return False, f"Estoque insuficiente de \"{produto['nome']}\" (disponível: {produto['estoque_atual']})."

    valor_itens = sum(item["quantidade"] * item["preco_unitario"] for item in itens)
    valor_total = valor_itens + taxa_montagem + taxa_entrega_final

    engine = get_engine()
    try:
        with engine.begin() as conn:
            id_encomenda = encomendas_repo.inserir_encomenda(
                conn,
                id_cliente=id_cliente,
                id_usuario=id_usuario,
                descricao_arranjo=descricao_arranjo.strip(),
                mensagem_cartao=mensagem_cartao,
                tipo_entrega=tipo_entrega,
                endereco_entrega=endereco_final,
                data_entrega=data_entrega,
                taxa_montagem=taxa_montagem,
                taxa_entrega=taxa_entrega_final,
                valor_total=valor_total,
                status="AGENDADA",
            )

            for item in itens:
                subtotal = item["quantidade"] * item["preco_unitario"]
                encomendas_repo.inserir_item_encomenda(
                    conn, id_encomenda, item["id_produto"], item["quantidade"], item["preco_unitario"], subtotal
                )
                estoque_repo.baixar_estoque_seguro(conn, item["id_produto"], item["quantidade"])
                estoque_repo.inserir_movimentacao(
                    conn,
                    id_produto=item["id_produto"],
                    id_usuario=id_usuario,
                    tipo="SAIDA",
                    quantidade=item["quantidade"],
                    origem="ENCOMENDA",
                    id_encomenda=id_encomenda,
                )

            descricao = f"Encomenda #{id_encomenda}"
            financeiro_repo.inserir_lancamento(
                conn,
                id_usuario=id_usuario,
                tipo="RECEITA",
                categoria="ENCOMENDA_BUQUE",
                descricao=descricao,
                valor=valor_total,
                origem="ENCOMENDA",
                status="PENDENTE",
                id_encomenda=id_encomenda,
            )
    except ValueError as erro:
        return False, str(erro)

    return True, f"Encomenda #{id_encomenda} registrada com sucesso."


def avancar_status(encomenda_id: int):
    encomenda = encomendas_repo.buscar_encomenda_por_id(encomenda_id)

    if encomenda is None:
        return False, "Encomenda não encontrada."
    elif encomenda["status"] not in SEQUENCIA_STATUS:
        return False, "Esta encomenda está cancelada e não pode avançar de status."
    else:
        indice_atual = SEQUENCIA_STATUS.index(encomenda["status"])
        if indice_atual >= len(SEQUENCIA_STATUS) - 1:
            return False, "Esta encomenda já foi entregue."
        else:
            novo_status = SEQUENCIA_STATUS[indice_atual + 1]
            engine = get_engine()
            with engine.begin() as conn:
                encomendas_repo.atualizar_status_encomenda(conn, encomenda_id, novo_status)
            return True, f"Encomenda #{encomenda_id} agora está {novo_status.replace('_', ' ').title()}."


def cancelar_encomenda(encomenda_id: int, id_usuario: int):
    encomenda = encomendas_repo.buscar_encomenda_por_id(encomenda_id)

    if encomenda is None:
        return False, "Encomenda não encontrada."
    elif encomenda["status"] == "ENTREGUE":
        return False, "Encomendas já entregues não podem ser canceladas."
    elif encomenda["status"] == "CANCELADA":
        return False, "Esta encomenda já está cancelada."
    else:
        itens = encomendas_repo.listar_itens_encomenda(encomenda_id)

        engine = get_engine()
        with engine.begin() as conn:
            encomendas_repo.atualizar_status_encomenda(conn, encomenda_id, "CANCELADA")

            for _, item in itens.iterrows():
                estoque_repo.ajustar_estoque_produto(conn, int(item["id_produto"]), int(item["quantidade"]))
                estoque_repo.inserir_movimentacao(
                    conn,
                    id_produto=int(item["id_produto"]),
                    id_usuario=id_usuario,
                    tipo="ENTRADA",
                    quantidade=int(item["quantidade"]),
                    origem="AJUSTE",
                    observacao=f"Estorno da encomenda #{encomenda_id} cancelada",
                    id_encomenda=encomenda_id,
                )

            financeiro_repo.cancelar_lancamento_por_encomenda(conn, encomenda_id)

        return True, f"Encomenda #{encomenda_id} cancelada e estoque estornado."


def listar_hoje():
    return encomendas_repo.listar_encomendas_hoje()


def listar(termo_busca: str | None = None, status: str | None = None):
    return encomendas_repo.listar_encomendas(termo_busca, status)


def obter_detalhada(encomenda_id: int):
    encomenda = encomendas_repo.buscar_encomenda_por_id(encomenda_id)
    if encomenda is None:
        return None, None
    itens = encomendas_repo.listar_itens_encomenda(encomenda_id)
    return encomenda, itens


def obter_metricas_dashboard():
    return {
        "hoje": encomendas_repo.contar_encomendas_hoje(),
        "em_montagem": encomendas_repo.contar_encomendas_em_montagem(),
        "entregues_mes": encomendas_repo.contar_encomendas_entregues_mes(),
        "a_receber": financeiro_repo.somar_a_receber_encomendas(),
    }
