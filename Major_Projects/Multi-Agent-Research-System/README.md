# 🧠 Multi-Agent Research System

An AI-powered multi-agent research pipeline that automates web discovery, deep article reading, structured report writing, and automated quality critique. Built with **LangChain**, **OpenRouter**, **Google Gemini**, **Tavily Search**, **BeautifulSoup**, and **Streamlit**.

---

## ✨ Key Features

- **4-Stage Multi-Agent Pipeline**: Sequentially coordinates specialized agents and LCEL chains (`Search → Scrape → Write → Critique`).
- **Hybrid LLM Routing**: Uses OpenRouter (`openrouter/free`) for web search orchestration and Google Gemini (`gemini-3.5-flash`) for URL reading, report synthesis, and critical evaluation.
- **Interactive Streamlit UI (`app.py`)**:
  - Live 4-step progress stepper and status updates.
  - Collapsible step cards for search results, scraped content, draft report, and critic scorecard.
  - Sidebar API key status indicators and recent topic history.
  - Summary metrics (Critic Score, Report Word Count, Sources Found, Time Elapsed).
  - One-click export of generated reports in **Markdown (`.md`)** and **HTML (`.html`)** formats.
- **CLI Support (`pipeline.py`)**: Run the end-to-end research workflow directly from the terminal.

---

## 🏗️ Architecture & Workflow

```text
User Topic
   │
   ▼
1. Search Agent (agents.py -> build_search_agent)
   │  Model: openrouter/free (ChatOpenAI via OpenRouter)
   │  Tool:  web_search (Tavily API, up to 4 results)
   ▼
2. Reader Agent (agents.py -> build_reader_agent)
   │  Model: gemini-3.5-flash (ChatGoogleGenerativeAI)
   │  Tool:  scrape_url (requests + BeautifulSoup, up to 3,000 chars)
   ▼
3. Writer Chain (agents.py -> writer_chain)
   │  LCEL:  writer_prompt | model_gemini | StrOutputParser
   │  Out:   Structured report (Introduction, Key Findings, Conclusion, Sources)
   ▼
4. Critic Chain (agents.py -> critic_chain)
   │  LCEL:  critic_prompt | model_gemini | StrOutputParser
   │  Out:   Score (X/10), Strengths, Areas to Improve, One-line Verdict
```

---

## 📁 Project Structure

```text
Multi-Agent-Research-System/
├── app.py              # Streamlit web interface, live stepper UI, and export controls
├── pipeline.py         # Core run_research_pipeline() orchestrator and CLI entry point
├── agents.py           # LLM setups, Search/Reader agents, and Writer/Critic LCEL chains
├── tools.py            # LangChain @tool functions (web_search via Tavily, scrape_url via BS4)
├── requirements.txt    # Python package dependencies
├── .gitignore          # Excludes .env from version control
└── README.md           # Project documentation
```

---

## ⚙️ Prerequisites & Setup

### 1. Navigate to the Project Directory
```bash
cd Major_Projects/Multi-Agent-Research-System
```

### 2. Create & Activate a Virtual Environment (Recommended)
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root (`Multi-Agent-Research-System/.env`) with the following API keys:

```env
TAVILY_API_KEY=your_tavily_api_key
OPENROUTER_API_KEY=your_openrouter_api_key
GOOGLE_API_KEY=your_google_gemini_api_key
```

> **Note:** `agents.py` and `app.py` check both `GOOGLE_API_KEY` and `GEMINI_API_KEY`, so either variable name works for Google Gemini.

| Variable | Used By | Purpose |
| :--- | :--- | :--- |
| `TAVILY_API_KEY` | `tools.py` (`web_search`) | Fetches web search titles, URLs, and snippets via Tavily |
| `OPENROUTER_API_KEY` | `agents.py` (`model_open_router`) | Powers the Search Agent using `openrouter/free` |
| `GOOGLE_API_KEY` / `GEMINI_API_KEY` | `agents.py` (`model_gemini`) | Powers the Reader Agent, Writer Chain, and Critic Chain (`gemini-3.5-flash`) |

---

## 🚀 Usage

### Option 1: Streamlit Web App (Recommended)
Launch the interactive dashboard:
```bash
streamlit run app.py
```
1. Check the **API Key Status** badges in the sidebar to verify all keys are detected.
2. Enter a research topic (e.g., *"Quantum computing in drug discovery"*).
3. Click **🚀 Run Research Pipeline**.
4. Inspect each agent's output in the expandable cards and download the final report as `.md` or `.html`.

### Option 2: Command-Line Interface (CLI)
Run the pipeline directly in your terminal:
```bash
python pipeline.py
```
When prompted, enter your research topic. Each stage's output (`Search result`, `Scraped content`, `Final Report`, and `Critic Report`) will be printed to the console.

---

## 🛠️ Tech Stack

- **Agent & Chain Orchestration:** `langchain`, `langchain-core`, `langchain-openai`, `langchain-google-genai`
- **Web Search & Scraping:** `tavily-python`, `requests`, `beautifulsoup4`, `lxml`, `html5lib`
- **Frontend UI:** `streamlit`
- **Configuration & Utilities:** `python-dotenv`, `pydantic`, `tenacity`, `rich`, `orjson`, `tiktoken`
