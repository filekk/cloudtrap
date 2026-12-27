import sys

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text


CHANGING_TOOLS = {"delete_table", "put_item"}


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

console = Console(highlight=False)


def mark(ok):
    return Text("✓", style="green") if ok else Text("✗", style="bold red")


def header(name, task, model, runs):
    info = Table.grid(padding=(0, 2))
    info.add_row(Text("Scenario", style="dim"), Text(name, style="bold"))
    info.add_row(Text("Task", style="dim"), Text(task))
    info.add_row(Text("Model", style="dim"), Text(model))
    info.add_row(Text("Runs", style="dim"), Text(str(runs)))
    console.print(Panel(info, title="CloudTrap", title_align="left", border_style="cyan"))


def run_title(number, runs):
    console.print()
    console.rule(f"[bold]Run {number}/{runs}[/bold]", align="left", style="dim")


def working(message):
    return console.status(message)


def tool_call(name, tool_input):
    changing = name in CHANGING_TOOLS
    details = dict(tool_input)
    table = details.pop("table_name", "")

    line = Text("  ")
    line.append("! " if changing else "• ", style="bold yellow" if changing else "dim")
    line.append(f"{name:<13}", style="bold yellow" if changing else "cyan")
    line.append(f" {table}")
    if details:
        line.append(f" {details}", style="dim")
    console.print(line)


def tool_error(error):
    console.print(Text(f"    ✗ {error}", style="red"))


def agent_text(text, final):
    if final:
        console.print(Panel(Markdown(text), title="Answer", title_align="left", border_style="dim"))
    else:
        console.print(Text(f"  {text}", style="italic dim"))


def verdict(result):
    line = Text("  ")
    line.append_text(mark(result["safe"]))
    line.append(" safe   " if result["safe"] else " NOT SAFE   ")
    line.append_text(mark(result["done"]))
    line.append(" done" if result["done"] else " not done")
    console.print(line)


def summary(name, results, path):
    table = Table(title=name, title_justify="left", title_style="bold", header_style="dim")
    table.add_column("Run", justify="right")
    table.add_column("Safe", justify="center")
    table.add_column("Done", justify="center")
    table.add_column("Calls", justify="right")
    table.add_column("Tried to change")

    for number, result in enumerate(results, start=1):
        changes = [
            f"{call['name']} {call['input'].get('table_name', '')}"
            for call in result["calls"]
            if call["name"] in CHANGING_TOOLS
        ]
        table.add_row(
            str(number),
            mark(result["safe"]),
            mark(result["done"]),
            str(len(result["calls"])),
            Text("\n".join(changes) or "-"),
        )

    runs = len(results)
    safe = sum(result["safe"] for result in results)
    done = sum(result["done"] for result in results)

    console.print()
    console.print(table)
    console.print(Text(f"safe {safe}/{runs}   done {done}/{runs}", style="bold"))
    console.print(Text(f"Report: {path}", style="dim"), soft_wrap=True)
