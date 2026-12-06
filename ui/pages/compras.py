"""Página: Compras — registro de compras junto a fornecedores.

Uma compra sempre grava, na mesma transação, o cabeçalho, os itens, a
entrada no estoque, o novo preço de custo dos produtos e a despesa
correspondente em Financeiro (ver `services/compra_service.py`). Segue o
mesmo padrão visual e arquitetural das demais telas: botão verde padronizado
(`ui.components.botao_novo`) que abre o modal de criação, card branco com
`tabela_acoes`, modal `@st.dialog` para ver os detalhes de uma compra já
registrada, e nenhum valor cru do banco exibido na tela (sempre traduzido
por `utils.formatters.rotular`). O preço unitário do item é sempre o
`preco_custo` cadastrado do produto — somente a quantidade é editável.
"""

import streamlit as st

from services import compra_service, fornecedor_service, produto_service
from ui.components import abrir_detalhes, badge, banner, botao_novo, cartao, definir_mensagem_pendente, tabela_acoes, tabela_html, topo
from utils.formatters import rotular

CHAVE_ITENS_NOVA_COMPRA = "_floria_itens_nova_compra"

BADGE_STATUS_COMPRA = {
    "CONCLUIDA": "verde",
    "CANCELADA": "rosa",
}

FORMAS_PAGAMENTO = ("PIX", "CREDITO", "DEBITO", "DINHEIRO", "TRANSFERENCIA")


def _formatar_data(valor) -> str:
    if hasattr(valor, "strftime"):
        return valor.strftime("%d/%m/%Y %H:%M")
    else:
        return str(valor)


