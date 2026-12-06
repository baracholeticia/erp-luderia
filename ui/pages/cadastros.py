"""Página: Cadastros — CRUD de Clientes, Fornecedores e Produtos.

Padrão usado nesta página (repita em todos os próximos módulos):
botão verde padronizado (`ui.components.botao_novo`) que abre um modal
`@st.dialog` de criação, tabela com coluna "Ações" (`ui.components.tabela_acoes`),
edição em modal já preenchido com os dados da linha, exclusão sempre
confirmada por um modal (`ui.components.confirmar_exclusao`), e nenhum
valor cru do banco (`BALCAO`, `INSUMO_BUQUE`, ...) exibido na tela — sempre
traduzido por `utils.formatters.rotular`. Sem `st.expander` de criação nem
de "editar/excluir" soltos abaixo da tabela.
"""

import streamlit as st

from services import cliente_service, fornecedor_service, produto_service
from ui.components import banner, badge, botao_novo, cartao, confirmar_exclusao, definir_mensagem_pendente, tabela_acoes, topo
from utils.formatters import rotular

BADGE_TIPO_PRODUTO = {
    "BALCAO": "verde",
    "INSUMO_BUQUE": "rosa",
}

TIPOS_PRODUTO = ["BALCAO", "INSUMO_BUQUE"]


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
@st.dialog("Novo Cliente")
def _dialog_novo_cliente():
    with st.form("form_novo_cliente", clear_on_submit=True):
        nome = st.text_input("Nome *")
        telefone = st.text_input("Telefone *")
        email = st.text_input("E-mail")
        endereco = st.text_input("Endereço")

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Salvar cliente", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = cliente_service.criar(nome, telefone, email, endereco)
        if sucesso:
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.rerun()


@st.dialog("Editar Cliente")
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
    if botao_novo("Novo Cliente", "cliente"):
        _dialog_novo_cliente()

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

            if isinstance(linha["email"], str) and linha["email"].strip() != "":
                email_texto = linha["email"]
            else:
                email_texto = "—"

            if isinstance(linha["endereco"], str) and linha["endereco"].strip() != "":
                endereco_texto = linha["endereco"]
            else:
                endereco_texto = "—"

            linhas.append(
                {
                    "chave": cliente_dict["id"],
                    "valores": [linha["nome"], linha["telefone"], email_texto, endereco_texto],
                    "acoes": [
                        {"icone": ":material/edit:", "ajuda": "Editar", "ao_clicar": lambda c=cliente_dict: _dialog_editar_cliente(c)},
                        {
                            "icone": ":material/delete:",
                            "ajuda": "Excluir",
                            "ao_clicar": lambda c=cliente_dict: confirmar_exclusao(
                                f'Excluir o cliente "{c["nome"]}"? Esta ação não pode ser desfeita.',
                                cliente_service.excluir,
                                (c["id"],),
                            ),
                        },
                    ],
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
@st.dialog("Novo Fornecedor")
def _dialog_novo_fornecedor():
    with st.form("form_novo_fornecedor", clear_on_submit=True):
        nome = st.text_input("Nome *", key="nome_novo_forn")
        cnpj_cpf = st.text_input("CNPJ/CPF", key="doc_novo_forn")
        telefone = st.text_input("Telefone", key="tel_novo_forn")
        email = st.text_input("E-mail", key="email_novo_forn")

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Salvar fornecedor", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = fornecedor_service.criar(nome, cnpj_cpf, telefone, email)
        if sucesso:
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.rerun()


@st.dialog("Editar Fornecedor")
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
    if botao_novo("Novo Fornecedor", "fornecedor"):
        _dialog_novo_fornecedor()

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

            if isinstance(linha["cnpj_cpf"], str) and linha["cnpj_cpf"].strip() != "":
                cnpj_texto = linha["cnpj_cpf"]
            else:
                cnpj_texto = "—"

            if isinstance(linha["telefone"], str) and linha["telefone"].strip() != "":
                telefone_texto = linha["telefone"]
            else:
                telefone_texto = "—"

            if isinstance(linha["email"], str) and linha["email"].strip() != "":
                email_texto = linha["email"]
            else:
                email_texto = "—"

            linhas.append(
                {
                    "chave": fornecedor_dict["id"],
                    "valores": [linha["nome"], cnpj_texto, telefone_texto, email_texto],
                    "acoes": [
                        {"icone": ":material/edit:", "ajuda": "Editar", "ao_clicar": lambda f=fornecedor_dict: _dialog_editar_fornecedor(f)},
                        {
                            "icone": ":material/delete:",
                            "ajuda": "Excluir",
                            "ao_clicar": lambda f=fornecedor_dict: confirmar_exclusao(
                                f'Excluir o fornecedor "{f["nome"]}"? Esta ação não pode ser desfeita.',
                                fornecedor_service.excluir,
                                (f["id"],),
                            ),
                        },
                    ],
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
@st.dialog("Novo Produto")
def _dialog_novo_produto():
    with st.form("form_novo_produto", clear_on_submit=True):
        nome = st.text_input("Nome *", key="nome_novo_prod")
        categoria = st.text_input("Categoria * (ex.: Flores, Folhagens, Vasos, Mudas, Embalagens)")
        tipo = st.selectbox(
            "Tipo *", options=TIPOS_PRODUTO, format_func=rotular, key="tipo_novo_prod"
        )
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

        col_salvar, col_cancelar = st.columns(2)
        with col_salvar:
            salvar = st.form_submit_button("Salvar produto", type="primary", use_container_width=True)
        with col_cancelar:
            cancelar = st.form_submit_button("Cancelar", use_container_width=True)

    if salvar:
        sucesso, mensagem = produto_service.criar(
            nome, categoria, tipo, preco_custo, preco_venda, int(estoque_inicial), int(estoque_minimo)
        )
        if sucesso:
            definir_mensagem_pendente(True, mensagem)
            st.rerun()
        else:
            st.error(mensagem)
    elif cancelar:
        st.rerun()


@st.dialog("Editar Produto")
def _dialog_editar_produto(produto: dict):
    with st.form(f"form_dialog_editar_produto_{produto['id']}"):
        nome_edit = st.text_input("Nome *", value=produto["nome"])
        categoria_edit = st.text_input("Categoria *", value=produto["categoria"])
        tipo_edit = st.selectbox(
            "Tipo *",
            options=TIPOS_PRODUTO,
            format_func=rotular,
            index=TIPOS_PRODUTO.index(produto["tipo"]),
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
    if botao_novo("Novo Produto", "produto"):
        _dialog_novo_produto()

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
            opcoes_filtro_tipo = ["Todos"] + TIPOS_PRODUTO
            filtro_tipo = st.selectbox(
                "Tipo",
                options=opcoes_filtro_tipo,
                format_func=lambda v: "Todos" if v == "Todos" else rotular(v),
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

            tipo_badge = badge(rotular(linha["tipo"]), BADGE_TIPO_PRODUTO.get(linha["tipo"], "cinza"))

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
                    "acoes": [
                        {"icone": ":material/edit:", "ajuda": "Editar", "ao_clicar": lambda p=produto_dict: _dialog_editar_produto(p)},
                        {
                            "icone": ":material/delete:",
                            "ajuda": "Excluir",
                            "ao_clicar": lambda p=produto_dict: confirmar_exclusao(
                                f'Inativar o produto "{p["nome"]}"? '
                                "Produtos não são excluídos fisicamente (para preservar o histórico), apenas inativados.",
                                produto_service.inativar,
                                (p["id"],),
                            ),
                        },
                    ],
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
