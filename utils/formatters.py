"""Tradução dos valores "crus" do banco (enums em CHECK constraints) para
rótulos amigáveis em português — usado em toda a interface (tabelas,
badges, selectboxes, radios e modais) para que nenhum valor como
`INSUMO_BUQUE` ou `EM_MONTAGEM` apareça cru na tela. Os valores crus
continuam sendo os únicos gravados/lidos no PostgreSQL; a tradução é
só de exibição, feita na borda da UI (com `format_func` em
`st.selectbox`/`st.radio`, ou chamando `rotular()` antes de montar
células de tabela e badges)."""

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
    """Traduz um valor cru do banco para o rótulo amigável correspondente.
    Se o valor não estiver mapeado (ou for `None`/vazio), devolve o próprio
    valor (ou um traço) em vez de quebrar a tela."""
    if valor is None:
        return "—"
    elif isinstance(valor, str) and valor.strip() == "":
        return "—"
    else:
        return ROTULOS.get(valor, valor)
