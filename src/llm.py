import json
import os
from urllib import error, request


class LLMClient:
    def __init__(self):
        self.api_url = os.getenv("ECOM_AI_API_URL", "").strip()
        self.api_key = os.getenv("ECOM_AI_API_KEY", "").strip()
        self.model = os.getenv("ECOM_AI_MODEL", "").strip()

    def enabled(self):
        return bool(self.api_url and self.api_key)

    def generate(self, system_prompt, user_prompt):
        if not self.enabled():
            return None

        payload = {
            "model": self.model or "default",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        req = request.Request(
            self.api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except (error.URLError, error.HTTPError, TimeoutError, json.JSONDecodeError):
            return None

        if isinstance(data, dict):
            if isinstance(data.get("output_text"), str):
                return data["output_text"].strip()
            choices = data.get("choices") or []
            if choices:
                message = choices[0].get("message") or {}
                content = message.get("content")
                if isinstance(content, str):
                    return content.strip()

        return None
