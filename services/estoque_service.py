"""Regras de negócio do módulo de Estoque.

Toda alteração em `estoque_atual` acontece sempre acompanhada de um
registro em `movimentacoes_estoque`, dentro da MESMA transação, para que o
saldo do produto e o histórico nunca fiquem dessincronizados.
"""

from database.connection import get_engine
from database import estoque_repo, produtos_repo


def listar_produtos_estoque(tipo: str | None = None, termo_busca: str | None = None):
    return produtos_repo.listar_produtos(tipo=tipo, apenas_ativos=False, termo_busca=termo_busca)


def listar_estoque_baixo(tipo: str | None = None):
    return produtos_repo.listar_produtos_estoque_baixo(tipo=tipo)


def listar_historico(produto_id: int | None = None, tipo: str | None = None, origem: str | None = None):
    return estoque_repo.listar_historico(produto_id=produto_id, tipo=tipo, origem=origem)


def validar_perda(produto_id: int, quantidade: int, observacao: str):
    if produto_id is None:
        return "Selecione um produto."
    elif quantidade is None or quantidade <= 0:
        return "A quantidade deve ser maior que zero."
    elif not observacao or not observacao.strip():
        return "A observação é obrigatória para registrar uma perda ou descarte."
    else:
        produto = produtos_repo.buscar_produto_por_id(produto_id)
        if produto is None:
            return "Produto não encontrado."
        elif quantidade > produto["estoque_atual"]:
            return f"Quantidade maior que o estoque atual ({produto['estoque_atual']})."
        else:
            return None


def registrar_perda(produto_id: int, id_usuario: int, quantidade: int, observacao: str):
    """Registra SAIDA com origem = 'PERDA' em `movimentacoes_estoque` e
    subtrai do `estoque_atual` do produto, de forma atômica."""
    erro = validar_perda(produto_id, quantidade, observacao)
    if erro is not None:
        return False, erro
    else:
        engine = get_engine()
        with engine.begin() as conn:
            estoque_repo.inserir_movimentacao(
                conn,
                id_produto=produto_id,
                id_usuario=id_usuario,
                tipo="SAIDA",
                quantidade=quantidade,
                origem="PERDA",
                observacao=observacao.strip(),
            )
            estoque_repo.ajustar_estoque_produto(conn, produto_id, -quantidade)
        return True, "Perda/descarte registrado com sucesso."


def validar_ajuste(produto_id: int, nova_quantidade: int, observacao: str):
    if produto_id is None:
        return "Selecione um produto."
    elif nova_quantidade is None or nova_quantidade < 0:
        return "A quantidade ajustada deve ser maior ou igual a zero."
    elif not observacao or not observacao.strip():
        return "A observação é obrigatória para registrar um ajuste de estoque."
    else:
        produto = produtos_repo.buscar_produto_por_id(produto_id)
        if produto is None:
            return "Produto não encontrado."
        else:
            return None


def registrar_ajuste(produto_id: int, id_usuario: int, nova_quantidade: int, observacao: str):
    """Registra um ajuste manual de estoque (contagem física, correção etc.),
    sempre como um NOVO lançamento em `movimentacoes_estoque` (origem =
    'AJUSTE'), nunca sobrescrevendo o histórico existente."""
    erro = validar_ajuste(produto_id, nova_quantidade, observacao)
    if erro is not None:
        return False, erro
    else:
        produto = produtos_repo.buscar_produto_por_id(produto_id)
        estoque_anterior = produto["estoque_atual"]
        diferenca = nova_quantidade - estoque_anterior

        if diferenca == 0:
            return False, "A nova quantidade é igual ao estoque atual. Nenhum ajuste necessário."
        else:
            if diferenca > 0:
                tipo_mov = "ENTRADA"
                quantidade_mov = diferenca
            else:
                tipo_mov = "SAIDA"
                quantidade_mov = abs(diferenca)

            engine = get_engine()
            with engine.begin() as conn:
                estoque_repo.inserir_movimentacao(
                    conn,
                    id_produto=produto_id,
                    id_usuario=id_usuario,
                    tipo=tipo_mov,
                    quantidade=quantidade_mov,
                    origem="AJUSTE",
                    observacao=observacao.strip(),
                )
                estoque_repo.ajustar_estoque_produto(conn, produto_id, diferenca)
            return True, "Ajuste de estoque registrado com sucesso."
