"""Regras de negócio para autenticação / sincronização de usuários.

O login em si é feito pelo recurso nativo do Streamlit (`st.login("google")`),
usando exatamente as credenciais de `.streamlit/secrets.toml`. Este módulo
cuida apenas de garantir que todo usuário autenticado pelo Google exista
(ou seja atualizado) na tabela `usuarios` do PostgreSQL.
"""

import streamlit as st

from database import usuarios_repo


def obter_usuario_logado() -> dict | None:
    """Retorna o usuário autenticado no Google, já sincronizado com a tabela
    `usuarios`. Deve ser chamado em toda página que exige login.

    Mantém o resultado em `st.session_state` para não bater no banco a cada
    rerun do Streamlit.
    """
    if not st.user.is_logged_in:
        return None

    cache_key = "usuario_logado"
    usuario_em_cache = st.session_state.get(cache_key)

    if usuario_em_cache is not None and usuario_em_cache["email"] == st.user.email:
        return usuario_em_cache

    usuario = sincronizar_usuario_google(
        nome=st.user.name or st.user.email,
        email=st.user.email,
    )
    st.session_state[cache_key] = usuario
    return usuario


def sincronizar_usuario_google(nome: str, email: str) -> dict:
    """Garante que o usuário autenticado pelo Google exista na tabela
    `usuarios`. Se já existir, mantém o nome atualizado. Se não existir,
    cria com o perfil padrão ATENDENTE."""
    usuario_existente = usuarios_repo.buscar_por_email(email)

    if usuario_existente is None:
        return usuarios_repo.criar_usuario(nome=nome, email=email, perfil="ATENDENTE")
    else:
        if usuario_existente["nome"] != nome:
            usuarios_repo.atualizar_nome_se_mudou(usuario_existente["id"], nome)
            usuario_existente["nome"] = nome
        return usuario_existente


def exigir_login():
    """Bloqueia o acesso ao app até que o usuário se autentique com o Google.
    Deve ser chamado no início de `app.py`."""
    if not st.user.is_logged_in:
        _renderizar_tela_login()
        st.stop()


def _renderizar_tela_login():
    st.markdown(
        """
        <div style="display:flex; flex-direction:column; align-items:center;
                    justify-content:center; height:70vh; text-align:center;">
            <h1 style="color:#4E6B4F; font-family:'Poppins', sans-serif;">Floria</h1>
            <p style="color:#4E6B4F; font-family:'Poppins', sans-serif; font-size:1.1rem;">
                FLORICULTURA &amp; GARDEN
            </p>
            <p style="font-family:'Poppins', sans-serif; margin-top:1rem;">
                Faça login com sua conta Google para acessar o sistema.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_esq, col_meio, col_dir = st.columns([1, 1, 1])
    with col_meio:
        st.button(
            "Entrar com Google",
            type="primary",
            use_container_width=True,
            on_click=lambda: st.login("google"),
        )
