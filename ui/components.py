"""Componentes visuais reutilizáveis (banner, cards, badges, tabelas)."""

import base64
import os
from contextlib import contextmanager
from datetime import date

import streamlit as st

from utils.formatters import rotular

CAMINHO_ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

MESES_PT = {
    1: "janeiro", 2: "fevereiro", 3: "março", 4: "abril",
    5: "maio", 6: "junho", 7: "julho", 8: "agosto",
    9: "setembro", 10: "outubro", 11: "novembro", 12: "dezembro",
}

# Paleta de badges exatamente como no protótipo do Figma.
CORES_BADGE = {
    "verde": {"fundo": "#9ED986", "texto": "#1E3A1E"},       # ENTREGUE, PAGO, ENTRADA, BALCAO, OK
    "amarelo": {"fundo": "#FFE7A3", "texto": "#4A3B08"},     # EM_MONTAGEM, PENDENTE, ESTOQUE BAIXO
    "rosa": {"fundo": "#FFB2B2", "texto": "#4A1C1C"},        # AGENDADA, SAIDA, PERDA, INSUMO_BUQUE, CANCELADA
    "verde-escuro": {"fundo": "#4E6B4F", "texto": "#FFFFFF"},
    "cinza": {"fundo": "#E5E9E5", "texto": "#5B6B5C"},
}


def _imagem_para_base64(caminho_arquivo: str) -> str | None:
    if os.path.exists(caminho_arquivo):
        with open(caminho_arquivo, "rb") as arquivo:
            conteudo = arquivo.read()
        return base64.b64encode(conteudo).decode("utf-8")
    else:
        return None


def carregar_css():
    caminho_css = os.path.join(CAMINHO_ASSETS, "style.css")
    with open(caminho_css, "r", encoding="utf-8") as arquivo:
        css = arquivo.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _data_atual_formatada() -> str:
    hoje = date.today()
    mes_nome = MESES_PT[hoje.month]
    return f"{hoje.day} de {mes_nome} de {hoje.year}"


