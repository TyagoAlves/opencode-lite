import os
import sys
import json
import shlex
import subprocess
from pathlib import Path

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "bash",
            "description": "Execute comandos bash no sistema. Use para instalar pacotes, rodar scripts, compilar, testar, etc. O working directory padrão é o home do usuário.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": "Comando bash para executar"
                    },
                    "workdir": {
                        "type": "string",
                        "description": "Diretório de trabalho (opcional, default: home)",
                        "default": None
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout em ms (opcional, default: 120000)",
                        "default": 120000
                    }
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read",
            "description": "Lê o conteúdo de um arquivo ou lista diretório. Retorna o conteúdo com números de linha.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Caminho absoluto do arquivo ou diretório"
                    },
                    "offset": {
                        "type": "integer",
                        "description": "Linha inicial (opcional, 1-indexed)",
                        "default": None
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Máximo de linhas (opcional)",
                        "default": None
                    }
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write",
            "description": "Escreve conteúdo em um arquivo. Cria diretórios intermediários se necessário. CUIDADO: Isso sobrescreve o arquivo existente!",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Caminho absoluto do arquivo"
                    },
                    "content": {
                        "type": "string",
                        "description": "Conteúdo completo do arquivo"
                    }
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "edit",
            "description": "Faz substituição de texto em um arquivo. Procura por old_string (NÃO vazio) e substitui por new_string. Use replace_all para substituir todas as ocorrências.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Caminho absoluto do arquivo"
                    },
                    "old_string": {
                        "type": "string",
                        "description": "Texto a ser substituído (deve existir no arquivo)"
                    },
                    "new_string": {
                        "type": "string",
                        "description": "Texto de substituição"
                    },
                    "replace_all": {
                        "type": "boolean",
                        "description": "Substituir todas as ocorrências (opcional)",
                        "default": False
                    }
                },
                "required": ["path", "old_string", "new_string"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "grep",
            "description": "Busca por padrões regex no conteúdo de arquivos. Similar ao grep -r. Retorna arquivos e linhas com match.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "Padrão regex para buscar"
                    },
                    "path": {
                        "type": "string",
                        "description": "Diretório para buscar (opcional, default: home)"
                    },
                    "include": {
                        "type": "string",
                        "description": "Filtro de arquivo (ex: *.py, *.{ts,tsx}) (opcional)"
                    }
                },
                "required": ["pattern"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "glob",
            "description": "Busca arquivos por padrão glob. Ex: **/*.py, src/**/*.ts, **/package.json",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {
                        "type": "string",
                        "description": "Padrão glob para buscar"
                    },
                    "path": {
                        "type": "string",
                        "description": "Diretório base (opcional, default: home)"
                    }
                },
                "required": ["pattern"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "web_fetch",
            "description": "Faz requisição HTTP GET para uma URL e retorna o conteúdo. Útil para buscar documentação, APIs públicas, etc.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "URL para fazer fetch"
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list",
            "description": "Lista o conteúdo de um diretório.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Caminho do diretório (opcional, default: .)"
                    }
                },
                "required": []
            }
        }
    }
]


def execute_bash(command, workdir=None, timeout=120000):
    try:
        workdir = workdir or os.path.expanduser("~")
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout / 1000,
            cwd=workdir
        )
        output = ""
        if result.stdout:
            output += result.stdout
        if result.stderr:
            if output:
                output += "\n"
            output += result.stderr
        if result.returncode != 0:
            output += f"\n(exit code: {result.returncode})"
        if not output:
            output = "(comando executado sem saída)"
        return output[:50000]
    except subprocess.TimeoutExpired:
        return f"(timeout após {timeout}ms)"
    except Exception as e:
        return f"(erro: {e})"


