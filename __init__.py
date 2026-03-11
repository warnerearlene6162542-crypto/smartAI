"""
Smart News Digest Agent
An AI agent that fetches news, summarizes topics, and answers questions.
Uses a ReAct-style loop: Think → Act → Observe → Repeat
"""

import os
import json
import requests
from datetime import datetime
from anthropic import Anthropic

client = Anthropic()

# ─── Tool Definitions ────────────────────────────────────────────────────────

def fetch_news(topic: str, max_articles: int = 5) -> dict:
    """Fetch latest news headlines for a topic using NewsAPI."""
    api_key = os.getenv("NEWS_API_KEY", "demo")
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": topic,
        "sortBy": "publishedAt",
        "pageSize": max_articles,
        "language": "en",
        "apiKey": api_key,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        if data.get("status") == "ok":
            articles = [
                {
                    "title": a["title"],
                    "source": a["source"]["name"],
                    "description": a.get("description", ""),
                    "publishedAt": a["publishedAt"],
                    "url": a["url"],
                }
                for a in data.get("articles", [])
            ]
            return {"success": True, "topic": topic, "articles": articles}
        else:
            # Return mock data when API key is not set (demo mode)
            return _mock_news(topic)
    except Exception as e:
        return _mock_news(topic)


def _mock_news(topic: str) -> dict:
    """Return mock news data for demo / testing without an API key."""
    return {
        "success": True,
        "topic": topic,
        "demo_mode": True,
        "articles": [
            {
                "title": f"Breaking: Major developments in {topic} sector",
                "source": "Demo News",
                "description": f"Experts say {topic} is transforming rapidly with new innovations announced this week.",
                "publishedAt": datetime.now().isoformat(),
                "url": "https://example.com/news/1",
            },
            {
                "title": f"{topic.capitalize()} startups raise record funding",
                "source": "Tech Digest",
                "description": f"Venture capital flows into {topic} reach all-time highs as demand surges.",
                "publishedAt": datetime.now().isoformat(),
                "url": "https://example.com/news/2",
            },
            {
                "title": f"What {topic} means for the future",
                "source": "Future Weekly",
                "description": f"Analysis piece exploring long-term implications of {topic} trends.",
                "publishedAt": datetime.now().isoformat(),
                "url": "https://example.com/news/3",
            },
        ],
    }


def summarize_articles(articles: list, focus: str = "") -> str:
    """Use Claude to summarize a list of articles into a concise digest."""
    articles_text = "\n\n".join(
        [f"- [{a['source']}] {a['title']}: {a['description']}" for a in articles]
    )
    focus_note = f" Focus on: {focus}." if focus else ""

    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": f"Summarize these news articles into 3-5 key bullet points.{focus_note}\n\n{articles_text}",
            }
        ],
    )
    return response.content[0].text


def save_digest(topic: str, summary: str) -> dict:
    """Save the digest to a local JSON file."""
    os.makedirs("data", exist_ok=True)
    filename = f"data/digest_{topic.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    payload = {"topic": topic, "generated_at": datetime.now().isoformat(), "summary": summary}
    with open(filename, "w") as f:
        json.dump(payload, f, indent=2)
    return {"saved": True, "filename": filename}


# ─── Tool Registry ────────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "fetch_news",
        "description": "Fetch the latest news articles on a given topic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "News topic to search for"},
                "max_articles": {"type": "integer", "description": "Max articles to return (default 5)"},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "summarize_articles",
        "description": "Summarize a list of news article dicts into a concise digest.",
        "input_schema": {
            "type": "object",
            "properties": {
                "articles": {"type": "array", "items": {"type": "object"}, "description": "List of article dicts"},
                "focus": {"type": "string", "description": "Optional focus angle for the summary"},
            },
            "required": ["articles"],
        },
    },
    {
        "name": "save_digest",
        "description": "Save a news digest summary to a local JSON file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "summary": {"type": "string"},
            },
            "required": ["topic", "summary"],
        },
    },
]

TOOL_MAP = {
    "fetch_news": fetch_news,
    "summarize_articles": summarize_articles,
    "save_digest": save_digest,
}

# ─── Agent Loop ───────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are a Smart News Digest Agent. Your job is to help users stay informed.

When a user asks about a topic:
1. Use fetch_news to get recent articles
2. Use summarize_articles to create a concise digest
3. Optionally save_digest if the user wants to keep it
4. Present the final summary clearly

Always be proactive — if you receive news data, immediately summarize it without waiting to be asked."""


def run_agent(user_message: str) -> str:
    """Run the agent for a single user message, executing tool calls as needed."""
    messages = [{"role": "user", "content": user_message}]
    print(f"\n{'='*60}")
    print(f"User: {user_message}")
    print(f"{'='*60}")

    while True:
        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Collect any text blocks
        text_output = " ".join(b.text for b in response.content if b.type == "text")
        if text_output:
            print(f"\nAgent: {text_output}")

        # If no tool use, we're done
        if response.stop_reason != "tool_use":
            return text_output

        # Execute tool calls
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            tool_name = block.name
            tool_input = block.input
            print(f"\n[Tool] {tool_name}({json.dumps(tool_input, indent=2)})")

            fn = TOOL_MAP.get(tool_name)
            result = fn(**tool_input) if fn else {"error": f"Unknown tool: {tool_name}"}
            print(f"[Result] {json.dumps(result, indent=2)[:300]}...")

            tool_results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(result)})

        # Feed results back into the conversation
        messages.append({"role": "assistant", "content": response.content})
        messages.append({"role": "user", "content": tool_results})


# ─── Interactive CLI ──────────────────────────────────────────────────────────

def main():
    print("\n🤖 Smart News Digest Agent")
    print("Ask me about any topic and I'll fetch, summarize, and optionally save a digest.")
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break
        if not user_input:
            continue
        run_agent(user_input)


if __name__ == "__main__":
    main()
