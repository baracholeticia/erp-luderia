"""Página: Cadastros — CRUD de Clientes, Fornecedores e Produtos.

Padrão usado nesta página (repita em todos os próximos módulos):
tabela com coluna "Ações" (`ui.components.tabela_acoes`), edição em modal
(`@st.dialog`) já preenchido com os dados da linha, e exclusão sempre
confirmada por um modal (`ui.components.confirmar_exclusao`). Sem
expanders de "editar/excluir" soltos abaixo da tabela.
"""

import streamlit as st

from services import cliente_service, fornecedor_service, produto_service
from ui.components import banner, badge, cartao, confirmar_exclusao, definir_mensagem_pendente, mensagem_resultado, tabela_acoes, topo

BADGE_TIPO_PRODUTO = {
    "BALCAO": "verde",
    "INSUMO_BUQUE": "rosa",
}


def renderizar():
    topo("Cadastros")
    banner(
        "Cadastros",
        "Clientes, fornecedores e produtos em um só lugar",
        eyebrow="BASE DE DADOS",
        icone_eyebrow="bi-people",
    )

    aba_clientes, aba_fornecedores, aba_produtos = st.tabs(["Clientes", "Fornecedores", "Produtos"])

    with aba_clientes:
        _renderizar_clientes()

    with aba_fornecedores:
        _renderizar_fornecedores()

    with aba_produtos:
        _renderizar_produtos()


# ---------------------------------------------------------------------------
# CLIENTES
# ---------------------------------------------------------------------------
@st.dialog("Editar cliente")
def _dialog_editar_cliente(cliente: dict):
    with st.form(f"form_dialog_editar_cliente_{cliente['id']}"):
        nome_edit = st.text_input("Nome *", value=cliente["nome"])
        telefone_edit = st.text_input("Telefone *", value=cliente["telefone"])
        email_edit = st.text_input("E-mail", value=cliente["email"] or "")
        endereco_edit = st.text_input("Endereço", value=cliente["endereco"] or "")

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Salvar alterações", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = cliente_service.atualizar(
            cliente["id"], nome_edit, telefone_edit, email_edit, endereco_edit
        )
        definir_mensagem_pendente(sucesso, mensagem)
        st.rerun()
    elif cancelar:
        st.rerun()


def _renderizar_clientes():
    with st.expander("Novo cliente", expanded=False):
        with st.form("form_novo_cliente", clear_on_submit=True):
            nome = st.text_input("Nome *")
            telefone = st.text_input("Telefone *")
            email = st.text_input("E-mail")
            endereco = st.text_input("Endereço")
            enviado = st.form_submit_button("Salvar cliente")

        if enviado:
            sucesso, mensagem = cliente_service.criar(nome, telefone, email, endereco)
            mensagem_resultado(sucesso, mensagem)
            if sucesso:
                st.rerun()

    with cartao("Lista de clientes", "Consulte, edite ou remova os clientes cadastrados."):
        termo_busca = st.text_input(
            "Buscar cliente",
            key="busca_clientes",
            label_visibility="collapsed",
            placeholder="Buscar por nome, telefone ou e-mail...",
        )
        df_clientes = cliente_service.listar(termo_busca if termo_busca else None)

        linhas = []
        for _, linha in df_clientes.iterrows():
            cliente_dict = linha.to_dict()

            if linha["email"]:
                email_texto = linha["email"]
            else:
                email_texto = "—"

            if linha["endereco"]:
                endereco_texto = linha["endereco"]
            else:
                endereco_texto = "—"

            linhas.append(
                {
                    "chave": cliente_dict["id"],
                    "valores": [linha["nome"], linha["telefone"], email_texto, endereco_texto],
                    "ao_editar": lambda c=cliente_dict: _dialog_editar_cliente(c),
                    "ao_excluir": lambda c=cliente_dict: confirmar_exclusao(
                        f'Excluir o cliente "{c["nome"]}"? Esta ação não pode ser desfeita.',
                        cliente_service.excluir,
                        (c["id"],),
                    ),
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Nome", "Telefone", "E-mail", "Endereço"],
            [3, 2, 3, 3],
            linhas,
            chave_tabela="clientes",
            rodape=f"Mostrando {total} de {total} clientes",
        )


# ---------------------------------------------------------------------------
# FORNECEDORES
# ---------------------------------------------------------------------------
@st.dialog("Editar fornecedor")
def _dialog_editar_fornecedor(fornecedor: dict):
    with st.form(f"form_dialog_editar_fornecedor_{fornecedor['id']}"):
        nome_edit = st.text_input("Nome *", value=fornecedor["nome"])
        cnpj_edit = st.text_input("CNPJ/CPF", value=fornecedor["cnpj_cpf"] or "")
        telefone_edit = st.text_input("Telefone", value=fornecedor["telefone"] or "")
        email_edit = st.text_input("E-mail", value=fornecedor["email"] or "")

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Salvar alterações", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = fornecedor_service.atualizar(
            fornecedor["id"], nome_edit, cnpj_edit, telefone_edit, email_edit
        )
        definir_mensagem_pendente(sucesso, mensagem)
        st.rerun()
    elif cancelar:
        st.rerun()


