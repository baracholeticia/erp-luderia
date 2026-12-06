"""Regras de negócio do cadastro de Clientes."""

from database import clientes_repo


def validar_dados_cliente(nome: str, telefone: str) -> str | None:
    """Retorna uma mensagem de erro, ou None se os dados forem válidos."""
    if not nome or not nome.strip():
        return "O nome do cliente é obrigatório."
    elif not telefone or not telefone.strip():
        return "O telefone do cliente é obrigatório."
    else:
        return None


def listar(termo_busca: str | None = None):
    return clientes_repo.listar_clientes(termo_busca)


def obter(cliente_id: int):
    return clientes_repo.buscar_cliente_por_id(cliente_id)


def criar(nome: str, telefone: str, email: str | None, endereco: str | None):
    erro = validar_dados_cliente(nome, telefone)
    if erro is not None:
        return False, erro
    else:
        nome_tratado = nome.strip()
        telefone_tratado = telefone.strip()

        if email is not None and email.strip() != "":
            email_tratado = email.strip()
        else:
            email_tratado = None

        if endereco is not None and endereco.strip() != "":
            endereco_tratado = endereco.strip()
        else:
            endereco_tratado = None

        clientes_repo.criar_cliente(nome_tratado, telefone_tratado, email_tratado, endereco_tratado)
        return True, "Cliente cadastrado com sucesso."


def atualizar(cliente_id: int, nome: str, telefone: str, email: str | None, endereco: str | None):
    erro = validar_dados_cliente(nome, telefone)
    if erro is not None:
        return False, erro
    else:
        nome_tratado = nome.strip()
        telefone_tratado = telefone.strip()

        if email is not None and email.strip() != "":
            email_tratado = email.strip()
        else:
            email_tratado = None

        if endereco is not None and endereco.strip() != "":
            endereco_tratado = endereco.strip()
        else:
            endereco_tratado = None

        clientes_repo.atualizar_cliente(cliente_id, nome_tratado, telefone_tratado, email_tratado, endereco_tratado)
        return True, "Cliente atualizado com sucesso."


def excluir(cliente_id: int):
    if clientes_repo.cliente_possui_movimentos(cliente_id):
        return False, "Este cliente já possui vendas ou encomendas registradas e não pode ser excluído."
    else:
        clientes_repo.excluir_cliente(cliente_id)
        return True, "Cliente excluído com sucesso."