def topo(pagina_atual: str):
    """Barra superior discreta com breadcrumb à esquerda e a data à direita."""
    st.markdown(
        f"""
        <div class="floria-topo">
            <div class="floria-breadcrumb">Floria / <b>{pagina_atual}</b></div>
            <div class="floria-data">
                <i class="bi bi-calendar3"></i> {_data_atual_formatada()}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def banner(
    titulo: str,
    subtitulo: str,
    eyebrow: str = "GESTÃO OPERACIONAL",
    icone_eyebrow: str = "bi-flower1",
):
    """Banner amarelo claro no topo das páginas, com `flower.jpg` cobrindo o
    lado direito e um gradiente suave para manter o texto legível."""
    caminho_imagem = os.path.join(CAMINHO_ASSETS, "flower.jpg")
    imagem_base64 = _imagem_para_base64(caminho_imagem)

    if imagem_base64 is not None:
        estilo_fundo = (
            "background-image: "
            "linear-gradient(to right, #FFF7D6 0%, #FFF7D6 60%, rgba(255,247,214,0) 100%), "
            f"url(data:image/jpeg;base64,{imagem_base64});"
        )
    else:
        estilo_fundo = "background-color: #FFF7D6;"

    st.markdown(
        f"""
        <div class="floria-banner" style="{estilo_fundo}">
            <div class="floria-banner-texto">
                <div class="floria-banner-eyebrow"><i class="bi {icone_eyebrow}"></i> {eyebrow}</div>
                <h1>{titulo}</h1>
                <p>{subtitulo}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def card_metrica(label: str, valor: str, icone: str = "bi-flower1", cor: str = "verde-escuro", rodape: str | None = None, aviso: bool = False):
    """Card branco de KPI com ícone colorido, valor em destaque e rodapé opcional."""
    paleta = CORES_BADGE.get(cor, CORES_BADGE["verde-escuro"])

    if rodape is not None:
        classe_rodape = "floria-card-rodape"
        if aviso:
            classe_rodape += " aviso"
        html_rodape = f'<div class="{classe_rodape}">{rodape}</div>'
    else:
        html_rodape = ""

    st.markdown(
        f"""
        <div class="floria-card">
            <div class="floria-card-topo">
                <div class="floria-card-icone" style="background-color:{paleta['fundo']}; color:{paleta['texto']};">
                    <i class="bi {icone}"></i>
                </div>
                <div class="floria-card-label">{label}</div>
            </div>
            <div class="floria-card-valor">{valor}</div>
            {html_rodape}
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge(texto: str, cor: str = "cinza") -> str:
    """Retorna o HTML de uma pílula colorida com uma bolinha antes do texto
    (não imprime nada sozinha; use dentro de `tabela_html` ou outro
    `st.markdown`)."""
    paleta = CORES_BADGE.get(cor, CORES_BADGE["cinza"])
    return (
        f'<span class="floria-badge" style="background-color:{paleta["fundo"]}; color:{paleta["texto"]};">'
        f'<span class="floria-badge-dot" style="background-color:{paleta["texto"]};"></span>{texto}'
        f"</span>"
    )


@contextmanager
def cartao(titulo: str | None = None, subtitulo: str | None = None):
    """Abre um card branco real (borda fina, cantos arredondados) usando o
    container nativo do Streamlit, para que widgets (busca, selects, botões)
    e tabelas HTML fiquem genuinamente dentro do mesmo card, como no
    protótipo. Use com `with cartao("Título", "Subtítulo"): ...`."""
    container = st.container(border=True)
    with container:
        if titulo is not None:
            if subtitulo:
                html_subtitulo = f'<p class="subtitulo">{subtitulo}</p>'
            else:
                html_subtitulo = ""

            st.markdown(
                f"""
                <div class="floria-card-lista-cabecalho">
                    <h3>{titulo}</h3>
                    {html_subtitulo}
                </div>
                """,
                unsafe_allow_html=True,
            )
        yield container


def botao_novo(texto: str, chave: str) -> bool:
    """Botão verde padronizado (`#4E6B4F`, texto branco, ícone
    `:material/add:`) que abre um modal `@st.dialog` de criação — use o
    mesmo padrão em toda tela que hoje teria um `st.expander("Novo ...")`
    (Cadastros, Estoque, Compras, Vendas, Encomendas). Alinhado à direita,
    com espaçamento próprio para nunca ficar grudado nos cards de KPI
    acima nem na tabela abaixo (ver `.st-key-botao_novo_*` em `style.css`).

    Uso: `if botao_novo("Novo Cliente", "cliente"): _dialog_novo_cliente()`.
    """
    with st.container(key=f"botao_novo_{chave}"):
        _, col_botao = st.columns([4, 1])
        with col_botao:
            clicou = st.button(
                texto,
                type="primary",
                use_container_width=True,
                icon=":material/add:",
                key=f"_botao_novo_{chave}",
            )
    return clicou


def tabela_html(colunas: list[str], linhas: list[list[str]], rodape: str | None = None):
    """Desenha uma tabela HTML com cabeçalho verde-clarinho, no estilo do
    protótipo. Cada célula já deve vir formatada (badges incluídos). Use
    dentro de um bloco `with cartao(...):` para obter o card branco ao redor."""
    if not linhas:
        st.markdown('<div class="floria-tabela-vazia">Nenhum registro encontrado.</div>', unsafe_allow_html=True)
        return

    cabecalho_html = "".join(f"<th>{coluna}</th>" for coluna in colunas)

    linhas_html = ""
    for linha in linhas:
        celulas_html = "".join(f"<td>{valor}</td>" for valor in linha)
        linhas_html += f"<tr>{celulas_html}</tr>"

    st.markdown(
        f"""
        <table class="floria-tabela">
            <thead><tr>{cabecalho_html}</tr></thead>
            <tbody>{linhas_html}</tbody>
        </table>
        """,
        unsafe_allow_html=True,
    )

    if rodape is not None:
        st.markdown(f'<div class="floria-tabela-rodape">{rodape}</div>', unsafe_allow_html=True)


def mensagem_resultado(sucesso: bool, mensagem: str):
    if sucesso:
        st.success(mensagem)
    else:
        st.error(mensagem)


CHAVE_MENSAGEM_PENDENTE = "_floria_mensagem_pos_dialog"
CHAVE_CONFIRMACAO_PENDENTE = "_floria_confirmacao_pendente"


def definir_mensagem_pendente(sucesso: bool, mensagem: str):
    """Guarda um resultado (sucesso/erro) para ser mostrado como toast assim
    que a próxima execução do script começar — usado por modais que chamam
    `st.rerun()` logo após a ação, já que uma mensagem exibida imediatamente
    antes do rerun não chega a aparecer na tela."""
    if sucesso:
        st.session_state[CHAVE_MENSAGEM_PENDENTE] = ("sucesso", mensagem)
    else:
        st.session_state[CHAVE_MENSAGEM_PENDENTE] = ("erro", mensagem)


def mostrar_mensagem_pendente():
    """Exibe (uma única vez) o resultado de uma ação feita dentro de um modal.
    Chame no início de `app.py`, antes de desenhar a página."""
    pendente = st.session_state.pop(CHAVE_MENSAGEM_PENDENTE, None)
    if pendente is not None:
        tipo, texto = pendente
        if tipo == "sucesso":
            st.toast(texto, icon=":material/check_circle:")
        else:
            st.toast(texto, icon=":material/error:")


@st.dialog("Confirmar ação")
def _modal_confirmacao():
    info = st.session_state.get(CHAVE_CONFIRMACAO_PENDENTE)

    if info is None:
        st.write("Nada para confirmar.")
        return

    st.write(info["mensagem"])

    col_confirmar, col_voltar = st.columns(2)
    with col_confirmar:
        confirmar = st.button(
            info["texto_botao"], type="primary", use_container_width=True, key="_floria_confirmar_acao"
        )
    with col_voltar:
        voltar = st.button("Voltar", use_container_width=True, key="_floria_voltar_acao")

    if confirmar:
        callback = info["callback"]
        args = info["args"]
        st.session_state[CHAVE_CONFIRMACAO_PENDENTE] = None
        sucesso, mensagem = callback(*args)
        definir_mensagem_pendente(sucesso, mensagem)
        st.rerun()
    elif voltar:
        st.session_state[CHAVE_CONFIRMACAO_PENDENTE] = None
        st.rerun()


def confirmar_acao(mensagem: str, callback, args: tuple = (), texto_botao: str = "Confirmar"):
    """Abre um modal de confirmação padrão (`@st.dialog`) antes de executar
    qualquer ação sensível do sistema (excluir, cancelar, etc.). `mensagem`
    deve identificar claramente o registro e a consequência da ação (ex.:
    'Cancelar a venda #42? O estoque dos itens será devolvido.').
    `callback(*args)` deve retornar `(sucesso: bool, mensagem: str)`, no
    mesmo padrão usado pelos `services`."""
    st.session_state[CHAVE_CONFIRMACAO_PENDENTE] = {
        "mensagem": mensagem,
        "callback": callback,
        "args": args,
        "texto_botao": texto_botao,
    }
    _modal_confirmacao()


def confirmar_exclusao(mensagem: str, callback, args: tuple = ()):
    """Atalho de `confirmar_acao` com o rótulo padrão de exclusão."""
    confirmar_acao(mensagem, callback, args, texto_botao="Confirmar exclusão")


CHAVE_DETALHES_PENDENTE = "_floria_detalhes_pendentes"


@st.dialog("Detalhes", width="large")
def _modal_detalhes():
    info = st.session_state.get(CHAVE_DETALHES_PENDENTE)

    if info is None:
        st.write("Nada para mostrar.")
        return

    st.markdown(f"#### {info['titulo']}")
    with st.container(height=520, border=False):
        info["render"]()

    if st.button("Fechar", use_container_width=True, key="_floria_fechar_detalhes"):
        st.session_state[CHAVE_DETALHES_PENDENTE] = None
        st.rerun()


def abrir_detalhes(titulo: str, render):
    """Abre um modal padrão (`@st.dialog`) de visualização de detalhes.
    `render` é uma função sem argumentos que desenha o conteúdo (pode usar
    `st.write`, `tabela_html`, `badge`, etc.) — use um `lambda` para capturar
    os dados da linha clicada."""
    st.session_state[CHAVE_DETALHES_PENDENTE] = {"titulo": titulo, "render": render}
    _modal_detalhes()


def _acoes_da_linha(linha: dict) -> list[dict]:
    """Normaliza as ações de uma linha para a forma genérica
    `[{"icone", "ajuda", "ao_clicar"}, ...]`, aceitando também o atalho
    antigo `ao_editar`/`ao_excluir` (ainda usado em Cadastros)."""
    if "acoes" in linha:
        return [acao for acao in linha["acoes"] if acao is not None]

    acoes = []
    if linha.get("ao_editar") is not None:
        acoes.append({"icone": ":material/edit:", "ajuda": "Editar", "ao_clicar": linha["ao_editar"]})
    if linha.get("ao_excluir") is not None:
        acoes.append({"icone": ":material/delete:", "ajuda": "Excluir", "ao_clicar": linha["ao_excluir"]})
    return acoes


def tabela_acoes(colunas: list[str], pesos: list[int], linhas: list[dict], chave_tabela: str, rodape: str | None = None):
    """Tabela interativa com uma coluna final "Ações" feita com `st.columns()`
    estilizados — ao contrário de `tabela_html`, aqui os botões de cada linha
    são widgets nativos de verdade, o que permite abrir modais (`@st.dialog`)
    a partir de qualquer linha (editar, excluir, ver detalhes, avançar
    status, cancelar, etc.).

    Cada item de `linhas` é um dict com:
      - "chave": identificador único da linha (string ou número);
      - "valores": lista de HTML já formatado, uma string por coluna de `colunas`;
      - "acoes": lista de dicts `{"icone": ":material/...:", "ajuda": "Texto",
        "ao_clicar": função sem argumentos}` — uma por botão, na ordem desejada
        (use `None` em vez de um dict para pular uma ação condicionalmente, ou
        simplesmente não a inclua na lista);

    Por compatibilidade, uma linha também pode usar `"ao_editar"`/`"ao_excluir"`
    (funções sem argumentos ou `None`) em vez de `"acoes"`.

    Use dentro de um bloco `with cartao(...):` para obter o card branco ao redor.
    """
    if not linhas:
        st.markdown('<div class="floria-tabela-vazia">Nenhum registro encontrado.</div>', unsafe_allow_html=True)
        return

    pesos_completos = list(pesos) + [1]

    with st.container(key=f"tabela_cab_{chave_tabela}"):
        colunas_cabecalho = st.columns(pesos_completos)
        for coluna_widget, nome_coluna in zip(colunas_cabecalho[:-1], colunas):
            coluna_widget.markdown(f'<span class="floria-th">{nome_coluna}</span>', unsafe_allow_html=True)
        colunas_cabecalho[-1].markdown('<span class="floria-th">Ações</span>', unsafe_allow_html=True)

    for linha in linhas:
        with st.container(key=f"tabela_lin_{chave_tabela}_{linha['chave']}"):
            colunas_linha = st.columns(pesos_completos)
            for indice, (coluna_widget, valor) in enumerate(zip(colunas_linha[:-1], linha["valores"])):
                if indice == 0:
                    classe_celula = "floria-td-principal"
                else:
                    classe_celula = "floria-td"
                coluna_widget.markdown(f'<span class="{classe_celula}">{valor}</span>', unsafe_allow_html=True)

            acoes = _acoes_da_linha(linha)

            with colunas_linha[-1]:
                if acoes:
                    colunas_acoes = st.columns(len(acoes))
                    for coluna_acao, acao in zip(colunas_acoes, acoes):
                        with coluna_acao:
                            clicou = st.button(
                                "",
                                icon=acao["icone"],
                                key=f"acao_{chave_tabela}_{linha['chave']}_{acao['ajuda']}",
                                help=acao["ajuda"],
                            )
                            if clicou:
                                acao["ao_clicar"]()

    if rodape is not None:
        st.markdown(f'<div class="floria-tabela-rodape">{rodape}</div>', unsafe_allow_html=True)