def _renderizar_fornecedores():
    with st.expander("Novo fornecedor", expanded=False):
        with st.form("form_novo_fornecedor", clear_on_submit=True):
            nome = st.text_input("Nome *", key="nome_novo_forn")
            cnpj_cpf = st.text_input("CNPJ/CPF", key="doc_novo_forn")
            telefone = st.text_input("Telefone", key="tel_novo_forn")
            email = st.text_input("E-mail", key="email_novo_forn")
            enviado = st.form_submit_button("Salvar fornecedor")

        if enviado:
            sucesso, mensagem = fornecedor_service.criar(nome, cnpj_cpf, telefone, email)
            mensagem_resultado(sucesso, mensagem)
            if sucesso:
                st.rerun()

    with cartao("Lista de fornecedores", "Consulte, edite ou remova os fornecedores cadastrados."):
        termo_busca = st.text_input(
            "Buscar fornecedor",
            key="busca_fornecedores",
            label_visibility="collapsed",
            placeholder="Buscar por nome, CNPJ/CPF ou e-mail...",
        )
        df_fornecedores = fornecedor_service.listar(termo_busca if termo_busca else None)

        linhas = []
        for _, linha in df_fornecedores.iterrows():
            fornecedor_dict = linha.to_dict()

            if linha["cnpj_cpf"]:
                cnpj_texto = linha["cnpj_cpf"]
            else:
                cnpj_texto = "—"

            if linha["telefone"]:
                telefone_texto = linha["telefone"]
            else:
                telefone_texto = "—"

            if linha["email"]:
                email_texto = linha["email"]
            else:
                email_texto = "—"

            linhas.append(
                {
                    "chave": fornecedor_dict["id"],
                    "valores": [linha["nome"], cnpj_texto, telefone_texto, email_texto],
                    "ao_editar": lambda f=fornecedor_dict: _dialog_editar_fornecedor(f),
                    "ao_excluir": lambda f=fornecedor_dict: confirmar_exclusao(
                        f'Excluir o fornecedor "{f["nome"]}"? Esta ação não pode ser desfeita.',
                        fornecedor_service.excluir,
                        (f["id"],),
                    ),
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Nome", "CNPJ/CPF", "Telefone", "E-mail"],
            [3, 2, 2, 3],
            linhas,
            chave_tabela="fornecedores",
            rodape=f"Mostrando {total} de {total} fornecedores",
        )


# ---------------------------------------------------------------------------
# PRODUTOS
# ---------------------------------------------------------------------------
@st.dialog("Editar produto")
def _dialog_editar_produto(produto: dict):
    with st.form(f"form_dialog_editar_produto_{produto['id']}"):
        nome_edit = st.text_input("Nome *", value=produto["nome"])
        categoria_edit = st.text_input("Categoria *", value=produto["categoria"])
        tipo_edit = st.selectbox(
            "Tipo *",
            options=["BALCAO", "INSUMO_BUQUE"],
            index=["BALCAO", "INSUMO_BUQUE"].index(produto["tipo"]),
        )
        col_a, col_b = st.columns(2)
        with col_a:
            preco_custo_edit = st.number_input(
                "Preço de custo (R$)", min_value=0.0, step=0.5, value=float(produto["preco_custo"])
            )
        with col_b:
            preco_venda_edit = st.number_input(
                "Preço de venda (R$) *", min_value=0.0, step=0.5, value=float(produto["preco_venda"])
            )
        estoque_minimo_edit = st.number_input(
            "Estoque mínimo", min_value=0, step=1, value=int(produto["estoque_minimo"])
        )
        st.caption(f"Estoque atual: {produto['estoque_atual']} (altere apenas pelo módulo de Estoque)")
        ativo_edit = st.checkbox("Produto ativo", value=bool(produto["ativo"]))

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Salvar alterações", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = produto_service.atualizar(
            produto["id"],
            nome_edit,
            categoria_edit,
            tipo_edit,
            preco_custo_edit,
            preco_venda_edit,
            int(estoque_minimo_edit),
            ativo_edit,
        )
        definir_mensagem_pendente(sucesso, mensagem)
        st.rerun()
    elif cancelar:
        st.rerun()


