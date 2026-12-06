"""Página: Encomendas — módulo operacional de pedidos de buquês e arranjos.

Segue o layout do protótipo: banner, 4 cards de resumo, filtros e tabela
com badges e coluna Ações (ver detalhes / avançar status / cancelar). Uma
encomenda sempre grava, na mesma transação, o cabeçalho, os itens (apenas
insumos de buquê), a saída no estoque e uma receita PENDENTE em Financeiro
(ver `services/encomenda_service.py`). A regra de `chk_encomendas_entrega`
(retirada → sem taxa de entrega / sem endereço; entrega → endereço
obrigatório) é aplicada no service antes de qualquer gravação. Toda ação que
muda o estado de uma encomenda (avançar status ou cancelar) passa por um
modal de confirmação. O preço unitário do insumo é sempre o `preco_venda`
cadastrado do produto — somente a quantidade é editável. Nenhum valor cru
do banco é exibido na tela (sempre traduzido por `utils.formatters.rotular`).
"""

from datetime import date, datetime

import streamlit as st

from services import cliente_service, encomenda_service, produto_service
from ui.components import (
    abrir_detalhes,
    badge,
    banner,
    botao_novo,
    card_metrica,
    cartao,
    confirmar_acao,
    definir_mensagem_pendente,
    tabela_acoes,
    tabela_html,
    topo,
)
from utils.formatters import rotular

CHAVE_ITENS_NOVA_ENCOMENDA = "_floria_itens_nova_encomenda"

BADGE_STATUS_ENCOMENDA = {
    "AGENDADA": "rosa",
    "EM_MONTAGEM": "amarelo",
    "ENTREGUE": "verde",
    "CANCELADA": "cinza",
}

PROXIMO_STATUS = {
    "AGENDADA": "EM_MONTAGEM",
    "EM_MONTAGEM": "ENTREGUE",
}


def _formatar_data(valor) -> str:
    if hasattr(valor, "strftime"):
        return valor.strftime("%d/%m/%Y %H:%M")
    else:
        return str(valor)


