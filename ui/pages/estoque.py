"""Página: Estoque.

- Abas para filtrar: Todos, Balcão e Insumos de Buquê.
- Destaque visual para itens com estoque_atual <= estoque_minimo.
- Botão padronizado "Registrar Perda/Descarte" que abre um modal
  (`@st.dialog`) com o formulário (SAIDA, origem = 'PERDA').
- Tabela de histórico completo de movimentacoes_estoque.
"""

import streamlit as st

from services import estoque_service, produto_service
from ui.components import banner, badge, botao_novo, cartao, definir_mensagem_pendente, tabela_html, topo
from utils.formatters import rotular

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

ORIGENS_MOVIMENTO = ["COMPRA", "VENDA", "ENCOMENDA", "PERDA", "AJUSTE"]
TIPOS_MOVIMENTO = ["ENTRADA", "SAIDA"]


def renderizar(usuario: dict):
    topo("Estoque")
    banner(
        "Controle de Estoque",
        "Produtos de balcão e insumos de buquê em um só lugar",
        eyebrow="GESTÃO DE ESTOQUE",
        icone_eyebrow="bi-box-seam",
    )

    aba_todos, aba_balcao, aba_insumos, aba_historico = st.tabs(
        ["Todos", "Balcão", "Insumos de Buquê", "Histórico"]
    )

    with aba_todos:
        _renderizar_lista_estoque(usuario, tipo=None)

    with aba_balcao:
        _renderizar_lista_estoque(usuario, tipo="BALCAO")

    with aba_insumos:
        _renderizar_lista_estoque(usuario, tipo="INSUMO_BUQUE")

    with aba_historico:
        _renderizar_historico()


@st.dialog("Registrar Perda/Descarte")
def _dialog_registrar_perda(usuario: dict):
    df_produtos = produto_service.listar(apenas_ativos=True)

    if df_produtos.empty:
        st.warning("Nenhum produto ativo cadastrado.")
        if st.button("Fechar", use_container_width=True, key="_perda_fechar_sem_produto"):
            st.rerun()
        return

    opcoes_produto = {
        int(linha["id"]): f"{linha['nome']} (estoque atual: {int(linha['estoque_atual'])})"
        for _, linha in df_produtos.iterrows()
    }

    with st.form("form_registrar_perda", clear_on_submit=True):
        id_produto = st.selectbox(
            "Produto *", options=list(opcoes_produto.keys()), format_func=lambda i: opcoes_produto[i]
        )
        quantidade = st.number_input("Quantidade *", min_value=1, step=1)
        observacao = st.text_area("Observação * (motivo da perda/descarte)")

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Registrar perda/descarte", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = estoque_service.registrar_perda(
            produto_id=id_produto,
            id_usuario=usuario["id"],
            quantidade=int(quantidade),
            observacao=observacao,
        )
        if sucesso:
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.rerun()


def _renderizar_lista_estoque(usuario: dict, tipo: str | None):
    if botao_novo("Registrar Perda/Descarte", f"perda_{tipo}"):
        _dialog_registrar_perda(usuario)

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

            tipo_badge = badge(rotular(linha["tipo"]), BADGE_TIPO.get(linha["tipo"], "cinza"))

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


def _renderizar_historico():
    with cartao("Histórico de movimentações", "Registro completo e imutável de entradas e saídas."):
        col_tipo, col_origem = st.columns(2)
        with col_tipo:
            opcoes_tipo = ["Todos"] + TIPOS_MOVIMENTO
            filtro_tipo = st.selectbox(
                "Tipo",
                options=opcoes_tipo,
                format_func=lambda v: "Todos" if v == "Todos" else rotular(v),
                key="hist_filtro_tipo",
            )
        with col_origem:
            opcoes_origem = ["Todas"] + ORIGENS_MOVIMENTO
            filtro_origem = st.selectbox(
                "Origem",
                options=opcoes_origem,
                format_func=lambda v: "Todas" if v == "Todas" else rotular(v),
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
            tipo_badge = badge(rotular(linha["tipo"]), BADGE_MOVIMENTO_TIPO.get(linha["tipo"], "cinza"))
            origem_badge = badge(rotular(linha["origem"]), BADGE_ORIGEM.get(linha["origem"], "cinza"))

            if isinstance(linha["observacao"], str) and linha["observacao"].strip() != "":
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
