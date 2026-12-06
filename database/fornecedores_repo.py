"""Queries da tabela `fornecedores`."""

from sqlalchemy import text
from database.connection import get_engine, run_query


def listar_fornecedores(termo_busca: str | None = None):
    if termo_busca:
        sql = """
            SELECT * FROM fornecedores
            WHERE nome ILIKE :termo OR cnpj_cpf ILIKE :termo OR email ILIKE :termo
            ORDER BY nome
        """
        return run_query(sql, {"termo": f"%{termo_busca}%"})
    else:
        return run_query("SELECT * FROM fornecedores ORDER BY nome")


def buscar_fornecedor_por_id(fornecedor_id: int):
    df = run_query("SELECT * FROM fornecedores WHERE id = :id", {"id": fornecedor_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def criar_fornecedor(nome: str, cnpj_cpf: str | None, telefone: str | None, email: str | None) -> int:
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(
            text(
                """
                INSERT INTO fornecedores (nome, cnpj_cpf, telefone, email)
                VALUES (:nome, :cnpj_cpf, :telefone, :email)
                RETURNING id
                """
            ),
            {"nome": nome, "cnpj_cpf": cnpj_cpf, "telefone": telefone, "email": email},
        )
        row = result.first()
    return row[0]


def atualizar_fornecedor(fornecedor_id: int, nome: str, cnpj_cpf: str | None, telefone: str | None, email: str | None):
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                UPDATE fornecedores
                SET nome = :nome, cnpj_cpf = :cnpj_cpf, telefone = :telefone, email = :email
                WHERE id = :id
                """
            ),
            {
                "id": fornecedor_id,
                "nome": nome,
                "cnpj_cpf": cnpj_cpf,
                "telefone": telefone,
                "email": email,
            },
        )


def excluir_fornecedor(fornecedor_id: int):
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM fornecedores WHERE id = :id"), {"id": fornecedor_id})


def fornecedor_possui_compras(fornecedor_id: int) -> bool:
    df = run_query(
        "SELECT COUNT(*) AS total FROM compras WHERE id_fornecedor = :id",
        {"id": fornecedor_id},
    )
    return bool(df.iloc[0]["total"] > 0)
