"""Floria ERP - Sistema de gestão para floricultura"""

import streamlit as st

from services.auth_service import exigir_login, obter_usuario_logado
from ui.components import carregar_css, mostrar_mensagem_pendente
from ui.sidebar import renderizar_sidebar
from ui.pages import visao_geral, cadastros, estoque, compras, vendas, encomendas, financeiro

st.set_page_config(
    page_title="Floria — Floricultura & Garden",
    page_icon="assets/logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

carregar_css()

# Toast do resultado de uma ação de modal na execução anterior do script.
mostrar_mensagem_pendente()

exigir_login()
usuario = obter_usuario_logado()

if usuario is None:
    st.error("Não foi possível sincronizar o usuário autenticado com o banco de dados.")
    st.stop()

aba_selecionada = renderizar_sidebar(usuario)

if aba_selecionada == "Visão Geral":
    visao_geral.renderizar()
elif aba_selecionada == "Encomendas":
    encomendas.renderizar(usuario)
elif aba_selecionada == "Vendas":
    vendas.renderizar(usuario)
elif aba_selecionada == "Estoque":
    estoque.renderizar(usuario)
elif aba_selecionada == "Compras":
    compras.renderizar(usuario)
elif aba_selecionada == "Financeiro":
    financeiro.renderizar(usuario)
elif aba_selecionada == "Cadastros":
    cadastros.renderizar()
else:
    visao_geral.renderizar()
