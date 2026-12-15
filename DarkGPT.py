
import streamlit as st
import hmac

st.set_page_config(
    page_title="DarkGPT",
    page_icon="🌑",
    layout="wide"
)

# LOGIN SYSTEM
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔐 DarkGPT Login")
    st.write("Log masuk untuk menggunakan DarkGPT.")

    password = st.text_input(
        "Masukkan kata laluan",
        type="password"
    )

    if st.button("Log In"):
        correct_password = st.secrets.get(
            "DARKGPT_PASSWORD", ""
        )

        if correct_password and hmac.compare_digest(
            password, correct_password
        ):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Kata laluan salah.")

    st.stop()

# MAIN PAGE
st.title("🌑 DarkGPT")
st.success("Login berjaya!")

if st.button("Buka Chat DarkGPT"):
    st.switch_page("pages/DarkGPT.py")

if st.button("Log Out"):
    st.session_state.authenticated = False
    st.rerun()
    
