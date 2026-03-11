"""
demo.py — Run a scripted demo of the Smart News Digest Agent.
No user input required; great for showing off in a README gif.
"""

from src.agent import run_agent

DEMO_QUERIES = [
    "What's happening with artificial intelligence this week?",
    "Give me a quick briefing on climate change news and save the digest.",
]

if __name__ == "__main__":
    print("=" * 60)
    print("  SMART NEWS DIGEST AGENT — DEMO RUN")
    print("=" * 60)
    for query in DEMO_QUERIES:
        run_agent(query)
        print("\n" + "-" * 60 + "\n")
