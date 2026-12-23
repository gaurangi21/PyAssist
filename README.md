# PyAssist

PyAssist is a conversational Python learning dashboard with optional AI model integration, offline lessons, static code tools and quizzes.

## Features

1. **Conversational Q&A** - Open-ended answers through Ollama or OpenAI, with recent conversation context.
2. **Code explanation** - Describe Python statements using the abstract syntax tree.
3. **Automated debugging** - Flag syntax errors and selected patterns such as literal division by zero, invalid literal indexes and mutable defaults.
4. **Interactive quiz** - Practice with 15 randomized questions and immediate feedback.
5. **Chat history** - Review, clear or export the current session as JSON.
6. **Offline fallback** - Search 44 curated Python lessons, including Python history and its creator.

## Run on macOS

Open Terminal inside the PyAssist folder and run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the URL printed in Terminal, usually http://localhost:8501. If the port is busy, add `--server.port 8502` to the last command.

## Enable conversational AI

Choose one provider in the sidebar.

### Ollama

Install Ollama from https://ollama.com/download. Start the Ollama app, then download the model in Terminal

```bash
ollama pull qwen2.5:3b
```

If the Ollama service is not running, start it with `ollama serve`. Select **Ollama** in PyAssist and leave the model as `qwen2.5:3b`, or enter another installed model name. The default connection is local at 127.0.0.1:11434. Model downloads need internet and disk space.

### OpenAI

Create an API key at https://platform.openai.com/api-keys. Select **OpenAI** in the sidebar and enter the key in the password field, or set `OPENAI_API_KEY` in the environment before starting PyAssist. Set the model name to one available to your API account. The default can be changed with `PYASSIST_OPENAI_MODEL`.

OpenAI requests send the question and, when context is enabled, up to 16 recent messages to OpenAI. API usage can incur charges. Keep API keys out of source files and Git commits.

### Offline lessons

Select **Offline lessons** for the fixed knowledge base. If the selected AI provider is unavailable, PyAssist reports the connection problem and tries the offline lessons. Open-ended answers require a working model connection.

## Try it

- Ask “Who introduced Python?” and follow up with “Why was it named Python?”
- Open **Explain code** or **Debug code** to analyze a snippet without executing it.
- Open **Python quiz** for practice and **Chat history** to export the session.
- Chat accepts fenced Python snippets. Put “debug” before the snippet for static checks when offline.

## Tests

```bash
python -m unittest discover -s tests -v
```

Python 3.11 or newer is recommended. Model answers can be inaccurate. Static checks cover selected patterns and do not execute submitted code. Chat history is held in the current Streamlit session.

## Project structure

```
app.py                    Streamlit dashboard
pyassist/ai.py            Optional AI providers
pyassist/knowledge.py     Offline lesson retrieval
pyassist/code_tools.py    Static explanations and checks
data/                     Lessons and quiz questions
ui/theme.css              Dashboard styles
tests/                    Automated tests
```
