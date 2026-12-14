import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="My Personal AI", page_icon="✨", layout="centered")
st.title("✨ My Personal AI")

api_key = os.environ.get("GEMINI_API_KEY") or st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

with st.sidebar:
    st.header("Settings")
    use_search = st.toggle("🌐 Live Google Search", value=True)
    uploaded_file = st.file_uploader(
        "📎 Attach Image, PDF, or CSV",
        type=["png", "jpg", "jpeg", "pdf", "csv", "txt"]
    )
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

    if uploaded_file is not None:
        file_part = types.Part.from_bytes(
            data=uploaded_file.getvalue(),
            mime_type=uploaded_file.type or "application/octet-stream"
        )
        history[-1].parts.append(file_part)

    config_args = {"system_instruction": system_prompt}
    if use_search:
        config_args["tools"] = [{"google_search": {}}]

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
)
            reply_text = None
            last_error = ""
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=history,
                        config=types.GenerateContentConfig(**config_args)
                    )
                    reply_text = response.text
                    break
                except Exception as e:
                    last_error = str(e)
                    if "503" in last_error or "429" in last_error:
                        continue
                    else:
                        reply_text = f"Error: {last_error}"
                        break

            if not reply_text:
                reply_text = f"Servers are temporarily busy ({last_error}). Wait 30 seconds and try again."

            st.markdown(reply_text)
            st.session_state.messages.append({"role": "model", "text": reply_text})
