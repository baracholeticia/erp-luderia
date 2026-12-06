"""Página: Visão Geral (dashboard inicial)."""

import streamlit as st

from database.connection import run_query
from ui.components import banner, card_metrica, topo


def renderizar():
    topo("Visão Geral")
    banner(
        "Visão Geral",
        "Resumo rápido da floricultura hoje",
        eyebrow="PAINEL PRINCIPAL",
        icone_eyebrow="bi-speedometer2",
    )

    total_produtos = run_query("SELECT COUNT(*) AS total FROM produtos WHERE ativo = TRUE").iloc[0]["total"]
    produtos_estoque_baixo = run_query(
        "SELECT COUNT(*) AS total FROM produtos WHERE estoque_atual <= estoque_minimo"
    ).iloc[0]["total"]
    vendas_hoje = run_query(
        "SELECT COUNT(*) AS total, COALESCE(SUM(valor_total), 0) AS soma FROM vendas "
        "WHERE status = 'CONCLUIDA' AND data_venda::date = CURRENT_DATE"
    ).iloc[0]
    encomendas_abertas = run_query(
        "SELECT COUNT(*) AS total FROM encomendas WHERE status IN ('AGENDADA', 'EM_MONTAGEM')"
    ).iloc[0]["total"]

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        card_metrica(
            "Produtos ativos",
            str(total_produtos),
            icone="bi-box-seam",
            cor="verde-escuro",
            rodape="Cadastrados no sistema",
        )

    with col2:
        if produtos_estoque_baixo > 0:
            card_metrica(
                "Estoque baixo",
                str(produtos_estoque_baixo),
                icone="bi-exclamation-triangle",
                cor="rosa",
                rodape="Verifique o módulo de Estoque",
                aviso=True,
            )
        else:
            card_metrica(
                "Estoque baixo",
                "0",
                icone="bi-exclamation-triangle",
                cor="rosa",
                rodape="Tudo dentro do esperado",
            )

    with col3:
        card_metrica(
            "Vendas de hoje",
            str(vendas_hoje["total"]),
            icone="bi-cash-coin",
            cor="amarelo",
            rodape=f"R$ {vendas_hoje['soma']:.2f}",
        )

    with col4:
        card_metrica(
            "Encomendas em aberto",
            str(encomendas_abertas),
            icone="bi-flower1",
            cor="verde",
            rodape="Agendadas ou em montagem",
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("Os módulos de Encomendas, Vendas, Compras e Financeiro serão implementados nas próximas etapas.")
