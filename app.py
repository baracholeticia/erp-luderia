"""Floria ERP — Floricultura & Garden
Ponto de entrada da aplicação Streamlit.
"""

import streamlit as st

from services.auth_service import exigir_login, obter_usuario_logado
from ui.components import carregar_css, mostrar_mensagem_pendente
from ui.sidebar import renderizar_sidebar
from ui.pages import visao_geral, cadastros, estoque, em_construcao

st.set_page_config(
    page_title="Floria — Floricultura & Garden",
    page_icon="assets/logo.png",
    layout="wide",
    initial_sidebar_state="expanded",
)

carregar_css()

# Mostra, como um toast, o resultado de uma ação feita dentro de um modal
# (@st.dialog) na execução anterior do script — ver ui/components.py.
mostrar_mensagem_pendente()

# 1. Exige login com Google antes de qualquer outra coisa.
exigir_login()

# 2. Sincroniza o usuário autenticado com a tabela `usuarios` do PostgreSQL.
usuario = obter_usuario_logado()

if usuario is None:
    st.error("Não foi possível sincronizar o usuário autenticado com o banco de dados.")
    st.stop()

# 3. Sidebar com navegação entre as 7 abas.
aba_selecionada = renderizar_sidebar(usuario)

# 4. Roteamento para a página correspondente.
if aba_selecionada == "Visão Geral":
    visao_geral.renderizar()
elif aba_selecionada == "Encomendas":
    em_construcao.renderizar("Encomendas", "Pedidos de buquês e arranjos")
elif aba_selecionada == "Vendas":
    em_construcao.renderizar("Vendas", "Vendas de balcão")
elif aba_selecionada == "Estoque":
    estoque.renderizar(usuario)
elif aba_selecionada == "Compras":
    em_construcao.renderizar("Compras", "Reposição junto a fornecedores")
elif aba_selecionada == "Financeiro":
    em_construcao.renderizar("Financeiro", "Receitas e despesas")
elif aba_selecionada == "Cadastros":
    cadastros.renderizar()
else:
    visao_geral.renderizar()
