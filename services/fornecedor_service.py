"""Regras de negócio do cadastro de Fornecedores."""

from database import fornecedores_repo


def validar_dados_fornecedor(nome: str) -> str | None:
    if not nome or not nome.strip():
        return "O nome do fornecedor é obrigatório."
    else:
        return None


def _tratar_opcional(valor: str | None) -> str | None:
    if valor is not None and valor.strip() != "":
        return valor.strip()
    else:
        return None


def listar(termo_busca: str | None = None):
    return fornecedores_repo.listar_fornecedores(termo_busca)


def obter(fornecedor_id: int):
    return fornecedores_repo.buscar_fornecedor_por_id(fornecedor_id)


def criar(nome: str, cnpj_cpf: str | None, telefone: str | None, email: str | None):
    erro = validar_dados_fornecedor(nome)
    if erro is not None:
        return False, erro
    else:
        nome_tratado = nome.strip()
        cnpj_tratado = _tratar_opcional(cnpj_cpf)
        telefone_tratado = _tratar_opcional(telefone)
        email_tratado = _tratar_opcional(email)

        fornecedores_repo.criar_fornecedor(nome_tratado, cnpj_tratado, telefone_tratado, email_tratado)
        return True, "Fornecedor cadastrado com sucesso."


def atualizar(fornecedor_id: int, nome: str, cnpj_cpf: str | None, telefone: str | None, email: str | None):
    erro = validar_dados_fornecedor(nome)
    if erro is not None:
        return False, erro
    else:
        nome_tratado = nome.strip()
        cnpj_tratado = _tratar_opcional(cnpj_cpf)
        telefone_tratado = _tratar_opcional(telefone)
        email_tratado = _tratar_opcional(email)

        fornecedores_repo.atualizar_fornecedor(fornecedor_id, nome_tratado, cnpj_tratado, telefone_tratado, email_tratado)
        return True, "Fornecedor atualizado com sucesso."


def excluir(fornecedor_id: int):
    if fornecedores_repo.fornecedor_possui_compras(fornecedor_id):
        return False, "Este fornecedor já possui compras registradas e não pode ser excluído."
    else:
        fornecedores_repo.excluir_fornecedor(fornecedor_id)
        return True, "Fornecedor excluído com sucesso."
