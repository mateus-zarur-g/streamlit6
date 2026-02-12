import streamlit as st
import pandas as pd
import os
from datetime import datetime
import time

# ==================================================
# CONFIGURAÇÃO DA PÁGINA
# ==================================================
st.set_page_config(
    page_title="Promon - Portal de Projetos",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ==================================================
# LOGO
# ==================================================
logo = "Zarur_project/logo_promon.png"

def exibir_logo():
    try:
        st.image(logo, width=220)
    except:
        st.header("Promon")

# ==================================================
# CONTROLE DE SESSÃO
# ==================================================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

# ==================================================
# AUTENTICAÇÃO MULTIUSUÁRIO
# ==================================================
def autenticar(usuario, senha):
    for user in st.secrets["auth"]["users"]:
        if usuario == user["username"] and senha == user["password"]:
            return True
    return False

# ==================================================
# TELA DE LOGIN
# ==================================================
def tela_login():
    st.markdown("<br>", unsafe_allow_html=True)
    exibir_logo()
    st.markdown("---")
    st.markdown("### Acesso ao Portal")

    with st.form("login_form"):
        usuario = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar")

    if entrar:
        if autenticar(usuario, senha):
            st.session_state.authenticated = True
            st.session_state.usuario_logado = usuario
            st.success("Login realizado com sucesso!")
            st.rerun()
        else:
            st.error("Usuário ou senha incorretos.")

# ==================================================
# BLOQUEIO SE NÃO AUTENTICADO
# ==================================================
if not st.session_state.authenticated:
    tela_login()
    st.stop()

# ==================================================
# ESTILIZAÇÃO
# ==================================================
st.markdown(
    """
    <style>
    .stApp { background-color: #F5F7FA; color: #0B3C6D; }
    label, h1, h2, h3, h4, h5, h6,
    .stTextInput > label, .stButton > button, .stFileUploader label {
        color: #0B3C6D !important;
    }
    .stButton > button {
        background-color: #F36F21;
        color: white;
        font-weight: bold;
        border-radius: 6px;
        border: none;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #d85f1d;
        color: white;
    }
    [data-testid="stSidebar"] {
        background-color: #e1e5eb;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==================================================
# PÁGINA 1 - PROCESSAMENTO DE ARQUIVOS
# ==================================================
def pagina_principal():
    exibir_logo()
    st.markdown("---")
    st.subheader("Processamento de Arquivos")

    with st.form("form_upload_principal"):
        nome_projeto = st.text_input(
            "Nome do Projeto *",
            placeholder="Digite o nome do projeto"
        )

        arquivos_entrada = st.file_uploader(
            "Selecione os arquivos para envio",
            accept_multiple_files=True,
            type=["zip", "pdf", "xlsx", "xls", "csv", "docx"]
        )

        submitted = st.form_submit_button("Enviar e Processar")

    if submitted:
        if not nome_projeto.strip():
            st.warning("⚠️ O nome do projeto é obrigatório.")
            return

        if not arquivos_entrada:
            st.warning("⚠️ Insira pelo menos um arquivo.")
            return

        with st.spinner("Enviando arquivos..."):
            time.sleep(2)

        st.success(f"✅ Projeto **{nome_projeto}** — Upload concluído")

        st.markdown("### Arquivos Recebidos")
        for arquivo in arquivos_entrada:
            tamanho_mb = arquivo.size / (1024 * 1024)
            if arquivo.name.lower().endswith(".zip"):
                st.write(f"📦 {arquivo.name} — {tamanho_mb:.2f} MB")
            else:
                st.write(f"📄 {arquivo.name} — {tamanho_mb:.2f} MB")

        st.info("ℹ️ Área reservada para processamento e download")

# ==================================================
# PÁGINA 2 - CADASTRO DE GABARITO
# ==================================================
def pagina_cadastro():
    exibir_logo()
    st.markdown("---")
    st.subheader("Cadastro de Informações do Projeto")

    if "num_campos" not in st.session_state:
        st.session_state.num_campos = 1
    if "num_logos" not in st.session_state:
        st.session_state.num_logos = 1

    def add_campo(): st.session_state.num_campos += 1
    def rem_campo():
        if st.session_state.num_campos > 1:
            st.session_state.num_campos -= 1

    def add_logo(): st.session_state.num_logos += 1
    def rem_logo():
        if st.session_state.num_logos > 1:
            st.session_state.num_logos -= 1

    c1, c2, c3, c4 = st.columns(4)
    with c1: st.button("➕ Campo", on_click=add_campo)
    with c2: st.button("➖ Campo", on_click=rem_campo)
    with c3: st.button("➕ Logo", on_click=add_logo)
    with c4: st.button("➖ Logo", on_click=rem_logo)

    with st.form("form_gabarito"):
        nome_projeto = st.text_input("Nome do Projeto")

        logos = []
        for i in range(st.session_state.num_logos):
            logo_file = st.file_uploader(
                f"Logo {i+1}",
                type=["png", "jpg", "jpeg"],
                key=f"logo_{i}"
            )
            logos.append(logo_file)

        chaves, valores = [], []
        for i in range(st.session_state.num_campos):
            col1, col2 = st.columns([2, 3])
            chaves.append(col1.text_input(f"Chave {i+1}", key=f"k_{i}"))
            valores.append(col2.text_input(f"Valor {i+1}", key=f"v_{i}"))

        salvar = st.form_submit_button("Salvar Gabarito")

    if salvar:
        if not nome_projeto:
            st.warning("⚠️ Nome do projeto obrigatório.")
            return

        os.makedirs("logos", exist_ok=True)
        logos_salvas = []

        for logo_file in logos:
            if logo_file:
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                caminho = f"logos/{ts}_{logo_file.name}"
                with open(caminho, "wb") as f:
                    f.write(logo_file.getbuffer())
                logos_salvas.append(caminho)

        dados = {
            "nome_projeto": nome_projeto,
            "logos": "; ".join(logos_salvas),
            "data": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        for k, v in zip(chaves, valores):
            if k.strip():
                dados[k] = v

        df_novo = pd.DataFrame([dados])

        if os.path.exists("dados.csv"):
            df = pd.read_csv("dados.csv")
            df = pd.concat([df, df_novo], ignore_index=True)
        else:
            df = df_novo

        df.to_csv("dados.csv", index=False)

        st.success("✅ Gabarito salvo com sucesso!")

# ==================================================
# MENU LATERAL
# ==================================================
def main():
    st.sidebar.image(logo, use_container_width=True)
    st.sidebar.markdown(f"👤 **Usuário:** {st.session_state.usuario_logado}")

    if st.sidebar.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.session_state.usuario_logado = None
        st.rerun()

    with st.sidebar.expander("☰ Menu", expanded=False):
        opcao = st.radio(
            "Navegação",
            ("Processamento de Arquivos", "Salvar Gabarito"),
            label_visibility="collapsed"
        )

    if opcao == "Processamento de Arquivos":
        pagina_principal()
    else:
        pagina_cadastro()

# ==================================================
main()