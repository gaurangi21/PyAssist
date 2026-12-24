from pathlib import Path
import json
import os
import random
import re

import streamlit as st
from pyassist.knowledge import KnowledgeBase
from pyassist.code_tools import explain_code, debug_code
from pyassist.ai import chat as ai_chat, BackendError

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="PyAssist | Python learning desk", page_icon="🐍", layout="wide")
st.markdown("<style>" + (ROOT / "ui/theme.css").read_text() + "</style>", unsafe_allow_html=True)


@st.cache_resource
def knowledge():
    return KnowledgeBase()


kb = knowledge()
quiz_bank = json.loads((ROOT / "data/quiz.json").read_text())
state = st.session_state
if "messages" not in state:
    state.messages = []
if "topic" not in state:
    state.topic = None
if "quiz_order" not in state:
    state.quiz_order = random.sample(range(len(quiz_bank)), len(quiz_bank))
    state.quiz_index = 0
    state.quiz_answers = []

st.sidebar.markdown("""
<div class="brand"><span class="brand-mark">&gt;_</span><span>PyAssist</span></div>
<div class="brand-caption">PYTHON FIELD NOTES · STUDY 01</div>
""", unsafe_allow_html=True)
page = st.sidebar.radio("Workspace", ["Ask PyAssist", "Explain code", "Debug code", "Python quiz", "Chat history"])
st.sidebar.divider()
st.sidebar.markdown("#### Answer engine")
providers = ["Ollama", "OpenAI", "Offline lessons"]
provider = st.sidebar.selectbox("Chat provider", providers, index=1 if os.getenv("OPENAI_API_KEY") else 0)
model = ""
api_key = None
if provider == "Ollama":
    model = st.sidebar.text_input("Local model", value="qwen2.5:3b", key="ollama_model")
    st.sidebar.caption("Requires Ollama running on this computer. See README for setup.")
elif provider == "OpenAI":
    model = st.sidebar.text_input("Model name", value=os.getenv("PYASSIST_OPENAI_MODEL", "gpt-6.1-terra"), key="openai_model")
    api_key = st.sidebar.text_input("OpenAI API key", type="password",
                                   help="Leave blank to use OPENAI_API_KEY.")
    st.sidebar.caption("Chat turns are sent to OpenAI. API usage may incur charges.")
else:
    st.sidebar.caption("Search the curated lessons without an AI service.")
context_enabled = st.sidebar.checkbox("Use conversation context", value=True,
    help="Include recent chat turns with AI requests and use the last offline lesson for follow-ups.")


st.markdown("""
<div class="banner">
 <div class="banner-copy"><div class="kicker">FIELD NOTE 001 · PYTHON STUDY</div>
 <h1>Build your Python instinct.</h1>
 <p>Ask the why. Read the code. Try what you learned.</p></div>
 <div class="terminal-card" aria-hidden="true">
  <div class="terminal-top"><i></i><i></i><i></i></div>
  <div class="terminal-main"><span>&gt;&gt;&gt;</span> learn()</div>
  <div class="terminal-output">concept: <b>understood</b><br>next step: keep exploring</div>
 </div>
</div>
<div class="stats"><div><b>44</b><span>CURATED LESSONS</span></div>
<div><b>15</b><span>QUIZ QUESTIONS</span></div>
<div><b>04</b><span>WAYS TO PRACTISE</span></div></div>
""", unsafe_allow_html=True)


def respond(question):
    backend_error = None
    if provider != "Offline lessons":
        try:
            turns = state.messages if context_enabled else [{"role": "user", "text": question}]
            with st.spinner(f"Waiting for {provider}…"):
                answer = ai_chat(provider, turns, model, api_key)
            return {"text": answer, "topic": None}
        except BackendError as exc:
            backend_error = str(exc)

    fenced = re.search(r"```(?:python|py)?\s*\n(.*?)```", question, re.S | re.I)
    if fenced:
        code = fenced.group(1)
        if "debug" in question.lower():
            answer = format_debug(debug_code(code))
        else:
            answer = format_explanation(explain_code(code))
        if backend_error:
            answer = f"*AI connection unavailable: {backend_error} Using static analysis.*\n\n" + answer
        return {"text": answer, "topic": None}
    lesson, mode = kb.answer(question, state.topic if context_enabled else None)
    if not lesson:
        if backend_error:
            return {"text": f"{backend_error} Set up the selected provider in the sidebar for open-ended answers, or try an offline lesson.", "topic": None}
        return {"text": "I couldn't match that to an offline lesson. Try a different phrasing or select an AI provider in the sidebar.", "topic": None}
    intro = "Continuing the previous topic" if mode == "context" else "Python lesson"
    notice = f"*AI unavailable: {backend_error} Showing an offline lesson.*\n\n" if backend_error else ""
    return {"text": notice + f"**{intro} · {lesson['title']}**\n\n{lesson['answer']}\n\n```python\n{lesson['example']}\n```",
            "topic": lesson["id"]}


