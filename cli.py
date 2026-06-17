import os
import sys
import json
import readline

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich import box

from config import load_config, save_config
from llm import LLMClient, get_system_prompt
from tools import TOOL_DEFINITIONS, TOOL_EXECUTORS, execute_tool

console = Console()

BANNER = """
╔══════════════════════════════════════╗
║        OpenCode Lite - IA           ║
║    Assistente de Programação         ║
╚══════════════════════════════════════╝
"""


def print_banner():
    console.print(BANNER, style="bold cyan")
    cfg = load_config()
    provider = cfg.get("primary_provider", "ollama")
    model = cfg[provider].get("model", "desconhecido")
    console.print(f"  Modelo: [bold green]{model}[/]")
    console.print(f"  Provider: [bold yellow]{provider}[/]")
    console.print(f"  Ferramentas: [bold]bash[/], [bold]read[/], [bold]write[/], [bold]edit[/], [bold]grep[/], [bold]glob[/], [bold]web_fetch[/]")
    console.print()


def show_help():
    help_text = """
## Comandos disponíveis

- `/help` - Mostra esta ajuda
- `/exit` ou `/quit` - Sai do programa
- `/model <nome>` - Troca o modelo ativo
- `/provider <nome>` - Troca o provider (ollama, openrouter, groq)
- `/providers` - Lista providers e modelos disponíveis
- `/reset` - Limpa o histórico da conversa
- `/config` - Mostra configuração atual
- `/key <provider> <key>` - Configura chave de API para um provider

**Como usar:**
Digite sua pergunta ou comando normalmente. A IA usará ferramentas
automaticamente quando necessário para executar código, ler arquivos, etc.
"""
    console.print(Markdown(help_text))


def show_config():
    cfg = load_config()
    table = Table(box=box.ROUNDED)
    table.add_column("Provider", style="cyan")
    table.add_column("Modelo", style="green")
    table.add_column("URL", style="yellow")
    table.add_column("API Key", style="red")

    for provider in ["ollama", "openrouter", "groq"]:
        if provider in cfg:
            p = cfg[provider]
            key = p.get("api_key", os.environ.get(
                {"openrouter": "OPENROUTER_API_KEY", "groq": "GROQ_API_KEY"}.get(provider, ""), ""
            ))
            key_display = "***" if key else "(vazio)"
            table.add_row(
                provider,
                p.get("model", "-"),
                p.get("base_url", "-"),
                key_display
            )

    console.print(table)


def show_providers():
    cfg = load_config()
    primary = cfg.get("primary_provider", "ollama")

    for p in cfg.get("free_apis", []):
        name = p.get("name", "?")
        models = p.get("models", [])
        needs_key = p.get("needs_key", False)
        key_env = p.get("key_env", "")
        has_key = bool(os.environ.get(key_env, "")) or bool(
            cfg.get(p.get("name", "").lower().split()[0], {}).get("api_key", "")
        )

        status = "🔑 Configurado" if has_key else "⚠️  Precisa de API key"
        console.print(f"\n[bold cyan]{name}[/]")
        console.print(f"  URL: {p.get('url', '?')}")
        console.print(f"  Key env: {key_env}")
        console.print(f"  Status: {status}")
        for m in models:
            mark = "[green]✓[/]" if has_key else "[dim]○[/]"
            console.print(f"    {mark} {m}")

    console.print("\n[bold]Providers configurados:[/]")
    for provider in ["ollama", "openrouter", "groq"]:
        if provider in cfg:
            p = cfg[provider]
            active = "[bold]* ATIVO[/]" if provider == primary else ""
            console.print(f"  {provider}: {p.get('model', '-')} @ {p.get('base_url', '-')} {active}")


def show_thinking():
    return console.status("[bold yellow]Pensando...[/]", spinner="dots")


