
import streamlit as st
import sqlite3
import hmac

from utils.groq_engine import get_bot_response
from utils.memory import (
    init_memory,
    save_memory,
    get_memories,
    delete_memory
)

st.set_page_config(
    page_title="DarkGPT",
    page_icon="🌑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# LOGIN SYSTEM
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔐 DarkGPT Login")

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

# DATABASE
conn = sqlite3.connect("chat_history.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS chat_history (
    conversation_id INTEGER,
    role TEXT,
    content TEXT
)
""")
conn.commit()

init_memory()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "conversation_id" not in st.session_state:
    c.execute(
        "SELECT COALESCE(MAX(conversation_id), 0) FROM chat_history"
    )
    st.session_state.conversation_id = c.fetchone()[0] + 1


def main():

    columns = st.columns(3)

    with columns[0]:
        st.page_link(
            page="app.py",
            label="Back to Home",
            icon="🏠"
        )

    with columns[1]:
        st.header("DarkGPT")

    with columns[2]:
        model = "openai/gpt-oss-120b"
        st.selectbox(
            "Select Model",
            ["Groq GPT-OSS 120B"],
            disabled=True
        )

    # SIDEBAR
    if st.sidebar.button("Log Out"):
        st.session_state.authenticated = False
        st.session_state.chat_history = []
        st.rerun()

    if st.sidebar.button("✨ New Chat"):
        st.session_state.chat_history = []
        c.execute(
            "SELECT COALESCE(MAX(conversation_id), 0) FROM chat_history"
        )
        st.session_state.conversation_id = c.fetchone()[0] + 1

    st.sidebar.write("Chat History")

    c.execute(
        "SELECT DISTINCT conversation_id FROM chat_history"
    )
    conversations = c.fetchall()

    for conv_id in reversed(conversations):
        c.execute(
            "SELECT content FROM chat_history "
            "WHERE conversation_id=? AND role='user' LIMIT 1",
            (conv_id[0],)
        )
        first_message = c.fetchone()

        if first_message:
            label = " ".join(first_message[0].split()[:5])

            if st.sidebar.button(
                label,
                key=f"chat_{conv_id[0]}"
            ):
                st.session_state.chat_history = []

                c.execute(
                    "SELECT role, content FROM chat_history "
                    "WHERE conversation_id=?",
                    (conv_id[0],)
                )

                for role, content in c.fetchall():
                    st.session_state.chat_history.append({
                        "role": role,
                        "content": content
                    })

    if st.sidebar.button("Clear Chat History ✖️"):
        st.session_state.chat_history = []
        c.execute("DELETE FROM chat_history")
        conn.commit()

    # MEMORY MANAGEMENT
    st.sidebar.divider()
    st.sidebar.subheader("🧠 DarkGPT Memory")

    memory_text = st.sidebar.text_input(
        "Simpan memori baharu"
    )

    if st.sidebar.button("Save Memory"):
        if memory_text.strip():
            save_memory(memory_text.strip())
            st.sidebar.success("Memori disimpan!")
            st.rerun()
        else:
            st.sidebar.warning("Masukkan memori dahulu.")

    with st.sidebar.expander("Lihat Memori"):
        memories = get_memories()

        if not memories:
            st.write("Belum ada memori.")

        for memory_id, content in memories:
            st.write(content)

            if st.button(
                "Padam",
                key=f"delete_memory_{memory_id}"
            ):
                delete_memory(memory_id)
                st.rerun()

    # CHAT DISPLAY
    st.markdown("---")

    for chat in st.session_state.chat_history:
        role = (
            "assistant"
            if chat["role"] == "bot"
            else "user"
        )

        with st.chat_message(role):
            st.markdown(chat["content"])

    # CHAT INPUT
    user_input = st.chat_input("Ask Anything ...")

    if user_input:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        # LOAD MEMORY INTO AI CONTEXT
        memories = get_memories()

        memory_context = ""

        if memories:
            memory_context = (
                "Maklumat memori pengguna berikut. "
                "Gunakan jika berkaitan dengan soalan:\n"
            )

            for memory_id, content in memories:
                memory_context += f"- {content}\n"

        prompt = memory_context + "\nSoalan pengguna: " + user_input

        with st.chat_message("assistant"):
            with st.spinner("DarkGPT is thinking..."):
                response = get_bot_response(
                    prompt,
                    model
                )

            st.markdown(response)

        st.session_state.chat_history.append({
            "role": "bot",
            "content": response
        })

        c.execute(
            "INSERT INTO chat_history VALUES (?, ?, ?)",
            (
                st.session_state.conversation_id,
                "user",
                user_input
            )
        )

        c.execute(
            "INSERT INTO chat_history VALUES (?, ?, ?)",
            (
                st.session_state.conversation_id,
                "bot",
                response
            )
        )

        conn.commit()


if __name__ == "__main__":
    main()
        
