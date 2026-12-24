# PyAssist

## Python learning companion

PyAssist is a Python learning app with a conversational question-and-answer workspace, code explanation, static code checks, and a quiz. It can answer through a local Ollama model, the OpenAI API, or a small offline lesson collection.

## Contents

- [Project overview](#project-overview)
- [Features](#features)
- [Technologies](#technologies)
- [How PyAssist works](#how-pyassist-works)
- [Run PyAssist](#run-pyassist)
- [Choose an answer provider](#choose-an-answer-provider)
- [Use the learning tools](#use-the-learning-tools)
- [Advantages](#advantages)
- [Privacy and answer quality](#privacy-and-answer-quality)
- [Project structure](#project-structure)
- [Tests](#tests)
- [Knowledge content and credits](#knowledge-content-and-credits)

## Project overview

**Project name:** PyAssist

**Domain:** Artificial Intelligence and Machine Learning (AIML)

**Purpose:** Give Python learners one place to ask questions, inspect example code, practice common concepts, and review a chat session.

PyAssist combines normal Python code and a curated lesson collection with optional language-model providers. Ollama can run a downloaded model locally. OpenAI provides cloud-based model answers through an API. Offline lessons work without either provider, but cover only the topics in the included knowledge file.

## Features

### Conversational Python questions

Ask a Python question in natural language and follow up in the same session. With Ollama or OpenAI selected, PyAssist sends up to the last 16 conversation messages to the selected model for context. If the provider is offline or unavailable, the app attempts to answer from its lesson collection.

### Python code explanation

Paste a code snippet to get a line-by-line description of its top-level statements, including assignments, functions, classes, imports, loops, and conditions. PyAssist uses Python's Abstract Syntax Tree (AST) parser. It reads the snippet without executing it.

### Static code debugger

Check Python syntax and a few selected patterns, such as literal division by zero, an index outside a literal list or tuple, mutable function defaults, and bare except clauses. Findings include a line number and a suggested next step. These checks do not run the code and do not detect every possible bug.

### Interactive quiz

Practice with 15 shuffled multiple-choice questions about Python fundamentals. Each response includes feedback and an explanation. The session shows the score and can be restarted.

### Chat history

Review the current session's messages, download them as a JSON file, or clear the session. History is kept in Streamlit's current browser session and is not a persistent database.

### Offline lessons

Search 44 curated Python lessons using topic titles, aliases, and text matching. The lesson collection includes explanations and sample snippets. Follow-up prompts can continue the previous lesson topic when conversation context is enabled.

## Technologies

| Technology | Role in PyAssist |
| --- | --- |
| Python | App logic, provider requests, lesson matching, quiz state, and code tools |
| Streamlit | Web interface, navigation, chat, inputs, quiz, and session state |
| Python AST | Parses submitted Python code for explanations and selected static checks |
| Python standard library | HTTP server requests, JSON, regular expressions, random quiz ordering, and file handling |
| Ollama | Optional local service for running an installed language model |
| OpenAI Responses API | Optional cloud model service for conversational answers |
| JSON | Stores the lesson collection and quiz questions |
| CSS | Defines PyAssist's pastel theme and layout styling |
| unittest | Tests the lesson matcher, code tools, and AI provider request handling |

PyAssist does not train a language model. It sends questions to the selected provider or searches the bundled lesson content. The explain and debug tools use Python syntax parsing and static rules, not a language model.

## How PyAssist works

1. The user chooses a workspace in the Streamlit sidebar and selects an answer provider.
2. A chat question is sent to the chosen backend. Ollama receives a local HTTP request at 127.0.0.1:11434. OpenAI receives an API request authenticated with an API key.
3. If offline lessons are selected, or a provider fails, PyAssist searches the local lesson collection and displays a matching explanation where available.
4. If a question includes a fenced Python snippet, PyAssist can explain it or run its static checks without executing the snippet.
5. Chat messages are stored in the current Streamlit session. The quiz keeps its question order, answers, and score in the same session.

## Run PyAssist

Use Python 3.11 or later. Open Terminal in the PyAssist project folder and run:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Open the URL printed in Terminal, usually http://localhost:8501. If the port is busy, run:

    python -m streamlit run app.py --server.port 8502

On a later session, activate the existing environment with `source .venv/bin/activate` before starting Streamlit.

## Choose an answer provider

Use the **Answer engine** controls in the sidebar. Changing the provider does not require changing the application code.

### Ollama

Ollama runs a language model on your computer. Install Ollama from its [official download page](https://ollama.com/download), start the Ollama app, and download a model. For example:

    ollama pull qwen2.5:3b

Select **Ollama** in PyAssist and enter the installed model name, such as `qwen2.5:3b`. The default local endpoint is 127.0.0.1:11434. If the service is not running, start it in a separate Terminal with `ollama serve`.

The model download requires internet access and disk space. After it is installed, model requests run locally on the computer hosting Ollama.

### OpenAI

Select **OpenAI** and enter an API key in the password field, or set the `OPENAI_API_KEY` environment variable before starting PyAssist. Enter a model name available to your API account. The OpenAI service requires internet access, and API use may incur charges.

When OpenAI is selected, PyAssist sends the question and, if conversation context is enabled, up to 16 recent messages to OpenAI. The request sets `store` to `false`. Avoid entering sensitive information in prompts.

### Offline lessons

Select **Offline lessons** to search the included 44 lessons without contacting a model service. This mode is useful for basic topic review. Questions outside its content may not receive a matching answer.

## Use the learning tools

- **Ask PyAssist:** Try a lesson question such as “Explain list comprehensions.” AI providers can answer open-ended questions. Offline mode is limited to the included lessons.
- **Explain code:** Paste a short snippet and select **Explain code**. PyAssist parses the code and describes supported statements.
- **Debug code:** Paste a snippet and select **Check code**. Findings cover syntax and selected common patterns.
- **Python quiz:** Select an answer, check it, read the explanation, and continue through the 15 questions.
- **Chat history:** Download the current conversation as JSON or clear it.

For code help in chat, you can paste a fenced Python snippet. Add the word “debug” before the snippet to request static checks when the offline or fallback path is used.

## Advantages

- **Multiple ways to learn:** combines questions, explanations, code checks, lessons, and quizzes in one workspace.
- **Flexible answers:** choose a local Ollama model, OpenAI, or offline lessons based on setup and needs.
- **Code is not executed:** explanation and debugging tools inspect Python syntax without running submitted snippets.
- **Contextual follow-ups:** the AI providers can receive recent turns, and offline follow-ups can continue the last matched lesson.
- **Useful feedback:** quiz answers include explanations, and static findings include a suggested next step.
- **Easy to run locally:** a small Streamlit app with one required dependency for the core interface.

## Privacy and answer quality

With Ollama selected, prompts go to the local Ollama service on the same computer unless the Ollama service itself has been configured differently. With Offline lessons selected, questions are checked against the local lesson collection. With OpenAI selected, the current question and optional recent conversation context are sent to OpenAI's API.

Chat history is held in the active Streamlit session. Downloaded history is saved only when the user chooses to download it. API keys should be provided through the password field or environment and must not be committed to source files.

Language-model answers can be inaccurate. Offline lesson matching can miss questions or select a nearby topic. Static code checks cover only specific patterns. Review explanations and suggested corrections before using them in a program.

## Project structure

    app.py                    Streamlit app and page flow
    pyassist/ai.py            Ollama and OpenAI provider requests
    pyassist/knowledge.py     Offline lesson search and context
    pyassist/code_tools.py    AST-based code explanations and checks
    data/knowledge.json       Curated Python lessons and examples
    data/quiz.json            Multiple-choice quiz content
    ui/theme.css              Pastel visual theme and responsive styling
    tests/test_ai.py          Provider and fallback tests
    tests/test_pyassist.py    Lesson matching and code tool tests
    requirements.txt          Core Streamlit dependency

## Tests

Run the Python test suite from the PyAssist project folder:

    python -m unittest discover -s tests -v

## Knowledge content and credits

The lesson collection and quiz questions are included as JSON files in the project. PyAssist does not rely on an external Python question dataset. Ollama and OpenAI are optional answer providers. Ollama and OpenAI model availability, access, and usage terms are managed by their respective providers.
