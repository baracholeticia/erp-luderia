"""Página: Estoque.

- Abas para filtrar: Todos, Balcão (BALCAO) e Insumos de Buquê (INSUMO_BUQUE).
- Destaque visual para itens com estoque_atual <= estoque_minimo.
- Formulário para Registrar Perda / Descarte (SAIDA, origem = 'PERDA').
- Tabela de histórico completo de movimentacoes_estoque.
"""

import streamlit as st

from services import estoque_service, produto_service
from ui.components import banner, badge, cartao, mensagem_resultado, tabela_html, topo

BADGE_TIPO = {
    "BALCAO": "verde",
    "INSUMO_BUQUE": "rosa",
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


def renderizar(usuario: dict):
    topo("Estoque")
    banner(
        "Controle de Estoque",
        "Produtos de balcão e insumos de buquê em um só lugar",
        eyebrow="GESTÃO DE ESTOQUE",
        icone_eyebrow="bi-box-seam",
    )

    aba_todos, aba_balcao, aba_insumos, aba_perda, aba_historico = st.tabs(
        ["Todos", "Balcão (BALCAO)", "Insumos de Buquê (INSUMO_BUQUE)", "Registrar Perda/Descarte", "Histórico"]
    )

    with aba_todos:
        _renderizar_lista_estoque(tipo=None)

    with aba_balcao:
        _renderizar_lista_estoque(tipo="BALCAO")

    with aba_insumos:
        _renderizar_lista_estoque(tipo="INSUMO_BUQUE")

    with aba_perda:
        _renderizar_registrar_perda(usuario)

    with aba_historico:
        _renderizar_historico()


def _renderizar_lista_estoque(tipo: str | None):
    with cartao("Produtos em estoque", "Acompanhe quantidades e alertas de reposição."):
        termo_busca = st.text_input(
            "Buscar produto",
            key=f"busca_estoque_{tipo}",
            label_visibility="collapsed",
            placeholder="Buscar produto...",
        )
        df_produtos = estoque_service.listar_produtos_estoque(tipo=tipo, termo_busca=termo_busca or None)

        colunas = ["Produto", "Categoria", "Tipo", "Estoque atual", "Estoque mínimo", "Situação"]
        linhas = []

        for _, linha in df_produtos.iterrows():
            estoque_baixo = linha["estoque_atual"] <= linha["estoque_minimo"]

            tipo_badge = badge(linha["tipo"], BADGE_TIPO.get(linha["tipo"], "cinza"))

            if estoque_baixo:
                situacao_badge = badge("Estoque baixo", "amarelo")
            else:
                situacao_badge = badge("OK", "verde")

            linhas.append(
                [
                    linha["nome"],
                    linha["categoria"],
                    tipo_badge,
                    str(linha["estoque_atual"]),
                    str(linha["estoque_minimo"]),
                    situacao_badge,
                ]
            )

        total = len(linhas)
        tabela_html(colunas, linhas, rodape=f"Mostrando {total} de {total} produtos")


def _renderizar_registrar_perda(usuario: dict):
    with cartao("Registrar Perda / Descarte", "Grava uma saída de estoque com motivo obrigatório."):
        df_produtos = produto_service.listar(apenas_ativos=True)

        if df_produtos.empty:
            st.caption("Nenhum produto ativo cadastrado.")
            return

        opcoes_produto = {
            f"{linha['nome']} (estoque atual: {linha['estoque_atual']})": linha["id"]
            for _, linha in df_produtos.iterrows()
        }

        with st.form("form_registrar_perda", clear_on_submit=True):
            produto_label = st.selectbox("Produto *", options=list(opcoes_produto.keys()))
            quantidade = st.number_input("Quantidade *", min_value=1, step=1)
            observacao = st.text_area("Observação * (motivo da perda/descarte)")
            enviado = st.form_submit_button("Registrar perda/descarte", type="primary")

        if enviado:
            produto_id = opcoes_produto[produto_label]
            sucesso, mensagem = estoque_service.registrar_perda(
                produto_id=produto_id,
                id_usuario=usuario["id"],
                quantidade=int(quantidade),
                observacao=observacao,
            )
            mensagem_resultado(sucesso, mensagem)
            if sucesso:
                st.rerun()


def _renderizar_historico():
    with cartao("Histórico de movimentações", "Registro completo e imutável de entradas e saídas."):
        col_tipo, col_origem = st.columns(2)
        with col_tipo:
            filtro_tipo = st.selectbox("Tipo", options=["Todos", "ENTRADA", "SAIDA"], key="hist_filtro_tipo")
        with col_origem:
            filtro_origem = st.selectbox(
                "Origem",
                options=["Todas", "COMPRA", "VENDA", "ENCOMENDA", "PERDA", "AJUSTE"],
                key="hist_filtro_origem",
            )

        if filtro_tipo == "Todos":
            tipo_param = None
        else:
            tipo_param = filtro_tipo

        if filtro_origem == "Todas":
            origem_param = None
        else:
            origem_param = filtro_origem

        df_historico = estoque_service.listar_historico(tipo=tipo_param, origem=origem_param)

        colunas = ["Data/Hora", "Produto", "Tipo", "Quantidade", "Origem", "Usuário", "Observação"]
        linhas = []

        for _, linha in df_historico.iterrows():
            tipo_badge = badge(linha["tipo"], BADGE_MOVIMENTO_TIPO.get(linha["tipo"], "cinza"))
            origem_badge = badge(linha["origem"], BADGE_ORIGEM.get(linha["origem"], "cinza"))

            if linha["observacao"]:
                observacao_texto = linha["observacao"]
            else:
                observacao_texto = "—"

            linhas.append(
                [
                    str(linha["data_hora"])[:16],
                    linha["produto"],
                    tipo_badge,
                    str(linha["quantidade"]),
                    origem_badge,
                    linha["usuario"],
                    observacao_texto,
                ]
            )

        total = len(linhas)
        tabela_html(colunas, linhas, rodape=f"Mostrando {total} de {total} registros")
