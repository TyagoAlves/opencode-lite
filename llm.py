import os
import json
import re
import httpx

from config import load_config


def get_system_prompt():
    return (
        "Você é um assistente de programação especializado em engenharia de software. "
        "Você tem acesso a ferramentas poderosas que pode usar para ajudar o usuário:\n"
        "- bash: executar comandos no terminal\n"
        "- read: ler arquivos\n"
        "- write: escrever/criar arquivos\n"
        "- edit: editar arquivos (substituir texto)\n"
        "- grep: buscar texto em arquivos\n"
        "- glob: encontrar arquivos por padrão\n"
        "- web_fetch: buscar conteúdo de URLs\n"
        "- list: listar diretórios\n\n"
        "REGRAS:\n"
        "1. Use as ferramentas disponíveis para TUDO que precisar fazer\n"
        "2. Se um resultado der erro, tente outra abordagem com ferramentas\n"
        "3. NUNCA dê apenas instruções - SEMPRE execute as ferramentas você mesmo\n"
        "4. Para ler código, use read. Para buscar, use grep/glob\n"
        "5. Ao criar arquivos, use write com o conteúdo completo\n"
        "6. Para editar, use edit com old_string/new_string\n"
        "7. Execute comandos bash para instalar, compilar, testar\n"
        "8. Seja conciso e direto nas respostas\n"
        "9. Responda em português\n"
        "10. NÃO pare ou mate processos\n"
        f"11. Trabalhe em {os.path.dirname(os.path.abspath(__file__))}\n\n"
        "IMPORTANTE: Continue usando ferramentas até completar a tarefa. "
        "Nunca pare no meio do caminho. Se uma ferramenta falhar, tente outra."
    )


class LLMClient:
    def __init__(self, provider="ollama", model=None):
        self.cfg = load_config()
        self.provider = provider
        self.base_url = self.cfg[provider]["base_url"].rstrip("/")
        self.model = model or self.cfg[provider].get("model")
        self.api_key = self.cfg[provider].get("api_key", "")
        if not self.api_key:
            env_key_map = {
                "openrouter": "OPENROUTER_API_KEY",
                "groq": "GROQ_API_KEY",
            }
            env_var = env_key_map.get(provider)
            if env_var:
                self.api_key = os.environ.get(env_var, "")

    def chat(self, messages, tools=None):
        if self.provider == "ollama":
            return self._chat_ollama(messages, tools)
        return self._chat_openai(messages, tools)

    def _chat_ollama(self, messages, tools=None):
        url = f"{self.base_url}/api/chat"
        body = {
            "model": self.model,
            "messages": _convert_messages_for_ollama(messages),
            "stream": False,
        }
        if tools:
            body["tools"] = tools

        try:
            with httpx.Client(timeout=180) as client:
                r = client.post(url, json=body)
                r.raise_for_status()
                data = r.json()
        except httpx.ConnectError:
            return {"error": f"Não foi possível conectar a {self.base_url}. Verifique se o servidor Ollama está rodando."}
        except httpx.TimeoutException:
            return {"error": "Timeout na requisição ao Ollama."}
        except httpx.HTTPStatusError as e:
            return {"error": f"Erro HTTP {e.response.status_code}: {e.response.text[:500]}"}
        except Exception as e:
            return {"error": f"Erro na requisição: {e}"}

        msg = data.get("message", {})
        result = {
            "role": msg.get("role", "assistant"),
            "content": msg.get("content", ""),
        }

        tool_calls = msg.get("tool_calls")
        if tool_calls:
            result["tool_calls"] = _normalize_tool_calls(tool_calls)
        else:
            parsed = _try_parse_tool_from_content(msg.get("content", ""))
            if parsed:
                result["tool_calls"] = parsed
                result["content"] = ""

        return result

    def _chat_openai(self, messages, tools=None):
        url = f"{self.base_url}/v1/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        body = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "temperature": 0.3,
            "max_tokens": 8192,
        }
        if tools:
            body["tools"] = tools
            body["tool_choice"] = "auto"

        try:
            with httpx.Client(timeout=120) as client:
                r = client.post(url, headers=headers, json=body)
                r.raise_for_status()
                data = r.json()
        except httpx.ConnectError:
            return {"error": f"Não foi possível conectar a {self.base_url}."}
        except httpx.TimeoutException:
            return {"error": "Timeout na requisição ao modelo."}
        except httpx.HTTPStatusError as e:
            return {"error": f"Erro HTTP {e.response.status_code}: {e.response.text[:500]}"}
        except Exception as e:
            return {"error": f"Erro na requisição: {e}"}

        choices = data.get("choices", [])
        if not choices:
            return {"error": "Resposta vazia do modelo"}

        msg = choices[0].get("message", {})
        result = {
            "role": msg.get("role", "assistant"),
            "content": msg.get("content", ""),
        }

        tool_calls = msg.get("tool_calls")
        if tool_calls:
            result["tool_calls"] = _normalize_tool_calls(tool_calls)

        return result


def _convert_messages_for_ollama(messages):
    converted = []
    for msg in messages:
        m = {"role": msg["role"]}
        if msg.get("content") is not None:
            m["content"] = msg["content"]
        if msg.get("tool_calls"):
            m["tool_calls"] = msg["tool_calls"]
        if msg["role"] == "tool":
            m["content"] = msg.get("content", "")
        converted.append(m)
    return converted


def _normalize_tool_calls(tool_calls):
    normalized = []
    for i, tc in enumerate(tool_calls):
        tc_id = tc.get("id", f"call_{i}")
        func = tc.get("function", {})

        if isinstance(func.get("arguments"), str):
            try:
                func["arguments"] = json.loads(func["arguments"])
            except (json.JSONDecodeError, TypeError):
                pass

        normalized.append({
            "id": tc_id,
            "type": "function",
            "function": {
                "name": func.get("name", "unknown"),
                "arguments": func.get("arguments", {}),
            }
        })
    return normalized


def _try_parse_tool_from_content(content):
    if not content or not content.strip():
        return None

    content = content.strip()

    code_block_match = re.search(r'```(?:json)?\s*(.*?)```', content, re.DOTALL)
    if code_block_match:
        inner = code_block_match.group(1).strip()
        parsed = _parse_tool_json(inner)
        if parsed:
            return parsed

    for pattern in [
        r'\{\s*"name"\s*:\s*"([^"]+)"\s*,\s*"(?:arguments|parameters)"\s*:\s*(\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*?\})\s*\}',
        r'\{\s*"name"\s*:\s*"([^"]+)"\s*,\s*"(?:arguments|parameters)"\s*:\s*(\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}\s*\}',
    ]:
        for match in re.finditer(pattern, content, re.DOTALL):
            name = match.group(1)
            args_str = match.group(2)
            try:
                args = json.loads(args_str)
            except json.JSONDecodeError:
                args = {}
            if name:
                return [{
                    "id": "call_fallback",
                    "type": "function",
                    "function": {
                        "name": name,
                        "arguments": args,
                    }
                }]

    return _parse_tool_json(content)


def _parse_tool_json(text):
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            name = data.get("name") or data.get("function")
            if name and isinstance(name, str):
                args = data.get("arguments") or data.get("parameters") or {}
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        args = {}
                return [{
                    "id": "call_fallback",
                    "type": "function",
                    "function": {
                        "name": name,
                        "arguments": args,
                    }
                }]
    except json.JSONDecodeError:
        pass
    return None