def main():
    print_banner()
    show_help()

    cfg = load_config()
    provider = cfg.get("primary_provider", "ollama")
    model = cfg[provider].get("model")

    messages = [
        {"role": "system", "content": get_system_prompt()}
    ]

    client = LLMClient(provider=provider, model=model)

    while True:
        try:
            user_input = input("\n[you] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[bold red]Até logo![/]")
            break

        if not user_input:
            continue

        if user_input.startswith("/"):
            cmd = user_input.lower().split()
            if cmd[0] in ("/exit", "/quit"):
                console.print("[bold red]Encerrando...[/]")
                break
            elif cmd[0] == "/help":
                show_help()
                continue
            elif cmd[0] == "/reset":
                messages = [
                    {"role": "system", "content": get_system_prompt()}
                ]
                console.print("[green]Histórico limpo![/]")
                continue
            elif cmd[0] == "/config":
                show_config()
                continue
            elif cmd[0] == "/providers":
                show_providers()
                continue
            elif cmd[0] == "/model" and len(cmd) >= 2:
                model = " ".join(cmd[1:])
                client = LLMClient(provider=provider, model=model)
                messages = [{"role": "system", "content": get_system_prompt()}]
                console.print(f"[green]Modelo alterado para: {model}[/]")
                continue
            elif cmd[0] == "/provider" and len(cmd) >= 2:
                provider = cmd[1]
                if provider in cfg:
                    model = cfg[provider].get("model")
                    client = LLMClient(provider=provider, model=model)
                    messages = [{"role": "system", "content": get_system_prompt()}]
                    cfg["primary_provider"] = provider
                    save_config(cfg)
                    console.print(f"[green]Provider alterado para: {provider}[/]")
                else:
                    console.print(f"[red]Provider desconhecido: {provider}[/]")
                continue
            elif cmd[0] == "/key" and len(cmd) >= 3:
                prov = cmd[1]
                key = cmd[2]
                if prov in cfg:
                    cfg[prov]["api_key"] = key
                    save_config(cfg)
                    if prov == provider:
                        client = LLMClient(provider=prov, model=model)
                    console.print(f"[green]API key configurada para {prov}[/]")
                else:
                    console.print(f"[red]Provider desconhecido: {prov}[/]")
                continue
            else:
                console.print(f"[red]Comando desconhecido: {cmd[0]}[/]")
                continue

        messages.append({"role": "user", "content": user_input})

        tool_use_count = 0
        max_tool_rounds = 25

        while tool_use_count < max_tool_rounds:
            with show_thinking():
                result = client.chat(messages, tools=TOOL_DEFINITIONS)

            if "error" in result:
                console.print(f"[bold red]Erro:[/] {result['error']}")
                break

            assistant_content = result.get("content", "")
            tool_calls = result.get("tool_calls")

            if not tool_calls:
                if assistant_content.strip():
                    md = Markdown(assistant_content)
                    console.print(Panel(md, title="[bold cyan]🤖 Resposta[/]", border_style="cyan"))
                messages.append({
                    "role": "assistant",
                    "content": assistant_content
                })
                break

            assistant_msg = {"role": "assistant", "content": assistant_content or None}
            if tool_calls:
                assistant_msg["tool_calls"] = tool_calls

            messages.append(assistant_msg)

            for tc in tool_calls:
                tool_use_count += 1
                tool_name = tc["function"]["name"]
                raw_args = tc["function"]["arguments"]
                if isinstance(raw_args, str):
                    try:
                        tool_args = json.loads(raw_args)
                    except json.JSONDecodeError:
                        tool_args = {}
                else:
                    tool_args = raw_args
                tool_id = tc.get("id", f"call_{tool_use_count}")

                console.print(f"  [bold yellow]⚡ {tool_name}[/] {json.dumps(tool_args, ensure_ascii=False)[:200]}")

                result_text = execute_tool(tool_name, tool_args)

                if len(result_text) > 1000:
                    display_text = result_text[:500] + f"\n... (truncado, {len(result_text)} chars)"
                else:
                    display_text = result_text

                preview = Syntax(display_text[:2000], "bash", theme="monokai", word_wrap=True)
                console.print(Panel(preview, title=f"[bold]{tool_name}[/]", border_style="blue"))

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_id,
                    "content": str(result_text)
                })

            if tool_use_count >= max_tool_rounds:
                console.print("[yellow]⚠️  Muitas chamadas de ferramenta, finalizando ciclo.[/]")
                break

    console.print("\n[bold cyan]Obrigado por usar o OpenCode Lite![/]")


if __name__ == "__main__":
    main()
