"""Página: Financeiro — tabela unificada de `lancamentos_financeiros`.

Segue o mesmo layout das demais páginas (banner, cards de KPI, filtros e
tabela com badges e coluna Ações). Este módulo NÃO cria lançamentos a
partir de Compras, Vendas ou Encomendas — isso já acontece dentro da
própria transação de cada uma dessas operações (ver
`services/compra_service.py`, `services/venda_service.py` e
`services/encomenda_service.py`, que gravam o lançamento junto com o
cabeçalho da operação de origem). Aqui o usuário apenas:

1. Acompanha, filtra e confere todos os lançamentos (receitas e despesas,
   de qualquer origem) em um único lugar;
2. Dá baixa em lançamentos PENDENTES (escolhendo a forma de pagamento em
   um modal `@st.dialog`, o que grava `status='PAGO'` e
   `data_pagamento=NOW()`, respeitando `chk_financeiro_pago`);
3. Lança despesas fixas manuais (`origem='MANUAL'`,
   `categoria='DESPESA_FIXA'`), já pagas ou a pagar.

Nenhum valor cru do banco é exibido na tela (sempre traduzido por
`utils.formatters.rotular`).
"""

import streamlit as st

from services import financeiro_service
from ui.components import (
    badge,
    banner,
    botao_novo,
    card_metrica,
    cartao,
    definir_mensagem_pendente,
    tabela_acoes,
    topo,
)
from utils.formatters import rotular

BADGE_STATUS_FINANCEIRO = {
    "PENDENTE": "amarelo",
    "PAGO": "verde",
    "CANCELADO": "rosa",
}

CHAVE_LANCAMENTO_BAIXA = "_floria_lancamento_em_baixa"


def _formatar_data(valor) -> str:
    if valor is None:
        return "—"
    elif hasattr(valor, "strftime"):
        return valor.strftime("%d/%m/%Y")
    else:
        return str(valor)