def _renderizar_produtos():
    with st.expander("Novo produto", expanded=False):
        with st.form("form_novo_produto", clear_on_submit=True):
            nome = st.text_input("Nome *", key="nome_novo_prod")
            categoria = st.text_input("Categoria * (ex.: Flores, Folhagens, Vasos, Mudas, Embalagens)")
            tipo = st.selectbox("Tipo *", options=["BALCAO", "INSUMO_BUQUE"], key="tipo_novo_prod")
            col_a, col_b = st.columns(2)
            with col_a:
                preco_custo = st.number_input("Preço de custo (R$)", min_value=0.0, step=0.5, key="custo_novo_prod")
            with col_b:
                preco_venda = st.number_input("Preço de venda (R$) *", min_value=0.0, step=0.5, key="venda_novo_prod")
            col_c, col_d = st.columns(2)
            with col_c:
                estoque_inicial = st.number_input(
                    "Estoque inicial", min_value=0, step=1, key="estoque_inicial_novo_prod"
                )
            with col_d:
                estoque_minimo = st.number_input(
                    "Estoque mínimo", min_value=0, step=1, value=5, key="estoque_minimo_novo_prod"
                )
            enviado = st.form_submit_button("Salvar produto")

        if enviado:
            sucesso, mensagem = produto_service.criar(
                nome, categoria, tipo, preco_custo, preco_venda, int(estoque_inicial), int(estoque_minimo)
            )
            mensagem_resultado(sucesso, mensagem)
            if sucesso:
                st.rerun()

    with cartao("Lista de produtos", "Consulte, edite ou inative os produtos cadastrados."):
        col_busca, col_filtro = st.columns([2, 1])
        with col_busca:
            termo_busca = st.text_input(
                "Buscar produto",
                key="busca_produtos",
                label_visibility="collapsed",
                placeholder="Buscar por nome ou categoria...",
            )
        with col_filtro:
            filtro_tipo = st.selectbox(
                "Tipo",
                options=["Todos", "BALCAO", "INSUMO_BUQUE"],
                key="filtro_tipo_produtos",
                label_visibility="collapsed",
            )

        if filtro_tipo == "Todos":
            tipo_param = None
        else:
            tipo_param = filtro_tipo

        df_produtos = produto_service.listar(tipo=tipo_param, apenas_ativos=False, termo_busca=termo_busca or None)

        linhas = []
        for _, linha in df_produtos.iterrows():
            produto_dict = linha.to_dict()

            tipo_badge = badge(linha["tipo"], BADGE_TIPO_PRODUTO.get(linha["tipo"], "cinza"))

            if linha["ativo"]:
                status_badge = badge("Ativo", "verde")
            else:
                status_badge = badge("Inativo", "cinza")

            linhas.append(
                {
                    "chave": produto_dict["id"],
                    "valores": [
                        linha["nome"],
                        linha["categoria"],
                        tipo_badge,
                        f"R$ {linha['preco_venda']:.2f}",
                        str(linha["estoque_atual"]),
                        status_badge,
                    ],
                    "ao_editar": lambda p=produto_dict: _dialog_editar_produto(p),
                    "ao_excluir": lambda p=produto_dict: confirmar_exclusao(
                        f'Inativar o produto "{p["nome"]}"? '
                        "Produtos não são excluídos fisicamente (para preservar o histórico), apenas inativados.",
                        produto_service.inativar,
                        (p["id"],),
                    ),
                }
            )

        total = len(linhas)
        tabela_acoes(
            ["Produto", "Categoria", "Tipo", "Preço de venda", "Estoque atual", "Status"],
            [3, 2, 2, 2, 2, 2],
            linhas,
            chave_tabela="produtos",
            rodape=f"Mostrando {total} de {total} produtos",
        )