def execute_read(path, offset=None, limit=None):
    try:
        p = Path(path).expanduser().resolve()
        if not p.exists():
            return f"(arquivo não encontrado: {path})"
        if p.is_dir():
            items = []
            for entry in sorted(p.iterdir()):
                suffix = "/" if entry.is_dir() else ""
                items.append(f"{entry.name}{suffix}")
            return "\n".join(items) if items else "(diretório vazio)"
        content = p.read_text(encoding="utf-8", errors="replace")
        lines = content.split("\n")
        if offset is not None:
            lines = lines[offset - 1:]
        if limit is not None:
            lines = lines[:limit]
        result = "\n".join(
            f"{i + (offset or 1)}: {line}"
            for i, line in enumerate(lines)
        )
        return result or "(arquivo vazio)"
    except Exception as e:
        return f"(erro: {e})"


def execute_write(path, content):
    try:
        p = Path(path).expanduser().resolve()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"(arquivo salvo: {path})"
    except Exception as e:
        return f"(erro: {e})"


def execute_edit(path, old_string, new_string, replace_all=False):
    try:
        if not old_string:
            return "(erro: old_string não pode estar vazio. Especifique o texto exato a ser substituído.)"
        p = Path(path).expanduser().resolve()
        if not p.exists():
            return f"(arquivo não encontrado: {path})"
        content = p.read_text(encoding="utf-8")
        if old_string not in content:
            return f"(texto não encontrado no arquivo: {old_string})"
        if replace_all:
            new_content = content.replace(old_string, new_string)
        else:
            new_content = content.replace(old_string, new_string, 1)
            count = content.count(old_string)
            if count > 1:
                return (f"(atenção: {count} ocorrências encontradas, apenas 1 substituída. "
                        f"Use replace_all=True para substituir todas)")
        p.write_text(new_content, encoding="utf-8")
        return f"(arquivo atualizado: {path})"
    except Exception as e:
        return f"(erro: {e})"


def execute_grep(pattern, path=None, include=None):
    try:
        base = Path(path).expanduser().resolve() if path else Path.home()
        cmd = ["rg", "-n", pattern, str(base)]
        if include:
            cmd.extend(["-g", include])
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            return result.stdout[:30000] or "(sem resultados)"
        elif result.returncode == 1:
            return "(sem resultados)"
        else:
            return result.stderr[:5000]
    except FileNotFoundError:
        try:
            cmd = ["grep", "-rn", pattern, str(base)]
            if include:
                cmd.extend(["--include", include])
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30
            )
            if result.returncode == 0:
                return result.stdout[:30000] or "(sem resultados)"
            else:
                return "(sem resultados)"
        except Exception as e:
            return f"(erro: {e})"
    except Exception as e:
        return f"(erro: {e})"


def execute_glob(pattern, path=None):
    try:
        from glob import glob as glob_match
        base = Path(path).expanduser().resolve() if path else Path.home()
        matches = glob_match(pattern, root_dir=base, recursive=True)
        matches = [str(base / m) for m in matches[:200]]
        return "\n".join(matches) if matches else "(sem resultados)"
    except Exception as e:
        return f"(erro: {e})"


def execute_web_fetch(url):
    try:
        import httpx
        r = httpx.get(url, follow_redirects=True, timeout=30)
        content_type = r.headers.get("content-type", "")
        if "text" in content_type or "json" in content_type or "html" in content_type:
            return r.text[:30000]
        return f"(conteúdo binário: {content_type}, {len(r.content)} bytes)"
    except Exception as e:
        return f"(erro ao buscar URL: {e})"


def execute_list(path="."):
    return execute_read(path)


TOOL_EXECUTORS = {
    "bash": execute_bash,
    "read": execute_read,
    "write": execute_write,
    "edit": execute_edit,
    "grep": execute_grep,
    "glob": execute_glob,
    "web_fetch": execute_web_fetch,
    "list": execute_list,
}


def execute_tool(name, args):
    if name not in TOOL_EXECUTORS:
        return f"(ferramenta desconhecida: {name})"
    try:
        return TOOL_EXECUTORS[name](**args)
    except Exception as e:
        return f"(erro ao executar {name}: {e})"
