"""Traduz os enums crus do banco para rótulos em português.."""

ROTULOS = {
    # Tipo de produto
    "BALCAO": "Balcão",
    "INSUMO_BUQUE": "Insumo de Buquê",
    # Status de encomenda
    "AGENDADA": "Agendada",
    "EM_MONTAGEM": "Em Montagem",
    "ENTREGUE": "Entregue",
    # Tipo de entrega
    "RETIRADA": "Retirada",
    "ENTREGA": "Entrega",
    # Forma de pagamento
    "PIX": "PIX",
    "CREDITO": "Crédito",
    "DEBITO": "Débito",
    "DINHEIRO": "Dinheiro",
    "TRANSFERENCIA": "Transferência",
    # Status de compra/venda/encomenda (comum às três)
    "CONCLUIDA": "Concluída",
    "CANCELADA": "Cancelada",
    # Status de lançamento financeiro
    "PENDENTE": "Pendente",
    "PAGO": "Pago",
    "CANCELADO": "Cancelado",
    # Perfil de usuário
    "ADMIN": "Administrador(a)",
    "ATENDENTE": "Atendente",
    # Tipo de movimentação de estoque
    "ENTRADA": "Entrada",
    "SAIDA": "Saída",
    # Origem (movimentações de estoque e lançamentos financeiros)
    "COMPRA": "Compra",
    "VENDA": "Venda",
    "ENCOMENDA": "Encomenda",
    "PERDA": "Perda/Descarte",
    "AJUSTE": "Ajuste",
    "MANUAL": "Manual",
    # Categoria de lançamento financeiro
    "VENDA_BALCAO": "Venda de Balcão",
    "ENCOMENDA_BUQUE": "Encomenda de Buquê",
    "COMPRA_FORNECEDOR": "Compra de Fornecedor",
    "DESPESA_FIXA": "Despesa Fixa",
    "OUTROS": "Outros",
    # Tipo de lançamento financeiro
    "RECEITA": "Receita",
    "DESPESA": "Despesa",
}


def rotular(valor) -> str:
    """Traduz um valor cru do banco, se não mapeado ou vazio, devolve um traço em vez de quebrar a tela."""
    if valor is None:
        return "—"
    elif isinstance(valor, str) and valor.strip() == "":
        return "—"
    else:
        return ROTULOS.get(valor, valor)
