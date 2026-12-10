"""LLM access through an OpenAI-compatible chat API (DeepSeek by default)."""
import time
from dataclasses import dataclass


@dataclass
class LLMResult:
    """The outcome of one LLM call: text, token counts, seconds, and an error message if the call failed."""
    text: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0
    error: str = ""            # non-empty when the API call itself failed


class LLMClient:
    """One method, complete(). Never raises: a failed call returns text="" and an error message."""

    def __init__(self, api_key, base_url, model, disable_thinking=True, timeout=60.0):
        """Store the connection settings and the counters of calls, tokens and consecutive failures."""
        self.api_key, self.base_url, self.model = api_key, base_url, model
        self.disable_thinking, self.timeout = disable_thinking, timeout
        self._client = None
        self.calls = 0
        self.input_tokens = 0
        self.output_tokens = 0
        self.consecutive_failures = 0       # API-level failures in a row (network, auth, rate limit)

    def _get(self):
        """Create the API client on first use (so the program can start, and be tested, without it)."""
        if self._client is None:
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key, base_url=self.base_url,
                                  timeout=self.timeout, max_retries=1)
        return self._client

    def complete(self, role, system, user, json_mode=False, temperature=0.0, max_tokens=800):
        """Send one chat request and return an LLMResult.

        `role` only labels the call. json_mode asks for a JSON reply. Never raises: network, key or model-name
        errors come back as text='' plus an error message and count towards `consecutive_failures`.
        """
        start = time.time()
        self.calls += 1
        try:
            kwargs = dict(model=self.model,
                          messages=[{"role": "system", "content": system},
                                    {"role": "user", "content": user}],
                          temperature=temperature, max_tokens=max_tokens)
            if self.disable_thinking:
                kwargs["extra_body"] = {"thinking": {"type": "disabled"}}   # keeps temperature in effect
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}
            reply = self._get().chat.completions.create(**kwargs)
            text = (reply.choices[0].message.content or "").strip()
            usage = getattr(reply, "usage", None)
            tin = getattr(usage, "prompt_tokens", 0) or 0
            tout = getattr(usage, "completion_tokens", 0) or 0
            self.input_tokens += tin
            self.output_tokens += tout
            self.consecutive_failures = 0
            return LLMResult(text, tin, tout, time.time() - start)
        except Exception as e:                               # network, auth, rate limit, bad model name
            self.consecutive_failures += 1
            return LLMResult("", 0, 0, time.time() - start, error=f"{type(e).__name__}: {e}")
