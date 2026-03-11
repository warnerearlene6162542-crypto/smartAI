# 🤖 Smart News Digest Agent

An AI agent built with Claude that autonomously fetches, summarizes, and saves news digests on any topic — powered by a **ReAct-style agentic loop**.

## How It Works

```
User Query → Agent Thinks → Calls Tools → Observes Results → Repeats → Final Answer
```

The agent has access to three tools and decides on its own how and when to use them:

| Tool | Description |
|---|---|
| `fetch_news` | Fetches latest articles via NewsAPI |
| `summarize_articles` | Uses Claude to distill articles into key points |
| `save_digest` | Persists the digest as a local JSON file |

## Architecture

```
smart-news-agent/
├── src/
│   └── agent.py        # Core agent loop + tool definitions
├── demo.py             # Scripted demo (no user input needed)
├── data/               # Saved digests (auto-created)
├── requirements.txt
├── .env.example
└── README.md
```

## Quickstart

```bash
# 1. Clone and install
git clone https://github.com/YOUR_USERNAME/smart-news-agent
cd smart-news-agent
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run interactive mode
python -m src.agent

# 4. Or run the demo
python demo.py
```

## Example Session

```
You: What's happening with AI this week?

[Tool] fetch_news({"topic": "artificial intelligence"})
[Tool] summarize_articles({"articles": [...], "focus": ""})

Agent:
• OpenAI and Google both unveiled new multimodal models with expanded context windows
• EU AI Act enforcement begins, affecting large model providers
• AI coding assistants now used by 60%+ of professional developers
• New research shows LLMs developing emergent reasoning capabilities
• Startup funding in AI agents surged 3x compared to last quarter
```

## API Keys

- **Anthropic**: [console.anthropic.com](https://console.anthropic.com)
- **NewsAPI** (optional): [newsapi.org](https://newsapi.org) — free tier available. The agent works in **demo mode** without it.

## Extending the Agent

Add new tools in `src/agent.py` by:
1. Writing a Python function
2. Adding a tool schema to the `TOOLS` list
3. Registering it in `TOOL_MAP`

The agent will autonomously learn to use your new tool from the description alone.

---

Built with [Anthropic Claude](https://anthropic.com) · Python 3.10+
