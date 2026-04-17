import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from agent import creer_agent, tools


st.set_page_config(page_title="Agent Financier LangChain", page_icon="💶", layout="wide")


def _init_state() -> None:
    if "agent" not in st.session_state:
        st.session_state.agent = creer_agent()
    if "messages" not in st.session_state:
        st.session_state.messages = []


def _reset() -> None:
    st.session_state.agent = creer_agent()
    st.session_state.messages = []


_init_state()

with st.sidebar:
    st.header("Outils disponibles")
    for t in tools:
        with st.expander(t.name):
            st.caption(t.description or "(sans description)")
    st.divider()
    if st.button("🔄 Réinitialiser la conversation", use_container_width=True):
        _reset()
        st.rerun()

st.title("Agent Financier 💶")
st.caption("Posez une question au sujet des clients, produits, marchés ou finances.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Votre question…")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("L'agent réfléchit…"):
            try:
                result = st.session_state.agent.invoke({"input": question})
                reponse = result.get("output", "(pas de réponse)")
            except Exception as exc:
                reponse = f"Erreur : {exc}"
        st.markdown(reponse)

    st.session_state.messages.append({"role": "assistant", "content": reponse})
