import os
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "opencode-lite"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "primary_provider": "ollama",
    "fallback_provider": "openrouter",
    "ollama": {
        "base_url": "http://localhost:11434",
        "model": "qwen2.5-coder:7b"
    },
    "openrouter": {
        "api_key": "",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "mistralai/mistral-7b-instruct:free"
    },
    "groq": {
        "api_key": "",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "mixtral-8x7b-32768"
    },
    "free_apis": [
        {
            "name": "OpenRouter (free models)",
            "url": "https://openrouter.ai/api/v1",
            "models": [
                "mistralai/mistral-7b-instruct:free",
                "huggingfaceh4/zephyr-7b-beta:free",
                "microsoft/phi-3-mini-128k-instruct:free"
            ],
            "needs_key": True,
            "key_env": "OPENROUTER_API_KEY"
        },
        {
            "name": "Groq (free tier)",
            "url": "https://api.groq.com/openai/v1",
            "models": [
                "mixtral-8x7b-32768",
                "llama3-70b-8192",
                "llama3-8b-8192",
                "gemma2-9b-it"
            ],
            "needs_key": True,
            "key_env": "GROQ_API_KEY"
        },
        {
            "name": "GitHub Models (free)",
            "url": "https://models.inference.ai.azure.com",
            "models": [
                "gpt-4o-mini",
                "gpt-4o",
                "Llama-3.1-70B-Instruct",
                "Llama-3.1-8B-Instruct"
            ],
            "needs_key": True,
            "key_env": "GITHUB_TOKEN"
        },
        {
            "name": "Together AI (free tier)",
            "url": "https://api.together.xyz/v1",
            "models": [
                "mistralai/Mixtral-8x7B-Instruct-v0.1",
                "meta-llama/Llama-3-8b-chat-hf"
            ],
            "needs_key": True,
            "key_env": "TOGETHER_API_KEY"
        }
    ]
}


def _load_dotenv():
    env_path = Path(".env")
    if not env_path.exists():
        env_path = Path.home() / ".config" / "opencode-lite" / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key, val = key.strip(), val.strip().strip("\"'")
            if key and not os.environ.get(key):
                os.environ[key] = val


def load_config():
    _load_dotenv()
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE) as f:
                user = json.load(f)
            cfg = DEFAULT_CONFIG.copy()
            cfg.update(user)
            return cfg
        except Exception:
            pass
    return DEFAULT_CONFIG.copy()


def save_config(cfg):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(cfg, f, indent=2)
