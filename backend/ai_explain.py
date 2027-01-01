"""
Turns a raw finding into a plain-language write-up.

Without an API key configured, this falls back to a template so the app
still works offline during your demo. To use a real AI model, set the
SAMRECON_AI_KEY environment variable and fill in call_model() below with
a request to your provider of choice.
"""
import os

API_KEY = os.environ.get("SAMRECON_AI_KEY")


def call_model(prompt):
    # Example using the Anthropic API, once API_KEY is set:
    #
    # import requests
    # r = requests.post("https://api.anthropic.com/v1/messages",
    #     headers={"x-api-key": API_KEY, "anthropic-version": "2023-06-01"},
    #     json={"model": "claude-sonnet-4-5", "max_tokens": 300,
    #           "messages": [{"role": "user", "content": prompt}]})
    # return r.json()["content"][0]["text"]
    raise NotImplementedError("Set SAMRECON_AI_KEY and fill in call_model to use a real model.")


def explain(finding):
    if API_KEY:
        try:
            prompt = (f"Explain this security finding to a junior developer in 2-3 sentences, "
                      f"plain language, then one clear fix:\n{finding['kind']}: {finding['detail']}")
            return call_model(prompt)
        except Exception:
            pass  # fall back below rather than break the report
    return finding["detail"]
