"""Sidebar esquerda com logo, navegação entre as 7 abas e perfil do usuário.

A navegação usa botões nativos do Streamlit (não `streamlit-option-menu`,
que renderiza um iframe com fundo branco e quebra o visual sobre a sidebar
verde). A aba selecionada fica em `st.session_state["pagina_atual"]`.
"""

import base64
import os

import streamlit as st

CAMINHO_ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

ABAS = [
    "Visão Geral",
    "Encomendas",
    "Vendas",
    "Estoque",
    "Compras",
    "Financeiro",
    "Cadastros",
]

ICONE_ABA = {
    "Visão Geral": ":material/dashboard:",
    "Encomendas": ":material/local_florist:",
    "Vendas": ":material/shopping_bag:",
    "Estoque": ":material/inventory_2:",
    "Compras": ":material/shopping_cart:",
    "Financeiro": ":material/account_balance_wallet:",
    "Cadastros": ":material/group:",
}

CHAVE_PAGINA_ATUAL = "pagina_atual"


def _imagem_para_base64(caminho_arquivo: str) -> str | None:
    if os.path.exists(caminho_arquivo):
        with open(caminho_arquivo, "rb") as arquivo:
            conteudo = arquivo.read()
        return base64.b64encode(conteudo).decode("utf-8")
    else:
        return None


def _obter_iniciais(nome: str) -> str:
    partes = [parte for parte in nome.strip().split(" ") if parte]

    if len(partes) == 0:
        return "?"
    elif len(partes) == 1:
        return partes[0][0].upper()
    else:
        return (partes[0][0] + partes[-1][0]).upper()


def _selecionar_pagina(aba: str):
    st.session_state[CHAVE_PAGINA_ATUAL] = aba


def renderizar_sidebar(usuario: dict) -> str:
    """Desenha a sidebar e retorna o nome da aba selecionada."""
    if CHAVE_PAGINA_ATUAL not in st.session_state:
        st.session_state[CHAVE_PAGINA_ATUAL] = ABAS[0]

    with st.sidebar:
        caminho_logo = os.path.join(CAMINHO_ASSETS, "logo.png")
        logo_base64 = _imagem_para_base64(caminho_logo)

        if logo_base64 is not None:
            tag_logo = f'<img src="data:image/png;base64,{logo_base64}" />'
        else:
            tag_logo = ""

        st.markdown(
            f"""
            <div class="floria-cabecalho-sidebar">
                <div class="floria-logo-caixa">{tag_logo}</div>
                <div>
                    <p class="floria-titulo">Floria</p>
                    <p class="floria-subtitulo">FLORICULTURA &amp; GARDEN</p>
                </div>
            </div>
            <div class="floria-rotulo-secao">ESPAÇO DE TRABALHO</div>
            """,
            unsafe_allow_html=True,
        )

        for aba in ABAS:
            if st.session_state[CHAVE_PAGINA_ATUAL] == aba:
                tipo_botao = "primary"
            else:
                tipo_botao = "secondary"

            st.button(
                aba,
                icon=ICONE_ABA[aba],
                key=f"nav_{aba}",
                type=tipo_botao,
                use_container_width=True,
                on_click=_selecionar_pagina,
                args=(aba,),
            )

        _renderizar_perfil_usuario(usuario)

    return st.session_state[CHAVE_PAGINA_ATUAL]


def _renderizar_perfil_usuario(usuario: dict):
    nome = st.user.name or usuario.get("nome", "")
    perfil = usuario.get("perfil", "ATENDENTE")

    if perfil == "ADMIN":
        rotulo_perfil = "Administrador(a)"
    else:
        rotulo_perfil = "Atendente"

    iniciais = _obter_iniciais(nome)

    st.markdown(
        f"""
        <div class="floria-usuario">
            <div class="floria-avatar">{iniciais}</div>
            <div class="floria-usuario-texto">
                <div class="floria-usuario-nome">{nome}</div>
                <div class="floria-usuario-perfil">{rotulo_perfil}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(key="floria_sair_wrapper"):
        st.button(
            "Sair",
            icon=":material/logout:",
            key="botao_logout",
            use_container_width=True,
            on_click=st.logout,
        )
