"""Página genérica para módulos ainda não implementados nesta etapa."""

import streamlit as st

from ui.components import banner, topo


def renderizar(titulo: str, subtitulo: str):
    topo(titulo)
    banner(titulo, subtitulo)
    st.info(f"O módulo de {titulo} será implementado em uma próxima etapa.")
