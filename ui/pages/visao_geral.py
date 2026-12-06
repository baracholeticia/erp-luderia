"""Página: Visão Geral (dashboard inicial / home operacional).

Resumo simples do dia a dia da floricultura: cards de resumo financeiro do
mês, encomendas previstas para hoje, alertas de estoque baixo e as últimas
movimentações de estoque. O módulo de BI com gráficos (2ª VA) ainda não
entra aqui — o objetivo desta página é dar, de forma rápida, a mesma visão
que um atendente teria ao abrir o sistema pela manhã.
"""

import streamlit as st

from services import encomenda_service, estoque_service, financeiro_service, produto_service
from ui.components import badge, banner, card_metrica, cartao, tabela_html, topo
from utils.formatters import rotular

BADGE_STATUS_ENCOMENDA = {
    "AGENDADA": "rosa",
    "EM_MONTAGEM": "amarelo",
    "ENTREGUE": "verde",
    "CANCELADA": "cinza",
}

BADGE_MOVIMENTO_TIPO = {
    "ENTRADA": "verde",
    "SAIDA": "rosa",
}

BADGE_ORIGEM = {
    "COMPRA": "verde",
    "VENDA": "amarelo",
    "ENCOMENDA": "verde-escuro",
    "PERDA": "rosa",
    "AJUSTE": "cinza",
}


def _formatar_hora(valor) -> str:
    if hasattr(valor, "strftime"):
        return valor.strftime("%H:%M")
    else:
        return str(valor)


def renderizar():
    topo("Visão Geral")
    banner(
        "Visão Geral",
        "Resumo rápido da floricultura hoje",
        eyebrow="PAINEL PRINCIPAL",
        icone_eyebrow="bi-speedometer2",
    )

    _renderizar_cards_resumo_mes()
    st.markdown("<br>", unsafe_allow_html=True)

    col_encomendas, col_estoque = st.columns(2)
    with col_encomendas:
        _renderizar_encomendas_hoje()
    with col_estoque:
        _renderizar_alertas_estoque()

    st.markdown("<br>", unsafe_allow_html=True)
    _renderizar_ultimas_movimentacoes()


def _renderizar_cards_resumo_mes():
    resumo_mes = financeiro_service.obter_resumo_mes()
    produtos_estoque_baixo = len(produto_service.listar_estoque_baixo())
    encomendas_hoje = len(encomenda_service.listar_hoje())

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        card_metrica(
            "Receitas do Mês",
            f"R$ {resumo_mes['receitas_mes']:.2f}",
            icone="bi-arrow-down-circle",
            cor="verde-escuro",
            rodape="Lançamentos já pagos",
        )

    with col2:
        card_metrica(
            "Despesas do Mês",
            f"R$ {resumo_mes['despesas_mes']:.2f}",
            icone="bi-arrow-up-circle",
            cor="rosa",
            rodape="Lançamentos já pagos",
        )

    with col3:
        saldo_mes = resumo_mes["saldo_mes"]
        if saldo_mes < 0:
            card_metrica(
                "Saldo do Mês",
                f"R$ {saldo_mes:.2f}",
                icone="bi-cash-stack",
                cor="rosa",
                rodape="Despesas superam receitas",
                aviso=True,
            )
        else:
            card_metrica("Saldo do Mês", f"R$ {saldo_mes:.2f}", icone="bi-cash-stack", cor="verde")

    with col4:
        if produtos_estoque_baixo > 0:
            card_metrica(
                "Estoque Baixo",
                str(produtos_estoque_baixo),
                icone="bi-exclamation-triangle",
                cor="amarelo",
                rodape="Verifique o módulo de Estoque",
                aviso=True,
            )
        else:
            card_metrica(
                "Estoque Baixo",
                "0",
                icone="bi-exclamation-triangle",
                cor="amarelo",
                rodape="Tudo dentro do esperado",
            )

    st.caption(f"Encomendas previstas para hoje: {encomendas_hoje}")


def _renderizar_encomendas_hoje():
    with cartao("Encomendas de Hoje", "Entregas e retiradas previstas para o dia"):
        df_encomendas = encomenda_service.listar_hoje()

        linhas = []
        for _, linha in df_encomendas.iterrows():
            status_badge = badge(rotular(linha["status"]), BADGE_STATUS_ENCOMENDA.get(linha["status"], "cinza"))
            linhas.append(
                [
                    _formatar_hora(linha["data_entrega"]),
                    linha["cliente"],
                    rotular(linha["tipo_entrega"]),
                    status_badge,
                ]
            )

        total = len(linhas)
        tabela_html(
            ["Horário", "Cliente", "Tipo", "Status"],
            linhas,
            rodape=f"Mostrando {total} de {total} encomendas de hoje",
        )


def _renderizar_alertas_estoque():
    with cartao("Alertas de Estoque", "Produtos no ou abaixo do estoque mínimo"):
        df_produtos = produto_service.listar_estoque_baixo()

        linhas = []
        for _, linha in df_produtos.iterrows():
            linhas.append(
                [
                    linha["nome"],
                    rotular(linha["tipo"]),
                    str(linha["estoque_atual"]),
                    str(linha["estoque_minimo"]),
                    badge("Estoque baixo", "amarelo"),
                ]
            )

        total = len(linhas)
        tabela_html(
            ["Produto", "Tipo", "Atual", "Mínimo", "Situação"],
            linhas,
            rodape=f"Mostrando {total} de {total} produtos em alerta",
        )


def _renderizar_ultimas_movimentacoes():
    with cartao("Últimas Movimentações de Estoque", "As 8 movimentações mais recentes"):
        df_historico = estoque_service.listar_historico().head(8)

        linhas = []
        for _, linha in df_historico.iterrows():
            tipo_badge = badge(rotular(linha["tipo"]), BADGE_MOVIMENTO_TIPO.get(linha["tipo"], "cinza"))
            origem_badge = badge(rotular(linha["origem"]), BADGE_ORIGEM.get(linha["origem"], "cinza"))
            linhas.append(
                [
                    str(linha["data_hora"])[:16],
                    linha["produto"],
                    tipo_badge,
                    str(linha["quantidade"]),
                    origem_badge,
                    linha["usuario"],
                ]
            )

        total = len(linhas)
        tabela_html(
            ["Data/Hora", "Produto", "Tipo", "Quantidade", "Origem", "Usuário"],
            linhas,
            rodape=f"Mostrando {total} de {total} movimentações recentes",
        )
