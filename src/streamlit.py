import requests
import streamlit as st

API_BASE_URL = "http://localhost:8000"

st.set_page_config(page_title="Gerador de Guia de Projeto", page_icon="📚", layout="wide")
st.title("Gerador de Guia de Projeto de Software")
st.caption("Geração local de documentação técnica via Ollama")


@st.cache_data(ttl=15)
def fetch_models():
    response = requests.get(f"{API_BASE_URL}/models", timeout=10)
    response.raise_for_status()
    return response.json().get("models", [])


col_model, col_refresh = st.columns([6, 1])
with col_refresh:
    st.write("")
    st.write("")
    if st.button("Atualizar", use_container_width=True):
        fetch_models.clear()

try:
    models = fetch_models()
except requests.RequestException as exc:
    models = []
    st.error(f"Erro ao buscar modelos na API: {exc}")

with col_model:
    selected_model = st.selectbox(
        "Modelo Ollama",
        options=models,
        index=0 if models else None,
        placeholder="Nenhum modelo disponível",
    )

github_url = st.text_input(
    "URL do Repositório Git",
    placeholder="https://github.com/usuario/repositorio",
)

if st.button("Gerar Documentação", type="primary", disabled=not (selected_model and github_url.strip())):
    with st.spinner("Gerando documentação..."):
        try:
            response = requests.post(
                f"{API_BASE_URL}/generate",
                json={"github_url": github_url.strip(), "model": selected_model},
                timeout=3600,
            )
            if response.status_code == 200:
                st.session_state["result"] = response.json()
                st.success("Documentação gerada com sucesso.")
            else:
                st.error(f"Erro ({response.status_code}): {response.text}")
        except requests.RequestException as exc:
            st.error(f"Falha na requisição: {exc}")

result = st.session_state.get("result")
if result and result.get("documents"):
    st.divider()
    st.subheader(f"{result['repository']} — {result['model']}")

    docs = result["documents"]
    tabs = st.tabs(list(docs.keys()))

    for tab, (filename, content) in zip(tabs, docs.items()):
        with tab:
            st.download_button(
                label=f"Baixar {filename}",
                data=content,
                file_name=filename,
                mime="text/markdown",
                key=f"dl_{result['model']}_{result['repository']}_{filename}",
            )
            st.markdown(content)