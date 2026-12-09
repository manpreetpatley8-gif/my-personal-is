import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="My Personal AI", page_icon="✨", layout="centered")
st.title("✨ My Personal AI")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

with st.sidebar:
    st.header("Settings")
    system_prompt = st.text_area(
        "AI Personality / Instructions:",
        value="You are a helpful, clear, and direct personal AI assistant.",
        height=100
    )
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    display_role = "assistant" if msg["role"] == "model" else "user"
    with st.chat_message(display_role):
        st.markdown(msg["text"])

if prompt := st.chat_input("Message your AI..."):
    st.session_state.messages.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history = [
        types.Content(
            role=m["role"],
            parts=[types.Part.from_text(text=m["text"])]
        )
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            models_to_try = ["gemini-3.5-flash-lite", "gemini-3.5-flash"]
            reply_text = None
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=history,
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt
                        )
                    )
                    reply_text = response.text
                    break
                except Exception as e:
                    if "503" in str(e) or "429" in str(e):
                        continue
                    else:
                        reply_text = f"Error: {e}"
                        break

            if not reply_text:
                reply_text = "Servers are temporarily busy. Wait 20 seconds and try again."

            st.markdown(reply_text)
            st.session_state.messages.append({"role": "model", "text": reply_text})
