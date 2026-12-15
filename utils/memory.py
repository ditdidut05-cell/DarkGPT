
import streamlit as st
from supabase import create_client

def get_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

def init_memory():
    pass

def save_memory(content):
    supabase = get_supabase()
    supabase.table("user_memory").insert({
        "content": content
    }).execute()

def get_memories():
    supabase = get_supabase()
    response = (
        supabase.table("user_memory")
        .select("id, content")
        .order("id")
        .execute()
    )
    return [
        (item["id"], item["content"])
        for item in response.data
    ]

def delete_memory(memory_id):
    supabase = get_supabase()
    supabase.table("user_memory").delete().eq(
        "id", memory_id
    ).execute()
    