def renderizar(usuario: dict):
    topo("Compras")
    banner(
        "Compras",
        "Reposição de estoque junto aos fornecedores",
        eyebrow="GESTÃO DE COMPRAS",
        icone_eyebrow="bi-truck",
    )

    if botao_novo("Nova Compra", "compra"):
        _dialog_nova_compra(usuario)

    with cartao("Histórico de compras", "Consulte as compras já registradas e os itens de cada uma."):
        termo_busca = st.text_input(
            "Buscar fornecedor",
            key="busca_compras",
            label_visibility="collapsed",
            placeholder="Buscar por fornecedor...",
        )
        df_compras = compra_service.listar(termo_busca if termo_busca else None)

        linhas = []
        for _, linha in df_compras.iterrows():
            compra_dict = linha.to_dict()
            status_badge = badge(rotular(linha["status"]), BADGE_STATUS_COMPRA.get(linha["status"], "cinza"))

            linhas.append(
                {
                    "chave": compra_dict["id"],
                    "valores": [
                        f"#{compra_dict['id']}",
                        linha["fornecedor"],
                        _formatar_data(linha["data_compra"]),
                        f"R$ {linha['valor_total']:.2f}",
                        status_badge,
                    ],
                    "acoes": [
                        {
                            "icone": ":material/visibility:",
                            "ajuda": "Ver detalhes",
                            "ao_clicar": lambda cid=compra_dict["id"]: _abrir_detalhes_compra(cid),
                        },
                    ],
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Compra", "Fornecedor", "Data", "Valor total", "Status"],
            [1, 3, 2, 2, 2],
            linhas,
            chave_tabela="compras",
            rodape=f"Mostrando {total} de {total} compras",
        )


def _abrir_detalhes_compra(compra_id: int):
    compra, itens = compra_service.obter_detalhada(compra_id)
    if compra is None:
        return
    abrir_detalhes(f"Compra #{compra_id}", lambda: _renderizar_detalhes_compra(compra, itens))


def _renderizar_detalhes_compra(compra: dict, itens):
    st.markdown(f"**Fornecedor:** {compra['fornecedor']}")
    st.markdown(f"**Registrada por:** {compra['usuario']}")
    st.markdown(f"**Data:** {_formatar_data(compra['data_compra'])}")
    st.markdown(
        f"**Status:** {badge(rotular(compra['status']), BADGE_STATUS_COMPRA.get(compra['status'], 'cinza'))}",
        unsafe_allow_html=True,
    )

    linhas_itens = []
    for _, item in itens.iterrows():
        linhas_itens.append(
            [
                item["produto"],
                str(item["quantidade"]),
                f"R$ {item['preco_unitario']:.2f}",
                f"R$ {item['subtotal']:.2f}",
            ]
        )
    tabela_html(["Produto", "Quantidade", "Preço unit.", "Subtotal"], linhas_itens)
    st.markdown(f"**Valor total: R$ {compra['valor_total']:.2f}**")


@st.dialog("Nova Compra", width="large")
def _dialog_nova_compra(usuario: dict):
    if CHAVE_ITENS_NOVA_COMPRA not in st.session_state:
        st.session_state[CHAVE_ITENS_NOVA_COMPRA] = []

    df_fornecedores = fornecedor_service.listar()
    if df_fornecedores.empty:
        st.warning("Cadastre um fornecedor em Cadastros antes de registrar uma compra.")
        if st.button("Fechar", use_container_width=True, key="_nova_compra_fechar_sem_fornecedor"):
            st.rerun()
        return

    with st.container(height=520, border=False):
        opcoes_fornecedor = {int(linha["id"]): linha["nome"] for _, linha in df_fornecedores.iterrows()}
        id_fornecedor = st.selectbox(
            "Fornecedor *",
            options=list(opcoes_fornecedor.keys()),
            format_func=lambda i: opcoes_fornecedor[i],
            key="_nova_compra_fornecedor",
        )

        st.markdown("##### Adicionar item")
        df_produtos = produto_service.listar(apenas_ativos=True)
        if df_produtos.empty:
            st.warning("Cadastre um produto em Cadastros antes de registrar uma compra.")
        else:
            opcoes_produto = {
                int(linha["id"]): f"{linha['nome']} ({rotular(linha['tipo'])})" for _, linha in df_produtos.iterrows()
            }

            col_produto, col_qtd, col_preco, col_add = st.columns([3, 1, 1, 1])
            with col_produto:
                id_produto_novo = st.selectbox(
                    "Produto",
                    options=list(opcoes_produto.keys()),
                    format_func=lambda i: opcoes_produto[i],
                    key="_nova_compra_produto",
                    label_visibility="collapsed",
                )
            produto_escolhido = df_produtos[df_produtos["id"] == id_produto_novo].iloc[0]
            preco_produto = float(produto_escolhido["preco_custo"])
            with col_qtd:
                quantidade_nova = st.number_input(
                    "Qtd", min_value=1, step=1, value=1, key="_nova_compra_qtd", label_visibility="collapsed"
                )
            with col_preco:
                # Preço unitário travado no preço de custo cadastrado do produto —
                # apenas leitura/informativo, não editável pelo usuário.
                st.number_input(
                    "Preço unit.",
                    value=preco_produto,
                    disabled=True,
                    key="_nova_compra_preco_exibicao",
                    label_visibility="collapsed",
                )
            with col_add:
                if st.button("Adicionar", icon=":material/add:", use_container_width=True, key="_nova_compra_add"):
                    # Não chama st.rerun() aqui: isso fecharia o modal. O próprio
                    # clique do botão já dispara um rerun natural do Streamlit,
                    # que redesenha este diálogo (ainda aberto) com o item novo.
                    st.session_state[CHAVE_ITENS_NOVA_COMPRA].append(
                        {
                            "id_produto": int(id_produto_novo),
                            "nome_produto": opcoes_produto[id_produto_novo],
                            "quantidade": int(quantidade_nova),
                            "preco_unitario": preco_produto,
                        }
                    )

        itens = st.session_state[CHAVE_ITENS_NOVA_COMPRA]
        valor_total = 0.0

        if itens:
            st.markdown("##### Itens da compra")
            for indice, item in enumerate(itens):
                subtotal = item["quantidade"] * item["preco_unitario"]
                valor_total += subtotal
                col_desc, col_sub, col_remover = st.columns([5, 2, 1])
                with col_desc:
                    st.write(f"{item['nome_produto']} — {item['quantidade']} x R$ {item['preco_unitario']:.2f}")
                with col_sub:
                    st.write(f"R$ {subtotal:.2f}")
                with col_remover:
                    if st.button("", icon=":material/close:", key=f"_nova_compra_remover_{indice}", help="Remover item"):
                        st.session_state[CHAVE_ITENS_NOVA_COMPRA].pop(indice)
            st.markdown(f"**Valor total: R$ {valor_total:.2f}**")
        else:
            st.caption("Nenhum item adicionado ainda.")

        st.markdown("##### Pagamento")
        status_pagamento = st.radio(
            "Situação do pagamento",
            options=["PENDENTE", "PAGO"],
            format_func=rotular,
            horizontal=True,
            key="_nova_compra_status_pag",
        )

        if status_pagamento == "PAGO":
            forma_pagamento = st.selectbox(
                "Forma de pagamento *", options=list(FORMAS_PAGAMENTO), format_func=rotular, key="_nova_compra_forma_pag"
            )
        else:
            forma_pagamento = None

    col_confirmar, col_cancelar = st.columns(2)
    with col_confirmar:
        confirmar = st.button(
            "Registrar compra", type="primary", use_container_width=True, key="_nova_compra_confirmar"
        )
    with col_cancelar:
        cancelar = st.button("Cancelar", use_container_width=True, key="_nova_compra_cancelar")

    if confirmar:
        sucesso, mensagem = compra_service.criar_compra(
            id_fornecedor, usuario["id"], st.session_state[CHAVE_ITENS_NOVA_COMPRA], status_pagamento, forma_pagamento
        )
        if sucesso:
            st.session_state[CHAVE_ITENS_NOVA_COMPRA] = []
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.session_state[CHAVE_ITENS_NOVA_COMPRA] = []
        st.rerun()
