# 🚀 Ira AI Assistant - Setup Guide

Ira is a fully local, auto-driven AI assistant built for Mac. She uses Ollama (llama3) as her brain and supports memory, knowledge retrieval, tool execution, coding assistance, and QA.

## 🛠 Prerequisites

1.  **Ollama**: Install from [ollama.com](https://ollama.com).
2.  **Model**: Run `ollama pull llama3` in your terminal.
3.  **Python**: Ensure you have Python 3.8+ installed.

## 📥 Installation

1.  Navigate to the project folder:
    ```bash
    cd /Users/albertamac/Desktop/Ira
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## 🏃‍♂️ How to Run

Simply run:
```bash
python main.py
```

## 🧠 Features Walkthrough

### 1. Dynamic Onboarding
On the first run, Ira will not ask generic questions. She will converse with you in Hinglish to understand who you are and what you need, then extract that into `memory.json`.

### 2. Knowledge System
- Ask: "Ira, Flutter ke baare mein seekh lo"
- Ira will query the LLM to learn the topic, store a summary in `knowledge/topics/`, and be able to recall it later.

### 3. Tool Execution (AI-Driven)
- "Ira, search for best tech blogs" -> Triggers `search_google`.
- "Ira, play some Lofi music" -> Triggers `play_music` (Spotify).
- "Ira, delete file test.txt" -> Triggers `delete_file` (with safety confirmation if high risk).

### 4. Coding & QA Agents
- "Ira, review this project" -> Reads current directory, analyzes code, and reports.
- "Ira, run QA on this folder" -> Generates test cases and looks for bugs.

## 📁 Project Structure

```
ira/
├── main.py             # Entry point & Main loop
├── brain/              # Ollama client, Onboarding logic
├── memory/             # Persistent JSON memory store
├── knowledge/          # Documentation & Topic summaries
├── agent/              # Planner (AI decisions) & Executor
├── tools/              # Dynamic tool registry (Browser, Terminal, etc.)
├── safety/             # Risk assessment layer
├── personality/        # Voice, Tone, and Colors
├── coding/             # Code analysis & File generation
└── qa/                 # Automated test case generation
```

## 🛑 Safety First
Ira classifies every action. Commands like `rm -rf /` are hard-blocked. High-risk actions will prompt you: *"Pakka karna chahte ho?"*
