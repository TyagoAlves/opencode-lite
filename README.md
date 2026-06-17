# OpenCode Lite — Assistente de Programação com IA

> **🤖 Assistente de programação com IA local** — gratuito, open-source, sem dependência de nuvem.  
> Use modelos open-source via **Ollama** ou APIs gratuitas (OpenRouter, Groq, GitHub Models).

OpenCode Lite é um assistente de programação com inteligência artificial que roda localmente na sua máquina. Inspirado no OpenCode, ele usa **tool calling** para executar comandos, ler/escrever arquivos, buscar código e muito mais — tudo automaticamente.

## Funcionalidades

| Funcionalidade | Descrição |
|----------------|-----------|
| **Tool Calling automático** | O modelo decide quando e qual ferramenta usar baseado no contexto |
| **8 Ferramentas integradas** | bash, read, write, edit, grep, glob, web_fetch, list |
| **Multi-provider** | Ollama (local), OpenRouter, Groq — todos com opções gratuitas |
| **Fallback parser** | Extrai chamadas de ferramenta mesmo quando o modelo não usa o formato oficial |
| **Histórico de conversa** | Mantém contexto entre mensagens para respostas coerentes |
| **CLI Moderna** | Interface colorida com `rich`, markdown, syntax highlighting |
| **Configuração persistente** | Salva provider, modelo e chaves em `~/.config/opencode-lite/` |
| **100% Local (opcional)** | Com Ollama, seus dados nunca saem da máquina |

## Estrutura do Projeto

```
opencode-lite/
├── main.py              # Entry point (executável)
├── __main__.py          # Suporte a python -m
├── cli.py               # Loop principal (CLI interativa)
├── llm.py               # Cliente LLM (Ollama nativo + OpenAI)
├── tools.py             # 8 ferramentas + execução
├── config.py            # Gerenciamento de configuração
├── run.sh               # Script de execução
├── requirements.txt     # Dependências (rich, httpx)
└── docs/
    └── index.html       # Documentação completa
```

## Arquitetura

```
Usuário ──> cli.py ──> llm.py ──> Ollama/API
                 ▲                  │
                 │           ┌──────▼──────┐
                 │           │  Resposta   │
                 │           │ contém      │
                 │           │ tool_calls? │
                 │           └──┬───┬──────┘
                 │              │   │
                 │           Sim │   │ Não
                 │              │   │
                 │     ┌────────┘   │
                 │     ▼           ▼
                 │  Executa    Exibe
                 │  ferramenta resposta
                 │     │
                 └─────┘
              (loop até não
               ter tool_calls)
```

### Componentes

| Componente | Responsabilidade |
|------------|------------------|
| `cli.py` | Interface com usuário, comandos (/help, /exit), ciclo tool calling |
| `llm.py` | Comunicação com APIs (Ollama nativo + OpenAI compatível) |
| `tools.py` | Definição das 8 ferramentas (formato OpenAI function calling) |
| `config.py` | Configuração persistente em JSON |

## Instalação

### Pré-requisitos