def renderizar(usuario: dict):
    topo("Financeiro")
    banner(
        "Financeiro",
        "Receitas, despesas e o fluxo de caixa da floricultura",
        eyebrow="GESTÃO FINANCEIRA",
        icone_eyebrow="bi-wallet2",
    )

    kpis = financeiro_service.obter_kpis()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        card_metrica(
            "Total de Receitas (Pagas)",
            f"R$ {kpis['receitas_pagas']:.2f}",
            icone="bi-arrow-down-circle",
            cor="verde-escuro",
        )
    with col2:
        card_metrica(
            "Total de Despesas (Pagas)",
            f"R$ {kpis['despesas_pagas']:.2f}",
            icone="bi-arrow-up-circle",
            cor="rosa",
        )
    with col3:
        saldo = kpis["saldo_atual"]
        if saldo < 0:
            card_metrica("Saldo Atual", f"R$ {saldo:.2f}", icone="bi-cash-stack", cor="rosa", rodape="Despesas superam receitas", aviso=True)
        else:
            card_metrica("Saldo Atual", f"R$ {saldo:.2f}", icone="bi-cash-stack", cor="verde")
    with col4:
        card_metrica(
            "Total a Receber (Pendente)",
            f"R$ {kpis['a_receber']:.2f}",
            icone="bi-hourglass-split",
            cor="amarelo",
        )

    if botao_novo("Nova Despesa", "despesa"):
        _dialog_nova_despesa(usuario)

    with cartao("Lançamentos Financeiros", "Consulte, filtre e gerencie as receitas e despesas da floricultura."):
        col_tipo, col_status, col_origem = st.columns(3)
        with col_tipo:
            opcoes_tipo = ["Todos", "RECEITA", "DESPESA"]
            filtro_tipo = st.selectbox(
                "Tipo",
                options=opcoes_tipo,
                format_func=lambda t: "Todos os tipos" if t == "Todos" else rotular(t),
                key="filtro_tipo_financeiro",
                label_visibility="collapsed",
            )
        with col_status:
            opcoes_status = ["Todos", "PENDENTE", "PAGO", "CANCELADO"]
            filtro_status = st.selectbox(
                "Status",
                options=opcoes_status,
                format_func=lambda s: "Todos os status" if s == "Todos" else rotular(s),
                key="filtro_status_financeiro",
                label_visibility="collapsed",
            )
        with col_origem:
            opcoes_origem = ["Todos", "COMPRA", "VENDA", "ENCOMENDA", "MANUAL"]
            filtro_origem = st.selectbox(
                "Origem",
                options=opcoes_origem,
                format_func=lambda o: "Todas as origens" if o == "Todos" else rotular(o),
                key="filtro_origem_financeiro",
                label_visibility="collapsed",
            )

        tipo_param = None if filtro_tipo == "Todos" else filtro_tipo
        status_param = None if filtro_status == "Todos" else filtro_status
        origem_param = None if filtro_origem == "Todos" else filtro_origem

        df_lancamentos = financeiro_service.listar(tipo_param, status_param, origem_param)

        linhas = []
        for _, linha in df_lancamentos.iterrows():
            lancamento_dict = linha.to_dict()
            status_badge = badge(rotular(linha["status"]), BADGE_STATUS_FINANCEIRO.get(linha["status"], "cinza"))

            if linha["status"] == "PAGO":
                data_exibida = _formatar_data(linha["data_pagamento"])
            else:
                data_exibida = _formatar_data(linha["data_vencimento"])

            acoes = []
            if linha["status"] == "PENDENTE":
                acoes.append(
                    {
                        "icone": ":material/price_check:",
                        "ajuda": "Dar baixa / Marcar como pago",
                        "ao_clicar": lambda lid=lancamento_dict["id"]: _abrir_dialog_baixa(lid),
                    }
                )

            linhas.append(
                {
                    "chave": lancamento_dict["id"],
                    "valores": [
                        linha["descricao"],
                        rotular(linha["tipo"]),
                        rotular(linha["categoria"]),
                        rotular(linha["origem"]),
                        f"R$ {linha['valor']:.2f}",
                        data_exibida,
                        status_badge,
                    ],
                    "acoes": acoes,
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Descrição", "Tipo", "Categoria", "Origem", "Valor", "Data", "Status"],
            [3, 1, 2, 1, 1, 1, 1],
            linhas,
            chave_tabela="financeiro",
            rodape=f"Mostrando {total} de {total} lançamentos",
        )


def _abrir_dialog_baixa(lancamento_id: int):
    st.session_state[CHAVE_LANCAMENTO_BAIXA] = lancamento_id
    _dialog_dar_baixa()


@st.dialog("Dar Baixa / Marcar como Pago")
def _dialog_dar_baixa():
    lancamento_id = st.session_state.get(CHAVE_LANCAMENTO_BAIXA)
    if lancamento_id is None:
        st.write("Nenhum lançamento selecionado.")
        return

    lancamento = financeiro_service.obter_lancamento(lancamento_id)
    if lancamento is None or lancamento["status"] != "PENDENTE":
        st.warning("Este lançamento não está mais pendente.")
        if st.button("Fechar", use_container_width=True, key="_baixa_fechar_invalido"):
            st.session_state[CHAVE_LANCAMENTO_BAIXA] = None
            st.rerun()
        return

    st.markdown(f"**Descrição:** {lancamento['descricao']}")
    st.markdown(f"**Valor:** R$ {lancamento['valor']:.2f}")
    st.markdown(f"**Vencimento:** {_formatar_data(lancamento['data_vencimento'])}")

    forma_pagamento = st.selectbox(
        "Forma de pagamento *",
        options=list(financeiro_service.FORMAS_PAGAMENTO),
        format_func=rotular,
        key="_baixa_forma_pagamento",
    )

    col_confirmar, col_cancelar = st.columns(2)
    with col_confirmar:
        confirmar = st.button("Confirmar pagamento", type="primary", use_container_width=True, key="_baixa_confirmar")
    with col_cancelar:
        cancelar = st.button("Cancelar", use_container_width=True, key="_baixa_cancelar")

    if confirmar:
        sucesso, mensagem = financeiro_service.dar_baixa(lancamento_id, forma_pagamento)
        st.session_state[CHAVE_LANCAMENTO_BAIXA] = None
        if sucesso:
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.session_state[CHAVE_LANCAMENTO_BAIXA] = None
        st.rerun()


@st.dialog("Nova Despesa")
def _dialog_nova_despesa(usuario: dict):
    descricao = st.text_input("Descrição *", key="_nova_despesa_descricao", placeholder="Ex.: Aluguel, energia, água...")
    valor = st.number_input("Valor (R$) *", min_value=0.0, step=1.0, value=0.0, key="_nova_despesa_valor")

    st.caption("Categoria: Despesa Fixa — origem: Manual")

    situacao_pagamento = st.radio(
        "Situação do pagamento",
        options=["PENDENTE", "PAGO"],
        format_func=rotular,
        horizontal=True,
        key="_nova_despesa_status_pag",
    )

    if situacao_pagamento == "PAGO":
        forma_pagamento = st.selectbox(
            "Forma de pagamento *",
            options=list(financeiro_service.FORMAS_PAGAMENTO),
            format_func=rotular,
            key="_nova_despesa_forma_pag",
        )
    else:
        forma_pagamento = None
        st.caption("A despesa ficará pendente até que seja dada baixa na tabela.")

    col_confirmar, col_cancelar = st.columns(2)
    with col_confirmar:
        confirmar = st.button("Registrar despesa", type="primary", use_container_width=True, key="_nova_despesa_confirmar")
    with col_cancelar:
        cancelar = st.button("Cancelar", use_container_width=True, key="_nova_despesa_cancelar")

    if confirmar:
        sucesso, mensagem = financeiro_service.criar_despesa_manual(
            usuario["id"],
            descricao,
            valor,
            situacao_pagamento == "PAGO",
            forma_pagamento,
        )
        if sucesso:
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.rerun()
