"""Queries da tabela `produtos`."""

from sqlalchemy import text
from database.connection import get_engine, run_query


def listar_produtos(tipo: str | None = None, apenas_ativos: bool = False, termo_busca: str | None = None):
    condicoes = []
    params = {}

    if tipo:
        condicoes.append("tipo = :tipo")
        params["tipo"] = tipo

    if apenas_ativos:
        condicoes.append("ativo = TRUE")

    if termo_busca:
        condicoes.append("(nome ILIKE :termo OR categoria ILIKE :termo)")
        params["termo"] = f"%{termo_busca}%"

    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)
    else:
        where_sql = ""

    sql = f"SELECT * FROM produtos {where_sql} ORDER BY nome"
    return run_query(sql, params)


def listar_produtos_estoque_baixo(tipo: str | None = None):
    if tipo:
        sql = """
            SELECT * FROM produtos
            WHERE estoque_atual <= estoque_minimo AND tipo = :tipo
            ORDER BY nome
        """
        return run_query(sql, {"tipo": tipo})
    else:
        sql = """
            SELECT * FROM produtos
            WHERE estoque_atual <= estoque_minimo
            ORDER BY nome
        """
        return run_query(sql)


def buscar_produto_por_id(produto_id: int):
    df = run_query("SELECT * FROM produtos WHERE id = :id", {"id": produto_id})
    if df.empty:
        return None
    return df.iloc[0].to_dict()


def criar_produto(
    nome: str,
    categoria: str,
    tipo: str,
    preco_custo: float,
    preco_venda: float,
    estoque_atual: int,
    estoque_minimo: int,
) -> int:
    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(
            text(
                """
                INSERT INTO produtos
                    (nome, categoria, tipo, preco_custo, preco_venda, estoque_atual, estoque_minimo)
                VALUES
                    (:nome, :categoria, :tipo, :preco_custo, :preco_venda, :estoque_atual, :estoque_minimo)
                RETURNING id
                """
            ),
            {
                "nome": nome,
                "categoria": categoria,
                "tipo": tipo,
                "preco_custo": preco_custo,
                "preco_venda": preco_venda,
                "estoque_atual": estoque_atual,
                "estoque_minimo": estoque_minimo,
            },
        )
        row = result.first()
    return row[0]


def atualizar_produto(
    produto_id: int,
    nome: str,
    categoria: str,
    tipo: str,
    preco_custo: float,
    preco_venda: float,
    estoque_minimo: int,
    ativo: bool,
):
    """Atualiza os dados cadastrais do produto. O `estoque_atual` NUNCA é
    alterado por aqui: ele só muda através de movimentações registradas em
    `movimentacoes_estoque` (compras, vendas, encomendas, perdas e ajustes)."""
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                UPDATE produtos
                SET nome = :nome, categoria = :categoria, tipo = :tipo,
                    preco_custo = :preco_custo, preco_venda = :preco_venda,
                    estoque_minimo = :estoque_minimo, ativo = :ativo
                WHERE id = :id
                """
            ),
            {
                "id": produto_id,
                "nome": nome,
                "categoria": categoria,
                "tipo": tipo,
                "preco_custo": preco_custo,
                "preco_venda": preco_venda,
                "estoque_minimo": estoque_minimo,
                "ativo": ativo,
            },
        )


def atualizar_preco_custo(conn, produto_id: int, preco_custo: float):
    """Atualiza apenas o `preco_custo` do produto (última compra), dentro da
    mesma transação da compra que o originou. Nunca mexe no `estoque_atual`."""
    conn.execute(
        text("UPDATE produtos SET preco_custo = :preco_custo WHERE id = :id"),
        {"preco_custo": preco_custo, "id": produto_id},
    )


def inativar_produto(produto_id: int):
    """Produtos nunca são excluídos fisicamente (preservar histórico de
    movimentações e vendas): apenas marcados como inativos."""
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text("UPDATE produtos SET ativo = FALSE WHERE id = :id"), {"id": produto_id})


def produto_possui_movimentos(produto_id: int) -> bool:
    df = run_query(
        "SELECT COUNT(*) AS total FROM movimentacoes_estoque WHERE id_produto = :id",
        {"id": produto_id},
    )
    return bool(df.iloc[0]["total"] > 0)