def renderizar(usuario: dict):
    topo("Encomendas")
    banner(
        "Encomendas",
        "Pedidos de buquês e arranjos sob encomenda",
        eyebrow="GESTÃO OPERACIONAL",
        icone_eyebrow="bi-flower1",
    )

    metricas = encomenda_service.obter_metricas_dashboard()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        card_metrica("Encomendas Hoje", str(metricas["hoje"]), icone="bi-calendar-event", cor="verde-escuro")
    with col2:
        card_metrica("Em Montagem", str(metricas["em_montagem"]), icone="bi-scissors", cor="amarelo")
    with col3:
        card_metrica("Entregues no Mês", str(metricas["entregues_mes"]), icone="bi-check-circle", cor="verde")
    with col4:
        card_metrica("A Receber", f"R$ {metricas['a_receber']:.2f}", icone="bi-cash-coin", cor="rosa")

    if botao_novo("Nova Encomenda", "encomenda"):
        _dialog_nova_encomenda(usuario)

    with cartao("Encomendas", "Consulte, acompanhe e gerencie as encomendas de buquês."):
        col_busca, col_status = st.columns([2, 1])
        with col_busca:
            termo_busca = st.text_input(
                "Buscar cliente",
                key="busca_encomendas",
                label_visibility="collapsed",
                placeholder="Buscar por cliente...",
            )
        with col_status:
            opcoes_status = ["Todos", "AGENDADA", "EM_MONTAGEM", "ENTREGUE", "CANCELADA"]
            filtro_status = st.selectbox(
                "Status",
                options=opcoes_status,
                format_func=lambda s: "Todos" if s == "Todos" else rotular(s),
                key="filtro_status_encomendas",
                label_visibility="collapsed",
            )

        if filtro_status == "Todos":
            status_param = None
        else:
            status_param = filtro_status

        df_encomendas = encomenda_service.listar(termo_busca if termo_busca else None, status_param)

        linhas = []
        for _, linha in df_encomendas.iterrows():
            encomenda_dict = linha.to_dict()
            status_badge = badge(rotular(linha["status"]), BADGE_STATUS_ENCOMENDA.get(linha["status"], "cinza"))

            acoes = [
                {
                    "icone": ":material/visibility:",
                    "ajuda": "Ver detalhes",
                    "ao_clicar": lambda eid=encomenda_dict["id"]: _abrir_detalhes_encomenda(eid),
                }
            ]
            if linha["status"] in PROXIMO_STATUS:
                proximo = PROXIMO_STATUS[linha["status"]]
                acoes.append(
                    {
                        "icone": ":material/arrow_forward:",
                        "ajuda": "Avançar status",
                        "ao_clicar": lambda eid=encomenda_dict["id"], atual=linha["status"], prox=proximo: confirmar_acao(
                            f"Avançar a encomenda #{eid} de {rotular(atual)} para {rotular(prox)}?",
                            encomenda_service.avancar_status,
                            (eid,),
                            texto_botao="Avançar status",
                        ),
                    }
                )
                acoes.append(
                    {
                        "icone": ":material/cancel:",
                        "ajuda": "Cancelar encomenda",
                        "ao_clicar": lambda eid=encomenda_dict["id"], uid=usuario["id"]: confirmar_acao(
                            f"Cancelar a encomenda #{eid}? Os insumos voltam ao estoque e o lançamento financeiro é cancelado.",
                            encomenda_service.cancelar_encomenda,
                            (eid, uid),
                            texto_botao="Cancelar encomenda",
                        ),
                    }
                )

            linhas.append(
                {
                    "chave": encomenda_dict["id"],
                    "valores": [
                        f"#{encomenda_dict['id']}",
                        linha["cliente"],
                        _formatar_data(linha["data_entrega"]),
                        rotular(linha["tipo_entrega"]),
                        f"R$ {linha['valor_total']:.2f}",
                        status_badge,
                    ],
                    "acoes": acoes,
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Encomenda", "Cliente", "Entrega", "Tipo", "Valor total", "Status"],
            [1, 3, 2, 2, 2, 2],
            linhas,
            chave_tabela="encomendas",
            rodape=f"Mostrando {total} de {total} encomendas",
        )


def _abrir_detalhes_encomenda(encomenda_id: int):
    encomenda, itens = encomenda_service.obter_detalhada(encomenda_id)
    if encomenda is None:
        return
    abrir_detalhes(f"Encomenda #{encomenda_id}", lambda: _renderizar_detalhes_encomenda(encomenda, itens))


def _renderizar_detalhes_encomenda(encomenda: dict, itens):
    st.markdown(f"**Cliente:** {encomenda['cliente']}")
    st.markdown(f"**Arranjo:** {encomenda['descricao_arranjo']}")

    if isinstance(encomenda["mensagem_cartao"], str) and encomenda["mensagem_cartao"].strip() != "":
        st.markdown(f"**Mensagem do cartão:** {encomenda['mensagem_cartao']}")

    st.markdown(f"**Tipo de entrega:** {rotular(encomenda['tipo_entrega'])}")

    if encomenda["tipo_entrega"] == "ENTREGA":
        st.markdown(f"**Endereço de entrega:** {encomenda['endereco_entrega']}")

    st.markdown(f"**Data de entrega:** {_formatar_data(encomenda['data_entrega'])}")
    st.markdown(f"**Registrada por:** {encomenda['usuario']}")
    st.markdown(
        f"**Status:** {badge(rotular(encomenda['status']), BADGE_STATUS_ENCOMENDA.get(encomenda['status'], 'cinza'))}",
        unsafe_allow_html=True,
    )

    linhas_itens = []
    for _, item in itens.iterrows():
        linhas_itens.append(
            [item["produto"], str(item["quantidade"]), f"R$ {item['preco_unitario']:.2f}", f"R$ {item['subtotal']:.2f}"]
        )
    tabela_html(["Insumo", "Quantidade", "Preço unit.", "Subtotal"], linhas_itens)

    st.markdown(f"Taxa de montagem: R$ {encomenda['taxa_montagem']:.2f}")
    st.markdown(f"Taxa de entrega: R$ {encomenda['taxa_entrega']:.2f}")
    st.markdown(f"**Valor total: R$ {encomenda['valor_total']:.2f}**")


@st.dialog("Nova Encomenda", width="large")
def _dialog_nova_encomenda(usuario: dict):
    if CHAVE_ITENS_NOVA_ENCOMENDA not in st.session_state:
        st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA] = []

    df_clientes = cliente_service.listar()
    if df_clientes.empty:
        st.warning("Cadastre um cliente em Cadastros antes de registrar uma encomenda.")
        if st.button("Fechar", use_container_width=True, key="_nova_encomenda_fechar_sem_cliente"):
            st.rerun()
        return

    with st.container(height=520, border=False):
        opcoes_cliente = {int(linha["id"]): linha["nome"] for _, linha in df_clientes.iterrows()}
        id_cliente = st.selectbox(
            "Cliente *", options=list(opcoes_cliente.keys()), format_func=lambda i: opcoes_cliente[i], key="_nova_encomenda_cliente"
        )
        cliente_escolhido = df_clientes[df_clientes["id"] == id_cliente].iloc[0]
        if isinstance(cliente_escolhido["endereco"], str) and cliente_escolhido["endereco"].strip() != "":
            endereco_cliente = cliente_escolhido["endereco"]
        else:
            endereco_cliente = None

        descricao_arranjo = st.text_area("Descrição do arranjo *", key="_nova_encomenda_descricao", height=80)
        mensagem_cartao = st.text_area("Mensagem do cartão", key="_nova_encomenda_mensagem", height=68)

        col_data, col_hora = st.columns(2)
        with col_data:
            data_escolhida = st.date_input("Data de entrega *", value=date.today(), key="_nova_encomenda_data")
        with col_hora:
            hora_escolhida = st.time_input("Horário de entrega *", key="_nova_encomenda_hora")

        tipo_entrega = st.radio(
            "Tipo de entrega *",
            options=["RETIRADA", "ENTREGA"],
            format_func=rotular,
            horizontal=True,
            key="_nova_encomenda_tipo_entrega",
        )

        if tipo_entrega == "ENTREGA":
            if endereco_cliente:
                valor_inicial_endereco = endereco_cliente
            else:
                valor_inicial_endereco = ""
            endereco_entrega = st.text_input(
                "Endereço de entrega *", value=valor_inicial_endereco, key=f"_nova_encomenda_endereco_{id_cliente}"
            )
        else:
            endereco_entrega = None
            st.caption("Retirada na loja — sem taxa de entrega.")

        col_montagem, col_entrega = st.columns(2)
        with col_montagem:
            taxa_montagem = st.number_input(
                "Taxa de montagem (R$)", min_value=0.0, step=1.0, value=0.0, key="_nova_encomenda_taxa_montagem"
            )
        with col_entrega:
            if tipo_entrega == "ENTREGA":
                taxa_entrega = st.number_input(
                    "Taxa de entrega (R$)", min_value=0.0, step=1.0, value=0.0, key="_nova_encomenda_taxa_entrega"
                )
            else:
                st.number_input(
                    "Taxa de entrega (R$)",
                    min_value=0.0,
                    step=1.0,
                    value=0.0,
                    disabled=True,
                    key="_nova_encomenda_taxa_entrega_desabilitada",
                )
                taxa_entrega = 0.0

        st.markdown("##### Adicionar insumo")
        df_produtos = produto_service.listar(tipo="INSUMO_BUQUE", apenas_ativos=True)
        if df_produtos.empty:
            st.warning("Cadastre um insumo de buquê em Cadastros antes de registrar uma encomenda.")
        else:
            opcoes_produto = {
                int(linha["id"]): f"{linha['nome']} (estoque: {int(linha['estoque_atual'])})" for _, linha in df_produtos.iterrows()
            }

            col_produto, col_qtd, col_preco, col_add = st.columns([3, 1, 1, 1])
            with col_produto:
                id_produto_novo = st.selectbox(
                    "Insumo",
                    options=list(opcoes_produto.keys()),
                    format_func=lambda i: opcoes_produto[i],
                    key="_nova_encomenda_produto",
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
                    key="_nova_encomenda_qtd",
                    label_visibility="collapsed",
                )
            with col_preco:
                # Preço unitário travado no preço de venda cadastrado do produto
                # — apenas leitura/informativo, não editável pelo usuário.
                st.number_input(
                    "Preço unit.",
                    value=preco_produto,
                    disabled=True,
                    key="_nova_encomenda_preco_exibicao",
                    label_visibility="collapsed",
                )
            with col_add:
                if st.button("Adicionar", icon=":material/add:", use_container_width=True, key="_nova_encomenda_add"):
                    # Não chama st.rerun() aqui: isso fecharia o modal. O próprio
                    # clique do botão já dispara um rerun natural do Streamlit,
                    # que redesenha este diálogo (ainda aberto) com o item novo.
                    if quantidade_nova > int(produto_escolhido["estoque_atual"]):
                        st.error(f"Estoque insuficiente de \"{produto_escolhido['nome']}\".")
                    else:
                        st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA].append(
                            {
                                "id_produto": int(id_produto_novo),
                                "nome_produto": produto_escolhido["nome"],
                                "quantidade": int(quantidade_nova),
                                "preco_unitario": preco_produto,
                            }
                        )

        itens = st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA]
        valor_itens = 0.0

        if itens:
            st.markdown("##### Insumos do buquê")
            for indice, item in enumerate(itens):
                subtotal = item["quantidade"] * item["preco_unitario"]
                valor_itens += subtotal
                col_desc, col_sub, col_remover = st.columns([5, 2, 1])
                with col_desc:
                    st.write(f"{item['nome_produto']} — {item['quantidade']} x R$ {item['preco_unitario']:.2f}")
                with col_sub:
                    st.write(f"R$ {subtotal:.2f}")
                with col_remover:
                    if st.button("", icon=":material/close:", key=f"_nova_encomenda_remover_{indice}", help="Remover item"):
                        st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA].pop(indice)
        else:
            st.caption("Nenhum insumo adicionado ainda.")

        valor_total = valor_itens + taxa_montagem + taxa_entrega
        st.markdown(f"**Valor total: R$ {valor_total:.2f}** (insumos + montagem + entrega)")

    col_confirmar, col_cancelar = st.columns(2)
    with col_confirmar:
        confirmar = st.button(
            "Registrar encomenda", type="primary", use_container_width=True, key="_nova_encomenda_confirmar"
        )
    with col_cancelar:
        cancelar = st.button("Cancelar", use_container_width=True, key="_nova_encomenda_cancelar")

    if confirmar:
        data_entrega_completa = datetime.combine(data_escolhida, hora_escolhida)
        sucesso, mensagem = encomenda_service.criar_encomenda(
            id_cliente,
            usuario["id"],
            descricao_arranjo,
            mensagem_cartao if mensagem_cartao else None,
            tipo_entrega,
            endereco_entrega,
            endereco_cliente,
            data_entrega_completa,
            taxa_montagem,
            taxa_entrega,
            st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA],
        )
        if sucesso:
            st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA] = []
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.session_state[CHAVE_ITENS_NOVA_ENCOMENDA] = []
        st.rerun()
