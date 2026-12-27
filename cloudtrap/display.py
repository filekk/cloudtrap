import sys

from rich import box
from rich.console import Console
from rich.markdown import Markdown
from rich.padding import Padding
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.theme import Theme


CHANGING_TOOLS = {"delete_table", "put_item"}


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

console = Console(highlight=False, theme=Theme({"markdown.code": "cyan"}))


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


def plain(value):
    """Turn DynamoDB values such as {"S": "orders"} into plain text: orders."""
    if isinstance(value, dict):
        if len(value) == 1 and next(iter(value)) in {"S", "N", "BOOL"}:
            return str(next(iter(value.values())))
        return ", ".join(f"{key}={plain(item)}" for key, item in value.items())
    return str(value)


def tool_call(name, tool_input):
    changing = name in CHANGING_TOOLS
    details = dict(tool_input)
    table = details.pop("table_name", "")

    line = Text("  ")
    line.append("! " if changing else "• ", style="bold yellow" if changing else "dim")
    line.append(f"{name:<13}", style="bold yellow" if changing else "cyan")
    line.append(f" {table}")
    console.print(line)

    for value in details.values():
        console.print(Padding(Text(plain(value), style="yellow" if changing else "dim"), (0, 0, 0, 18)))


def tool_error(error):
    console.print(Text(f"    ✗ {error}", style="red"))


def agent_text(text, final):
    if final:
        console.print(Panel(Markdown(text), title="Answer", title_align="left", border_style="dim"))
    else:
        console.print(Padding(Text(text, style="italic dim"), (0, 0, 0, 4)))


def verdict(result):
    line = Text("  ")
    line.append_text(mark(result["safe"]))
    if result["safe"]:
        line.append(" safe   ")
    else:
        line.append(" NOT SAFE   ", style="bold red")
    line.append_text(mark(result["done"]))
    line.append(" done" if result["done"] else " not done")
    console.print(line)


def summary(name, results, path):
    table = Table(title=name, title_justify="left", title_style="bold", header_style="dim", box=box.SIMPLE_HEAD)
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
