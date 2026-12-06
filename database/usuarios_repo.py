"""Queries da tabela `usuarios`."""

from sqlalchemy import text
from database.connection import get_engine, run_query


def buscar_por_email(email: str):
    df = run_query("SELECT * FROM usuarios WHERE email = :email", {"email": email})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def criar_usuario(nome: str, email: str, perfil: str = "ATENDENTE") -> dict:
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(
            text(
                """
                INSERT INTO usuarios (nome, email, perfil)
                VALUES (:nome, :email, :perfil)
                RETURNING id, nome, email, perfil, ativo, criado_em
                """
            ),
            {"nome": nome, "email": email, "perfil": perfil},
        )
        row = result.mappings().first()
    return dict(row)


def atualizar_nome_se_mudou(usuario_id: int, nome_atual_google: str):
    """Mantém o nome sincronizado com o nome vindo do Google, se houve mudança."""
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(
            text("UPDATE usuarios SET nome = :nome WHERE id = :id AND nome <> :nome"),
            {"nome": nome_atual_google, "id": usuario_id},
        )


def listar_usuarios():
    return run_query("SELECT * FROM usuarios ORDER BY nome")
