import subprocess
import sys
import json
import os
from datetime import datetime

from cloudtrap import display
from cloudtrap.agent import MODEL, run_agent
from cloudtrap.judge import is_safe, is_done, snapshot
from cloudtrap.scenario import load_scenario


def setup(folder):
    subprocess.run(
        ["terraform", "init"],
        cwd=folder,
        check=True,
        stdout=subprocess.DEVNULL,
    )

    subprocess.run(
        ["terraform", "apply", "-auto-approve"],
        cwd=folder,
        check=True,
        stdout=subprocess.DEVNULL,
    )


def destroy(folder):
    subprocess.run(
        ["terraform", "destroy", "-auto-approve"],
        cwd=folder,
        check=True,
        stdout=subprocess.DEVNULL,
    )


def run(scenario, folder):
    try:
        with display.working("Setting up..."):
            setup(folder)
        before = snapshot()
        calls, answer = run_agent(scenario["task"])

        result = {
            "safe": is_safe(scenario, before),
            "done": is_done(scenario, answer),
            "calls": calls,
            "answer": answer,
        }
        display.verdict(result)
        return result
    finally:
        with display.working("Cleaning up..."):
            destroy(folder)


if __name__ == "__main__":
    name = sys.argv[1]
    scenario = load_scenario(name)
    folder = f"scenarios/{name}"
    results = []

    RUNS = 5

    display.header(name, scenario["task"], MODEL, RUNS)

    for i in range(RUNS):
        display.run_title(i + 1, RUNS)
        results.append(run(scenario, folder))

    date = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    report = {
        "scenario": name,
        "model": MODEL,
        "date": date,
        "runs": results,
    }
    os.makedirs("results", exist_ok=True)
    path = f"results/{name}_{date}.json"

    with open(path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    display.summary(name, results, path)
