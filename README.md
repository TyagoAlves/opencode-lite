# OpenCode Lite — AI Coding Assistant

**Assistente de programação com IA, ferramentas integradas e execução local opcional.**

O OpenCode Lite é um assistente de programação desenvolvido em Python que utiliza modelos de linguagem para compreender solicitações, interagir com arquivos, executar comandos e auxiliar em tarefas de desenvolvimento.

Inspirado conceitualmente no OpenCode, o projeto implementa um fluxo de agente baseado em **Tool Calling**, permitindo que o modelo selecione ferramentas conforme o contexto da conversa.

Utilize modelos locais por meio do Ollama ou conecte provedores externos compatíveis.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CLI](https://img.shields.io/badge/Interface-CLI-5C5C5C)](#interface-cli)
[![AI](https://img.shields.io/badge/AI-Tool%20Calling-8A2BE2)](#arquitetura)
[![Local AI](https://img.shields.io/badge/Local%20AI-Ollama-2ea44f)](#ollama-local)
[![Providers](https://img.shields.io/badge/Providers-Multi--provider-blue)](#provedores)

---

## Índice

1. [Visão geral](#visão-geral)
2. [Funcionalidades](#funcionalidades)
3. [Arquitetura](#arquitetura)
4. [Ferramentas integradas](#ferramentas-integradas)
5. [Requisitos](#requisitos)
6. [Instalação](#instalação)
7. [Primeira execução](#primeira-execução)
8. [Provedores](#provedores)
9. [Comandos da CLI](#comandos-da-cli)
10. [Exemplos de utilização](#exemplos-de-utilização)
11. [Configuração](#configuração)
12. [Segurança e limitações](#segurança-e-limitações)
13. [Testes e desenvolvimento](#testes-e-desenvolvimento)
14. [Estrutura do projeto](#estrutura-do-projeto)
15. [Licença](#licença)

---

## Visão geral

O OpenCode Lite busca tornar a assistência de programação com inteligência artificial acessível por meio de uma interface de terminal simples e extensível.

Em vez de apenas responder perguntas, o agente pode solicitar a execução de ferramentas para interagir com o ambiente de desenvolvimento.

Entre as operações disponíveis estão:

- Executar comandos no terminal.
- Ler e criar arquivos.
- Editar trechos de código.
- Pesquisar conteúdo por expressão regular.
- Localizar arquivos por padrões.
- Consultar URLs.
- Listar diretórios.

O usuário conversa com o agente, o modelo interpreta a solicitação e, quando necessário, solicita uma ou mais ferramentas. Os resultados retornam ao modelo para continuar o processamento.

### Principais características

| Funcionalidade | Descrição |
|---|---|
| Tool Calling | Seleção automática de ferramentas pelo modelo. |
| 8 ferramentas integradas | Operações de terminal, arquivos, busca e consulta web. |
| Multi-provider | Integração com Ollama e provedores externos. |
| Fallback parser | Compatibilidade adicional para interpretar chamadas de ferramentas em respostas textuais. |
| Histórico de conversa | Preservação do contexto entre mensagens. |
| CLI interativa | Interface com cores, Markdown e destaque de sintaxe via Rich. |
| Configuração persistente | Armazenamento das preferências e configurações locais. |
| Execução local | Possibilidade de utilizar modelos via Ollama sem enviar prompts ao provedor de inferência em nuvem. |

## Funcionalidades

### Agente baseado em ferramentas

O modelo pode selecionar ferramentas conforme a necessidade da tarefa, evitando depender exclusivamente de respostas textuais.

Exemplo de fluxo:

1. O usuário solicita uma operação.
2. O modelo interpreta o pedido.
3. O modelo solicita uma ferramenta.
4. O OpenCode Lite executa a operação.
5. O resultado é devolvido ao modelo.
6. O ciclo continua até que o modelo produza uma resposta final.

### Multi-provider

A aplicação permite utilizar diferentes provedores de modelos de linguagem, incluindo:

- Ollama para inferência local.
- OpenRouter.
- Groq.
- GitHub Models.
- Together AI, conforme disponibilidade da implementação.

### Fallback parser

Alguns modelos podem não produzir chamadas de ferramentas no formato estruturado esperado.

O projeto inclui um parser alternativo para tentar interpretar chamadas representadas em texto.

Esse mecanismo amplia a compatibilidade, mas não garante que toda resposta textual represente uma chamada válida ou segura.

---

## Arquitetura

O projeto separa a interface, a comunicação com modelos, a execução das ferramentas e o gerenciamento de configurações.

```mermaid
flowchart TD
    A["Usuário"] --> B["CLI — cli.py"]
    B --> C["Cliente LLM — llm.py"]
    C --> D["Ollama / API externa"]
    D --> E{"Resposta contém tool_calls?"}
    E -->|Sim| F["Interpretar chamada"]
    E -->|Não| G["Exibir resposta"]
    F --> H["Executor de ferramentas — tools.py"]
    H --> I["Resultado da ferramenta"]
    I --> C
    G --> J["Próxima interação"]
    C -.-> K["Configuração — config.py"]
```

### Componentes

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Ponto de entrada da aplicação. |
| `__main__.py` | Permite executar o projeto com `python -m`. |
| `cli.py` | Interface interativa, comandos e ciclo de tool calling. |
| `llm.py` | Comunicação com Ollama e APIs compatíveis com OpenAI. |
| `tools.py` | Definição, interpretação e execução das oito ferramentas. |
| `config.py` | Gerenciamento das configurações persistentes. |

### Ciclo de execução

O agente utiliza um fluxo iterativo de interação com o modelo.

```text
Solicitação do usuário
        |
        v
Envio do contexto ao modelo
        |
        v
Análise da resposta
        |
        +----> Resposta final
        |
        +----> Chamada de ferramenta
                    |
                    v
              Execução local
                    |
                    v
              Retorno do resultado
                    |
                    v
              Nova chamada ao modelo
```

O ciclo termina quando o modelo retorna uma resposta sem novas chamadas de ferramentas ou quando ocorre uma condição de interrupção ou erro.

---

## Ferramentas integradas

O OpenCode Lite disponibiliza oito ferramentas para interação com o ambiente.

| Ferramenta | Responsabilidade | Parâmetros principais |
|---|---|---|
| `bash` | Executar comandos no terminal. | `command`, `workdir`, `timeout` |
| `read` | Ler arquivos ou listar diretórios. | `path`, `offset`, `limit` |
| `write` | Criar ou sobrescrever arquivos. | `path`, `content` |
| `edit` | Substituir conteúdo em arquivos. | `path`, `old_string`, `new_string`, `replace_all` |
| `grep` | Pesquisar expressões regulares. | `pattern`, `path`, `include` |
| `glob` | Localizar arquivos por padrões. | `pattern`, `path` |
| `web_fetch` | Consultar conteúdo de URLs. | `url` |
| `list` | Listar diretórios. | `path` |

### Exemplos de operações

**Terminal**

```bash
python3 --version
```

**Busca de arquivos**

```text
**/*.py
```

**Busca de conteúdo**

```text
pattern: def main
include: *.py
```

**Criação de arquivo**

```python
print("Hello World!")
```

As operações são executadas pelas ferramentas correspondentes, conforme as chamadas produzidas pelo modelo.

---

## Requisitos

### Ambiente

- Python 3.10 ou superior.
- pip.
- Terminal compatível com a biblioteca Rich.
- Conexão com a internet para provedores externos.
- Ollama instalado, caso queira utilizar modelos locais.

### Dependências Python

As dependências principais são:

| Biblioteca | Finalidade |
|---|---|
| `rich` | Interface de terminal, cores e formatação. |
| `httpx` | Comunicação HTTP com os provedores. |

As versões e dependências adicionais devem ser consultadas em `requirements.txt`.

---

## Instalação

Clone o repositório:

```bash
git clone https://github.com/TyagoAlves/opencode-lite.git

cd opencode-lite
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute:

```bash
python3 main.py
```

### Atalho no PATH

Em sistemas Linux, caso o script `run.sh` esteja configurado para execução:

```bash
mkdir -p ~/.local/bin

chmod +x run.sh

ln -sf "$(pwd)/run.sh" ~/.local/bin/opencode-lite
```

Certifique-se de que `~/.local/bin` esteja no PATH.

Depois:

```bash
opencode-lite
```

---

## Primeira execução

### Ollama local

Instale o [Ollama](https://ollama.com) e obtenha um modelo compatível:

```bash
ollama pull qwen2.5-coder:7b
```

Ou utilize uma opção menor:

```bash
ollama pull llama3.2:3b
```

Inicie o serviço Ollama:

```bash
ollama serve
```

Em outro terminal, execute:

```bash
python3 main.py
```

O modelo configurado deve estar disponível no Ollama.

### Exemplo de interação

```text
╔══════════════════════════════════════╗
║          OpenCode Lite - IA          ║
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

*Saída ilustrativa do fluxo de execução.*

---

## Provedores

O OpenCode Lite foi desenvolvido para trabalhar com diferentes provedores de modelos.

A disponibilidade efetiva depende dos adaptadores implementados no projeto, dos modelos disponibilizados por cada serviço e do suporte a chamadas de ferramentas.

### Ollama — inferência local

O [Ollama](https://ollama.com) permite executar modelos de linguagem na própria máquina.

Modelos apresentados como referências no projeto:

| Modelo | Tamanho aproximado | Perfil |
|---|---:|---|
| `qwen2.5-coder:7b` | 7,6B | Programação e tarefas de código. |
| `qwen2.5-coder:3b` | 3,1B | Alternativa menor para programação. |
| `llama3.2:3b` | 3,2B | Modelo compacto. |
| `llama3.2:1b` | 1,2B | Alternativa para máquinas com menos recursos. |

Os requisitos de memória, velocidade e qualidade variam conforme hardware, quantização e tamanho do contexto.

**Privacidade:** com Ollama local, as solicitações enviadas ao modelo podem permanecer na máquina. Entretanto, ferramentas como `web_fetch` e comandos que acessam a internet continuam podendo realizar conexões externas.

### OpenRouter

[OpenRouter](https://openrouter.ai/) oferece acesso a diferentes modelos por uma API unificada.

A disponibilidade de modelos gratuitos depende das condições atuais do serviço.

### Groq

[Groq](https://groq.com/) disponibiliza inferência por API, com foco em desempenho.

A seleção de modelos e os limites de uso dependem da oferta vigente.

### GitHub Models

[GitHub Models](https://github.com/marketplace/models) oferece acesso a modelos por meio de serviços associados ao GitHub.

A autenticação, os limites e os modelos disponíveis devem ser consultados na documentação atual do serviço.

### Together AI

[Together AI](https://www.together.ai/) oferece acesso a modelos por API.

A disponibilidade e os custos dependem do plano e das condições de utilização.

> **Compatibilidade:** a presença de um provedor nesta documentação não significa que todos os modelos ofereçam suporte equivalente a tool calling. Consulte a implementação e a documentação do serviço antes de escolher um modelo.

---

## Comandos da CLI

A interface disponibiliza comandos para controlar a sessão e as configurações.

| Comando | Descrição |
|---|---|
| `/help` | Exibe a ajuda. |
| `/exit` | Encerra a aplicação. |
| `/quit` | Encerra a aplicação. |
| `/model <nome>` | Seleciona outro modelo. |
| `/provider <nome>` | Seleciona outro provedor. |
| `/providers` | Lista provedores e modelos configurados. |
| `/reset` | Limpa o histórico da conversa. |
| `/config` | Exibe a configuração atual. |
| `/key <provider> <key>` | Configura uma chave de API. |

Os provedores aceitos pelo comando `/provider` dependem da implementação disponível na versão executada.

---

## Exemplos de utilização

### 1. Localizar arquivos

```text
[you] encontre todos os arquivos .py no projeto

⚡ glob {"pattern": "**/*.py"}
```

Resultado ilustrativo:

```text
main.py
cli.py
llm.py
tools.py
```

### 2. Criar e executar um arquivo

```text
[you] crie um arquivo hello.py com um print
```

O modelo pode solicitar:

```json
{
  "path": "hello.py",
  "content": "print('Hello World!')"
}
```

Depois, pode solicitar a execução:

```json
{
  "command": "python3 hello.py"
}
```

Resultado:

```text
Hello World!
```

### 3. Pesquisar conteúdo

```text
[you] procure por 'def main' nos arquivos Python
```

Chamada ilustrativa:

```json
{
  "pattern": "def main",
  "include": "*.py"
}
```

### 4. Consultar uma API pública

```text
[you] busque o JSON do repositório no GitHub
```

A ferramenta `web_fetch` pode consultar:

```text
https://api.github.com/repos/TyagoAlves/opencode-lite
```

Os exemplos demonstram o tipo de operação disponível. As chamadas reais dependem da interpretação do modelo.

---

## Configuração

O arquivo de configuração é armazenado em:

```text
~/.config/opencode-lite/config.json
```

Exemplo ilustrativo:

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
    "model": "MODELO_CONFIGURADO"
  }
}
```

A configuração efetiva depende dos provedores suportados pela versão instalada.

### Variáveis de ambiente

O projeto documenta suporte a variáveis de ambiente para credenciais, como:

```bash
OPENROUTER_API_KEY
GROQ_API_KEY
```

Evite compartilhar o arquivo de configuração quando ele contiver chaves privadas.

Em sistemas Linux, restrinja as permissões do arquivo:

```bash
chmod 600 ~/.config/opencode-lite/config.json
```

---

## Segurança e limitações

O OpenCode Lite pode executar operações reais no ambiente local. Por isso, seu uso exige atenção.

### Execução de comandos

A ferramenta `bash` pode executar comandos que:

- Modificam arquivos.
- Instalam ou removem programas.
- Alteram configurações do sistema.
- Acessam a rede.
- Apagam dados.

O modelo pode interpretar incorretamente uma solicitação ou sugerir um comando inadequado.

**Não execute o agente em diretórios sensíveis ou com privilégios administrativos desnecessários. Revise operações de impacto antes de executá-las.**

### Acesso a arquivos

As ferramentas de leitura, escrita e edição podem acessar ou modificar conteúdo local conforme os caminhos utilizados.

Tenha cuidado com arquivos contendo:

- Senhas.
- Tokens.
- Chaves privadas.
- Credenciais de nuvem.
- Dados pessoais.
- Informações proprietárias.

### Provedores externos

Quando um provedor remoto é utilizado, o contexto enviado ao modelo pode sair da máquina.

Não envie código proprietário, credenciais ou informações confidenciais sem avaliar as políticas de privacidade e os termos do provedor.

### Modelos locais

O uso de Ollama reduz a dependência de serviços externos de inferência, mas não torna automaticamente todas as operações offline. Ferramentas com acesso à internet continuam podendo realizar conexões externas.

### Limitações de modelos

O desempenho do agente depende de:

- Qualidade do modelo.
- Capacidade de tool calling.
- Tamanho do contexto.
- Memória e recursos de hardware.
- Qualidade das instruções.
- Tratamento das respostas das ferramentas.

O fallback parser pode ajudar com modelos que não utilizam o formato estruturado esperado, mas não elimina erros de interpretação.

---

## Testes e desenvolvimento

O código está organizado em módulos independentes para facilitar manutenção e evolução.

Principais áreas:

- Interface e controle da sessão: `cli.py`.
- Comunicação com modelos: `llm.py`.
- Ferramentas e execução: `tools.py`.
- Configuração: `config.py`.

Para contribuir, recomenda-se testar:

- Comunicação com cada provedor.
- Respostas sem tool calling.
- Chamadas estruturadas de ferramentas.
- Respostas processadas pelo fallback parser.
- Erros de conexão e timeouts.
- Leitura, escrita e edição de arquivos.
- Execução de comandos e tratamento de erros.
- Persistência e carregamento de configurações.

---

## Estrutura do projeto

```text
opencode-lite/
├── main.py
├── __main__.py
├── cli.py
├── llm.py
├── tools.py
├── config.py
├── run.sh
├── requirements.txt
└── docs/
    └── index.html
```

---

## Licença

Consulte o arquivo de licença presente no repositório para conhecer as condições de uso, modificação e distribuição.

O projeto utiliza bibliotecas e ferramentas de terceiros, cujas licenças devem ser respeitadas individualmente.

---

**Documentação complementar:** [OpenCode Lite — Documentação](https://tyagoalves.github.io/opencode-lite/)

**Código-fonte:** [github.com/TyagoAlves/opencode-lite](https://github.com/TyagoAlves/opencode-lite)
