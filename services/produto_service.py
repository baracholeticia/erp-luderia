"""Regras de negócio do cadastro de Produtos."""

from database import produtos_repo

TIPOS_PRODUTO = ("BALCAO", "INSUMO_BUQUE")


def validar_dados_produto(nome: str, categoria: str, tipo: str, preco_venda: float) -> str | None:
    if not nome or not nome.strip():
        return "O nome do produto é obrigatório."
    elif not categoria or not categoria.strip():
        return "A categoria do produto é obrigatória."
    elif tipo not in TIPOS_PRODUTO:
        return "O tipo do produto deve ser BALCAO ou INSUMO_BUQUE."
    elif preco_venda is None or preco_venda < 0:
        return "O preço de venda deve ser maior ou igual a zero."
    else:
        return None


def listar(tipo: str | None = None, apenas_ativos: bool = False, termo_busca: str | None = None):
    return produtos_repo.listar_produtos(tipo=tipo, apenas_ativos=apenas_ativos, termo_busca=termo_busca)


def listar_estoque_baixo(tipo: str | None = None):
    return produtos_repo.listar_produtos_estoque_baixo(tipo=tipo)


def obter(produto_id: int):
    return produtos_repo.buscar_produto_por_id(produto_id)


def criar(
    nome: str,
    categoria: str,
    tipo: str,
    preco_custo: float,
    preco_venda: float,
    estoque_inicial: int,
    estoque_minimo: int,
):
    erro = validar_dados_produto(nome, categoria, tipo, preco_venda)
    if erro is not None:
        return False, erro
    else:
        if preco_custo is None or preco_custo < 0:
            return False, "O preço de custo deve ser maior ou igual a zero."
        elif estoque_inicial is None or estoque_inicial < 0:
            return False, "O estoque inicial deve ser maior ou igual a zero."
        elif estoque_minimo is None or estoque_minimo < 0:
            return False, "O estoque mínimo deve ser maior ou igual a zero."
        else:
            produtos_repo.criar_produto(
                nome=nome.strip(),
                categoria=categoria.strip(),
                tipo=tipo,
                preco_custo=preco_custo,
                preco_venda=preco_venda,
                estoque_atual=estoque_inicial,
                estoque_minimo=estoque_minimo,
            )
            return True, "Produto cadastrado com sucesso."


def atualizar(
    produto_id: int,
    nome: str,
    categoria: str,
    tipo: str,
    preco_custo: float,
    preco_venda: float,
    estoque_minimo: int,
    ativo: bool,
):
    erro = validar_dados_produto(nome, categoria, tipo, preco_venda)
    if erro is not None:
        return False, erro
    else:
        if preco_custo is None or preco_custo < 0:
            return False, "O preço de custo deve ser maior ou igual a zero."
        elif estoque_minimo is None or estoque_minimo < 0:
            return False, "O estoque mínimo deve ser maior ou igual a zero."
        else:
            produtos_repo.atualizar_produto(
                produto_id=produto_id,
                nome=nome.strip(),
                categoria=categoria.strip(),
                tipo=tipo,
                preco_custo=preco_custo,
                preco_venda=preco_venda,
                estoque_minimo=estoque_minimo,
                ativo=ativo,
            )
            return True, "Produto atualizado com sucesso."


def inativar(produto_id: int):
    """Produtos nunca são excluídos fisicamente, apenas inativados, para
    preservar o histórico de movimentações, compras, vendas e encomendas."""
    produtos_repo.inativar_produto(produto_id)
    return True, "Produto inativado com sucesso."
