"""Run with streamlit run app.py. Uses a separately served model endpoint."""
import json
import os
from urllib.request import Request,urlopen
import streamlit as st
from evaluation.evaluate import BLUEPRINT

st.set_page_config(page_title="VentureMind AI",page_icon="💡")
st.title("VentureMind AI")
st.caption("Business planning in English and Tamil")
question=st.text_area("Business question / தொழில் தொடர்பான கேள்வி")
evidence=st.text_area("Evidence with source IDs / ஆதாரங்கள்")
endpoint=os.environ.get("MODEL_ENDPOINT","http://localhost:8000/v1/chat/completions")
model=os.environ.get("MODEL_NAME","VentureMind")
st.caption(f"Served model: {model}")
if st.button("Develop strategy / திட்டம் உருவாக்கு",disabled=not question.strip()):
    messages=[dict(role="system",content=BLUEPRINT),
              dict(role="user",content=f"Question\n{question}\n\nSupplied evidence\n{evidence or 'No evidence supplied.'}")]
    try:
        req=Request(endpoint,data=json.dumps(dict(model=model,messages=messages,temperature=0,max_tokens=2048)).encode(),
                    headers={"Content-Type":"application/json"})
        with st.spinner("Developing the analysis"):
            with urlopen(req,timeout=300) as r:
                answer=json.load(r)["choices"][0]["message"]["content"]
        st.markdown(answer)
        st.download_button("Download report",answer,"venturemind-report.md")
    except Exception as exc:
        st.error(f"The model endpoint could not complete the request ({type(exc).__name__}).")