def format_debug(findings):
    if not findings:
        return "No issues were found by the available static checks. Runtime behavior may still differ."
    return "\n\n".join(f"**Line {f['line']} · {f['kind']}**\n\n{f['message']} {f['hint']}" for f in findings)


def format_explanation(result):
    if result["error"]:
        return result["error"]
    return "\n\n".join(f"**Line {s['line']}** · {s['description']}" for s in result["steps"]) or "No statements to explain."


if page == "Ask PyAssist":
    st.subheader("Ask a Python question")
    st.caption("Ask a question in natural language. Select an AI provider for open-ended answers, or use offline lessons.")
    if not state.messages:
        st.markdown("#### Start with a topic")
        cols = st.columns(3)
        for col, prompt in zip(cols, ["Explain list comprehensions", "What is a dictionary?", "How do functions work?"]):
            if col.button(prompt, width="stretch"):
                state.pending_prompt = prompt
    for message in state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["text"])
    typed = st.chat_input("Ask about Python…", max_chars=12000)
    prompt = typed or state.pop("pending_prompt", None)
    if prompt:
        state.messages.append({"role": "user", "text": prompt})
        answer = respond(prompt)
        state.messages.append({"role": "assistant", "text": answer["text"]})
        if answer["topic"]:
            state.topic = answer["topic"]
        st.rerun()

elif page in ("Explain code", "Debug code"):
    explaining = page == "Explain code"
    st.subheader("Python code explanation" if explaining else "Static code debugger")
    st.caption("Paste a short Python snippet. PyAssist parses the code without running it.")
    default = "def square(number):\n    return number * number\n\nprint(square(4))" if explaining else "scores = [72, 81]\nprint(scores[3])"
    source = st.text_area("Python code", default, height=240, max_chars=12000,
                          key="explain_source" if explaining else "debug_source")
    if st.button("Explain code" if explaining else "Check code", type="primary"):
        if not source.strip():
            st.warning("Enter some Python code first.")
        else:
            with st.container(border=True):
                if explaining:
                    st.markdown("#### Explanation")
                    st.markdown(format_explanation(explain_code(source)))
                else:
                    st.markdown("#### Findings")
                    findings = debug_code(source)
                    if findings:
                        st.markdown(format_debug(findings))
                    else:
                        st.info(format_debug(findings))
                    st.caption("Checks cover syntax and a few common patterns. They cannot detect every bug.")

elif page == "Python quiz":
    st.subheader("Interactive Python quiz")
    total = len(state.quiz_order)
    index = state.quiz_index
    score = sum(state.quiz_answers)
    st.progress(index / total, text=f"{index} of {total} questions completed")
    if index >= total:
        st.success(f"Quiz complete · {score} / {total} correct")
    else:
        item = quiz_bank[state.quiz_order[index]]
        st.caption(f"QUESTION {index+1:02d} / {total}")
        st.markdown("### " + item["question"])
        selected = st.radio("Choose an answer", item["options"], index=None, key=f"quiz_choice_{index}")
        if len(state.quiz_answers) == index:
            if st.button("Check answer", type="primary", disabled=selected is None):
                state.quiz_answers.append(selected == item["options"][item["answer"]])
                st.rerun()
        else:
            correct = state.quiz_answers[index]
            (st.success if correct else st.warning)("Correct!" if correct else "Not quite.")
            st.write("**Answer:**", item["options"][item["answer"]])
            st.caption(item["explanation"])
            if st.button("Next question", type="primary"):
                state.quiz_index += 1
                st.rerun()
    st.caption(f"Correct answers · {score}")
    if st.button("Restart quiz"):
        state.quiz_order = random.sample(range(len(quiz_bank)), len(quiz_bank))
        state.quiz_index = 0
        state.quiz_answers = []
        for key in list(state.keys()):
            if key.startswith("quiz_choice_"):
                del state[key]
        st.rerun()

else:
    st.subheader("Chat history")
    st.caption("History is kept for this browser session.")
    if state.messages:
        st.download_button("Download history as JSON", json.dumps(state.messages, indent=2),
                           "pyassist-history.json", "application/json")
        for message in state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["text"])
        if st.button("Clear session history"):
            state.messages = []
            state.topic = None
            st.rerun()
    else:
        st.info("Your conversation will appear here after you ask a question.")
