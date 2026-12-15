
import streamlit as st
import sqlite3

from utils.groq_engine import get_bot_response

st.set_page_config(
    page_title="DarkGPT",
    page_icon="🌑",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database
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


def main():
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = 1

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

    # Sidebar
    if st.sidebar.button("✨ New Chat"):
        st.session_state.chat_history = []
        st.session_state.conversation_id += 1

    st.sidebar.write("Chat History")

    c.execute("SELECT DISTINCT conversation_id FROM chat_history")
    conversations = c.fetchall()

    for conv_id in reversed(conversations):
        c.execute(
            "SELECT content FROM chat_history "
            "WHERE conversation_id=? AND role='bot' LIMIT 1",
            (conv_id[0],)
        )

        first_response = c.fetchone()

        if first_response:
            label = " ".join(first_response[0].split()[:5])

            if st.sidebar.button(label, key=f"chat_{conv_id[0]}"):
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

    st.markdown("---")

    # Display existing messages
    for chat in st.session_state.chat_history:
        role = "assistant" if chat["role"] == "bot" else "user"

        with st.chat_message(role):
            st.markdown(chat["content"])

    # Chat input
    user_input = st.chat_input("Ask Anything ...")

    if user_input:
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("DarkGPT is thinking..."):
                response = get_bot_response(
                    user_input,
                    model
                )

            st.markdown(response)

        st.session_state.chat_history.append({
            "role": "bot",
            "content": response
        })

        c.execute(
            "INSERT INTO chat_history VALUES (?, ?, ?)",
            (st.session_state.conversation_id, "user", user_input)
        )

        c.execute(
            "INSERT INTO chat_history VALUES (?, ?, ?)",
            (st.session_state.conversation_id, "bot", response)
        )

        conn.commit()


if __name__ == "__main__":
    main()
        
