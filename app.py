import streamlit as st
import pandas as pd
import sqlite3
import hashlib
from fpdf import FPDF

# Banco de dados
conn = sqlite3.connect('usuarios.db', check_same_thread=False)
c = conn.cursor()

def criar_tabela():
    c.execute('CREATE TABLE IF NOT EXISTS users(username TEXT PRIMARY KEY, password TEXT, status TEXT, role TEXT)')
    c.execute('SELECT * FROM users WHERE username="admin"')
    if not c.fetchone():
        senha_admin = hashlib.sha256("admin123".encode()).hexdigest()
        c.execute('INSERT INTO users VALUES ("admin", ?, "ativo", "admin")', (senha_admin,))
        conn.commit()

criar_tabela()

st.set_page_config(page_title="LiquidaPro", layout="wide")

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    st.title("⚖️ LiquidaPro - Login")
    u = st.text_input("Usuário")
    p = st.text_input("Senha", type="password")
    if st.button("Entrar"):
        pw_h = hashlib.sha256(p.encode()).hexdigest()
        c.execute('SELECT * FROM users WHERE username=? AND password=?', (u, pw_h))
        res = c.fetchone()
        if res:
            if res[2] == 'ativo':
                st.session_state.update({'logged_in': True, 'username': res[0], 'role': res[3]})
                st.rerun()
            else: st.error("Acesso suspenso.")
        else: st.error("Login incorreto.")
else:
    st.sidebar.write(f"Usuário: {st.session_state['username']}")
    if st.sidebar.button("Sair"):
        st.session_state['logged_in'] = False
        st.rerun()

    if st.session_state['role'] == 'admin':
        st.title("Painel Administrador")
        users = pd.read_sql("SELECT username, status FROM users WHERE role='cliente'", conn)
        st.table(users)
        new_u = st.text_input("Nome do Cliente")
        new_p = st.text_input("Senha do Cliente")
        if st.button("Ativar"):
            h = hashlib.sha256(new_p.encode()).hexdigest()
            c.execute("INSERT INTO users VALUES (?, ?, 'ativo', 'cliente')", (new_u, h))
            conn.commit()
            st.success("Ativado!"); st.rerun()
    else:
        st.title("🧮 Calculadora Jurídica")
        val = st.number_input("Valor", value=1000.0)
        jur = st.number_input("Juros (%)", value=1.0)
        if st.button("Calcular"):
            st.success(f"Total: R$ {val * (1 + jur/100):,.2f}")
