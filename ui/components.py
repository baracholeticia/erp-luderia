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
    """Banner amarelo claro no topo das páginas, com `flower.jpg` ao fundo."""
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

    html_card = (
        '<div class="floria-card">'
        '<div class="floria-card-topo">'
        f'<div class="floria-card-icone" style="background-color:{paleta["fundo"]}; color:{paleta["texto"]};">'
        f'<i class="bi {icone}"></i>'
        "</div>"
        f'<div class="floria-card-label">{label}</div>'
        "</div>"
        f'<div class="floria-card-valor">{valor}</div>'
        f"{html_rodape}"
        "</div>"
    )
    st.markdown(html_card, unsafe_allow_html=True)


def badge(texto: str, cor: str = "cinza") -> str:
    """HTML de uma pílula colorida com uma bolinha antes do texto."""
    paleta = CORES_BADGE.get(cor, CORES_BADGE["cinza"])
    return (
        f'<span class="floria-badge" style="background-color:{paleta["fundo"]}; color:{paleta["texto"]};">'
        f'<span class="floria-badge-dot" style="background-color:{paleta["texto"]};"></span>{texto}'
        f"</span>"
    )


@contextmanager
def cartao(titulo: str | None = None, subtitulo: str | None = None):
    """Card branco para widgets e tabelas ficarem dentro do mesmo card."""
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
    """Botão verde padronizado que abre um modal `@st.dialog` de criação."""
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


def tabela_html(colunas: list[str], linhas: list[list[str]], rodape: str | None = None, larguras: list[str] | None = None):
    """Tabela HTML; cada célula já deve vir formatada (badges incluídos)."""
    if not linhas:
        st.markdown('<div class="floria-tabela-vazia">Nenhum registro encontrado.</div>', unsafe_allow_html=True)
        return

    if larguras is not None:
        colgroup_html = "<colgroup>" + "".join(f'<col style="width:{largura};">' for largura in larguras) + "</colgroup>"
    else:
        colgroup_html = ""

    cabecalho_html = "".join(f"<th>{coluna}</th>" for coluna in colunas)

    linhas_html = ""
    for linha in linhas:
        celulas_html = "".join(f"<td>{valor}</td>" for valor in linha)
        linhas_html += f"<tr>{celulas_html}</tr>"

    if larguras is not None:
        classe_tabela = "floria-tabela floria-tabela-compacta"
    else:
        classe_tabela = "floria-tabela"

    html_tabela = (
        '<div class="floria-tabela-wrapper">'
        f'<table class="{classe_tabela}">'
        f"{colgroup_html}"
        f"<thead><tr>{cabecalho_html}</tr></thead>"
        f"<tbody>{linhas_html}</tbody>"
        "</table>"
        "</div>"
    )
    st.markdown(html_tabela, unsafe_allow_html=True)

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
    """Guarda um resultado para virar toast no próximo rerun"""
    if sucesso:
        st.session_state[CHAVE_MENSAGEM_PENDENTE] = ("sucesso", mensagem)
    else:
        st.session_state[CHAVE_MENSAGEM_PENDENTE] = ("erro", mensagem)


def mostrar_mensagem_pendente():
    """Exibe, uma única vez, o resultado pendente de uma ação de modal."""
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
    """Modal de confirmação padrão antes de uma ação sensível"""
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
    """Modal padrão de visualização de detalhes."""
    st.session_state[CHAVE_DETALHES_PENDENTE] = {"titulo": titulo, "render": render}
    _modal_detalhes()


def _acoes_da_linha(linha: dict) -> list[dict]:
    """Normaliza as ações da linha"""
    if "acoes" in linha:
        return [acao for acao in linha["acoes"] if acao is not None]

    acoes = []
    if linha.get("ao_editar") is not None:
        acoes.append({"icone": ":material/edit:", "ajuda": "Editar", "ao_clicar": linha["ao_editar"]})
    if linha.get("ao_excluir") is not None:
        acoes.append({"icone": ":material/delete:", "ajuda": "Excluir", "ao_clicar": linha["ao_excluir"]})
    return acoes


def tabela_acoes(colunas: list[str], pesos: list[int], linhas: list[dict], chave_tabela: str, rodape: str | None = None):
    """Tabela com coluna "Ações" de botões nativos."""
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
