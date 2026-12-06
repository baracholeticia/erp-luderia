"""Página: Vendas (Balcão) — vendas à vista de produtos de balcão.

Uma venda sempre grava, na mesma transação, o cabeçalho, os itens, a saída
no estoque e a receita correspondente em Financeiro, já como PAGO (ver
`services/venda_service.py`). Cancelar uma venda devolve os itens ao
estoque e marca o lançamento financeiro como CANCELADO, sempre por meio de
um modal de confirmação. O preço unitário do item é sempre o `preco_venda`
cadastrado do produto — somente a quantidade é editável. Nenhum valor cru
do banco é exibido na tela (sempre traduzido por `utils.formatters.rotular`).
"""

import streamlit as st

from services import cliente_service, produto_service, venda_service
from ui.components import abrir_detalhes, badge, banner, botao_novo, cartao, confirmar_acao, definir_mensagem_pendente, tabela_acoes, tabela_html, topo
from utils.formatters import rotular

CHAVE_ITENS_NOVA_VENDA = "_floria_itens_nova_venda"

BADGE_STATUS_VENDA = {
    "CONCLUIDA": "verde",
    "CANCELADA": "rosa",
}

FORMAS_PAGAMENTO = ("PIX", "CREDITO", "DEBITO", "DINHEIRO")

ID_SEM_CLIENTE = 0


def _formatar_data(valor) -> str:
    if hasattr(valor, "strftime"):
        return valor.strftime("%d/%m/%Y %H:%M")
    else:
        return str(valor)