- Python 3.10+
- [Ollama](https://ollama.com) instalado (para uso local)
- Modelo baixado: `ollama pull qwen2.5-coder:7b` ou `ollama pull llama3.2:3b`

### Instalação rápida

```bash
# Clonar
git clone https://github.com/TyagoAlves/opencode-lite.git
cd opencode-lite

# Instalar dependências
pip install -r requirements.txt

# Executar
python3 main.py
```

### Atalho no PATH

```bash
ln -sf ~/opencode-lite/run.sh ~/.local/bin/opencode-lite
# Agora pode rodar de qualquer lugar:
opencode-lite
```

## Quickstart

```bash
$ opencode-lite

╔══════════════════════════════════════╗
║        OpenCode Lite - IA           ║
╚══════════════════════════════════════╝

[you] qual a versão do Python?

  ⚡ bash {"command": "python3 --version"}
╭────────────────── bash ──────────────────╮
│ Python 3.12.3                            │
╰──────────────────────────────────────────╯
╭────────────── 🤖 Resposta ───────────────╮
│ Python 3.12.3 está instalado!            │
╰──────────────────────────────────────────╯
```

## Ferramentas

| Ferramenta | Descrição | Parâmetros |
|------------|-----------|------------|
| `bash` | Executa comandos no terminal | `command` (req), `workdir`, `timeout` |
| `read` | Lê arquivos ou lista diretórios | `path` (req), `offset`, `limit` |
| `write` | Cria/sobrescreve arquivos | `path` (req), `content` (req) |
| `edit` | Substitui texto em arquivos | `path` (req), `old_string` (req), `new_string` (req), `replace_all` |
| `grep` | Busca regex em arquivos | `pattern` (req), `path`, `include` |
| `glob` | Encontra arquivos por padrão | `pattern` (req), `path` |
| `web_fetch` | Fetch de URLs | `url` (req) |
| `list` | Lista diretório | `path` |

## Providers

### Ollama (local) — Recomendado

Modelos locais gratuitos.100% offline e privado.

| Modelo | Parâmetros | Contexto |
|--------|------------|----------|
| `qwen2.5-coder:7b` | 7.6B | 32K |
| `qwen2.5-coder:3b` | 3.1B | 32K |
| `llama3.2:3b` | 3.2B | 131K |
| `llama3.2:1b` | 1.2B | 131K |

### OpenRouter (gratuito)

Modelos gratuitos via API. Chave em [openrouter.ai/keys](https://openrouter.ai/keys).

Modelos gratuitos: `mistralai/mistral-7b-instruct:free`, `huggingfaceh4/zephyr-7b-beta:free`, `microsoft/phi-3-mini-128k-instruct:free`

### Groq (gratuito)

Inferência ultrarrápida. Chave em [console.groq.com/keys](https://console.groq.com/keys).

Modelos: `mixtral-8x7b-32768`, `llama3-70b-8192`, `llama3-8b-8192`, `gemma2-9b-it`

### GitHub Models (gratuito)

Modelos via GitHub Token. Chave em [github.com/settings/tokens](https://github.com/settings/tokens).

Modelos: `gpt-4o-mini`, `gpt-4o`, `Llama-3.1-70B-Instruct`, `Llama-3.1-8B-Instruct`

### Together AI (gratuito)

Chave em [together.ai](https://together.ai).

Modelos: `mistralai/Mixtral-8x7B-Instruct-v0.1`, `meta-llama/Llama-3-8b-chat-hf`

## Comandos

| Comando | Descrição |
|---------|-----------|
| `/help` | Mostra ajuda completa |
| `/exit` ou `/quit` | Sai do programa |
| `/model <nome>` | Troca o modelo (ex: `/model llama3.2:3b`) |
| `/provider <nome>` | Troca o provider (ollama, openrouter, groq) |
| `/providers` | Lista providers e modelos disponíveis |
| `/reset` | Limpa o histórico da conversa |
| `/config` | Mostra configuração atual |
| `/key <provider> <key>` | Configura chave de API |

## Exemplos

### Buscar arquivos por padrão

```bash
[you] encontre todos os arquivos .py no projeto

  ⚡ glob {"pattern": "**/*.py"}
╭────────────────── glob ──────────────────╮
│ /home/tyago/opencode-lite/main.py        │
│ /home/tyago/opencode-lite/cli.py         │
│ /home/tyago/opencode-lite/llm.py         │
│ /home/tyago/opencode-lite/tools.py       │
╰──────────────────────────────────────────╯
```

### Criar e editar arquivos

```bash
[you] crie um arquivo hello.py com um print

  ⚡ write {"path": "hello.py", "content": "print('Hello World!')"}
  ⚡ bash {"command": "python3 hello.py"}
╭────────────────── bash ──────────────────╮
│ Hello World!                             │
╰──────────────────────────────────────────╯
```

### Buscar conteúdo em arquivos

```bash
[you] procure por 'def main' nos arquivos

  ⚡ grep {"pattern": "def main", "include": "*.py"}
╭────────────────── grep ──────────────────╮
│ cli.py:118:def main():                   │
╰──────────────────────────────────────────╯
```

### Fetch de API pública

```bash
[you] busque o JSON de https://api.github.com/repos/TyagoAlves/opencode-lite

  ⚡ web_fetch {"url": "https://api.github.com/repos/TyagoAlves/opencode-lite"}
╭────────────── web_fetch ───────────────╮
│ {"name": "opencode-lite", ...}         │
╰────────────────────────────────────────╯
```

## Configuração

Arquivo: `~/.config/opencode-lite/config.json`

```json
{
  "primary_provider": "ollama",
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
  }
}
```

## FAQ

**Precisa de internet para usar?**
Com Ollama (local), não. Com OpenRouter/Groq, sim.

**Quanto custa?**
100% gratuito com Ollama. OpenRouter e Groq têm modelos gratuitos.

**Qual modelo usar?**
`qwen2.5-coder:7b` é o mais capaz. `llama3.2:3b` é mais rápido. `llama3.2:1b` para máquinas fracas.

**Como configurar uma API key?**
Use `/key openrouter sk-xxx` ou defina a variável de ambiente (`OPENROUTER_API_KEY`, `GROQ_API_KEY`, etc.).

## Troubleshooting

### Erro de conexão com Ollama

```bash
# Verificar se o Ollama está rodando
ollama serve

# Verificar modelos disponíveis
ollama list
```

### Modelo não usa ferramentas

Alguns modelos pequenos podem não usar tool calling corretamente. Tente:
- `/model qwen2.5-coder:7b` (mais capaz)
- `/model llama3.2:3b` (bom suporte a tools)

## Licenciamento

100% open source. Construído sobre Python, Ollama, rich e httpx.

---

**Documentação completa:** [docs/index.html](https://tyagoalves.github.io/opencode-lite/)