def renderizar(usuario: dict):
    topo("Vendas")
    banner(
        "Vendas",
        "Vendas de balcão da loja",
        eyebrow="GESTÃO DE VENDAS",
        icone_eyebrow="bi-shop",
    )

    if botao_novo("Nova Venda", "venda"):
        _dialog_nova_venda(usuario)

    with cartao("Histórico de vendas", "Consulte as vendas de balcão já registradas."):
        termo_busca = st.text_input(
            "Buscar cliente",
            key="busca_vendas",
            label_visibility="collapsed",
            placeholder="Buscar por cliente...",
        )
        df_vendas = venda_service.listar(termo_busca if termo_busca else None)

        linhas = []
        for _, linha in df_vendas.iterrows():
            venda_dict = linha.to_dict()

            if isinstance(linha["cliente"], str):
                cliente_texto = linha["cliente"]
            else:
                cliente_texto = "Venda balcão"

            status_badge = badge(rotular(linha["status"]), BADGE_STATUS_VENDA.get(linha["status"], "cinza"))

            acoes = [
                {
                    "icone": ":material/visibility:",
                    "ajuda": "Ver detalhes",
                    "ao_clicar": lambda vid=venda_dict["id"]: _abrir_detalhes_venda(vid),
                }
            ]
            if linha["status"] == "CONCLUIDA":
                acoes.append(
                    {
                        "icone": ":material/cancel:",
                        "ajuda": "Cancelar venda",
                        "ao_clicar": lambda vid=venda_dict["id"], uid=usuario["id"]: confirmar_acao(
                            f"Cancelar a venda #{vid}? Os itens voltam ao estoque e o lançamento financeiro é cancelado.",
                            venda_service.cancelar_venda,
                            (vid, uid),
                            texto_botao="Cancelar venda",
                        ),
                    }
                )

            linhas.append(
                {
                    "chave": venda_dict["id"],
                    "valores": [
                        f"#{venda_dict['id']}",
                        cliente_texto,
                        _formatar_data(linha["data_venda"]),
                        rotular(linha["forma_pagamento"]),
                        f"R$ {linha['valor_total']:.2f}",
                        status_badge,
                    ],
                    "acoes": acoes,
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Venda", "Cliente", "Data", "Pagamento", "Valor total", "Status"],
            [1, 3, 2, 2, 2, 2],
            linhas,
            chave_tabela="vendas",
            rodape=f"Mostrando {total} de {total} vendas",
        )


def _abrir_detalhes_venda(venda_id: int):
    venda, itens = venda_service.obter_detalhada(venda_id)
    if venda is None:
        return
    abrir_detalhes(f"Venda #{venda_id}", lambda: _renderizar_detalhes_venda(venda, itens))


def _renderizar_detalhes_venda(venda: dict, itens):
    if isinstance(venda["cliente"], str):
        cliente_texto = venda["cliente"]
    else:
        cliente_texto = "Venda balcão (sem cliente)"

    st.markdown(f"**Cliente:** {cliente_texto}")
    st.markdown(f"**Forma de pagamento:** {rotular(venda['forma_pagamento'])}")
    st.markdown(f"**Registrada por:** {venda['usuario']}")
    st.markdown(f"**Data:** {_formatar_data(venda['data_venda'])}")
    st.markdown(
        f"**Status:** {badge(rotular(venda['status']), BADGE_STATUS_VENDA.get(venda['status'], 'cinza'))}",
        unsafe_allow_html=True,
    )

    linhas_itens = []
    for _, item in itens.iterrows():
        linhas_itens.append(
            [item["produto"], str(item["quantidade"]), f"R$ {item['preco_unitario']:.2f}", f"R$ {item['subtotal']:.2f}"]
        )
    tabela_html(["Produto", "Quantidade", "Preço unit.", "Subtotal"], linhas_itens)
    st.markdown(f"**Valor total: R$ {venda['valor_total']:.2f}**")


@st.dialog("Nova Venda", width="large")
def _dialog_nova_venda(usuario: dict):
    if CHAVE_ITENS_NOVA_VENDA not in st.session_state:
        st.session_state[CHAVE_ITENS_NOVA_VENDA] = []

    df_produtos = produto_service.listar(tipo="BALCAO", apenas_ativos=True)
    if df_produtos.empty:
        st.warning("Cadastre um produto de balcão em Cadastros antes de registrar uma venda.")
        if st.button("Fechar", use_container_width=True, key="_nova_venda_fechar_sem_produto"):
            st.rerun()
        return

    with st.container(height=520, border=False):
        df_clientes = cliente_service.listar()
        opcoes_cliente = {ID_SEM_CLIENTE: "Sem cliente (venda de balcão)"}
        for _, linha in df_clientes.iterrows():
            opcoes_cliente[int(linha["id"])] = linha["nome"]

        id_cliente_escolhido = st.selectbox(
            "Cliente",
            options=list(opcoes_cliente.keys()),
            format_func=lambda i: opcoes_cliente[i],
            key="_nova_venda_cliente",
        )
        if id_cliente_escolhido == ID_SEM_CLIENTE:
            id_cliente = None
        else:
            id_cliente = id_cliente_escolhido

        forma_pagamento = st.selectbox(
            "Forma de pagamento *", options=list(FORMAS_PAGAMENTO), format_func=rotular, key="_nova_venda_forma_pag"
        )

        st.markdown("##### Adicionar item")
        opcoes_produto = {
            int(linha["id"]): f"{linha['nome']} (estoque: {int(linha['estoque_atual'])})" for _, linha in df_produtos.iterrows()
        }

        col_produto, col_qtd, col_preco, col_add = st.columns([3, 1, 1, 1])
        with col_produto:
            id_produto_novo = st.selectbox(
                "Produto",
                options=list(opcoes_produto.keys()),
                format_func=lambda i: opcoes_produto[i],
                key="_nova_venda_produto",
                label_visibility="collapsed",
            )
        produto_escolhido = df_produtos[df_produtos["id"] == id_produto_novo].iloc[0]
        preco_produto = float(produto_escolhido["preco_venda"])
        with col_qtd:
            quantidade_nova = st.number_input(
                "Qtd",
                min_value=1,
                max_value=max(int(produto_escolhido["estoque_atual"]), 1),
                step=1,
                value=1,
                key="_nova_venda_qtd",
                label_visibility="collapsed",
            )
        with col_preco:
            # Preço unitário travado no preço de venda cadastrado do produto —
            # apenas leitura/informativo, não editável pelo usuário.
            st.number_input(
                "Preço unit.",
                value=preco_produto,
                disabled=True,
                key="_nova_venda_preco_exibicao",
                label_visibility="collapsed",
            )
        with col_add:
            if st.button("Adicionar", icon=":material/add:", use_container_width=True, key="_nova_venda_add"):
                # Não chama st.rerun() aqui: isso fecharia o modal. O próprio
                # clique do botão já dispara um rerun natural do Streamlit, que
                # redesenha este diálogo (ainda aberto) com o item novo.
                if quantidade_nova > int(produto_escolhido["estoque_atual"]):
                    st.error(f"Estoque insuficiente de \"{produto_escolhido['nome']}\".")
                else:
                    st.session_state[CHAVE_ITENS_NOVA_VENDA].append(
                        {
                            "id_produto": int(id_produto_novo),
                            "nome_produto": produto_escolhido["nome"],
                            "quantidade": int(quantidade_nova),
                            "preco_unitario": preco_produto,
                        }
                    )

        itens = st.session_state[CHAVE_ITENS_NOVA_VENDA]
        valor_total = 0.0

        if itens:
            st.markdown("##### Itens da venda")
            for indice, item in enumerate(itens):
                subtotal = item["quantidade"] * item["preco_unitario"]
                valor_total += subtotal
                col_desc, col_sub, col_remover = st.columns([5, 2, 1])
                with col_desc:
                    st.write(f"{item['nome_produto']} — {item['quantidade']} x R$ {item['preco_unitario']:.2f}")
                with col_sub:
                    st.write(f"R$ {subtotal:.2f}")
                with col_remover:
                    if st.button("", icon=":material/close:", key=f"_nova_venda_remover_{indice}", help="Remover item"):
                        st.session_state[CHAVE_ITENS_NOVA_VENDA].pop(indice)
            st.markdown(f"**Valor total: R$ {valor_total:.2f}**")
        else:
            st.caption("Nenhum item adicionado ainda.")

    col_confirmar, col_cancelar = st.columns(2)
    with col_confirmar:
        confirmar = st.button(
            "Registrar venda", type="primary", use_container_width=True, key="_nova_venda_confirmar"
        )
    with col_cancelar:
        cancelar = st.button("Cancelar", use_container_width=True, key="_nova_venda_cancelar")

    if confirmar:
        sucesso, mensagem = venda_service.criar_venda(
            id_cliente, usuario["id"], forma_pagamento, st.session_state[CHAVE_ITENS_NOVA_VENDA]
        )
        if sucesso:
            st.session_state[CHAVE_ITENS_NOVA_VENDA] = []
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.session_state[CHAVE_ITENS_NOVA_VENDA] = []
        st.rerun()
