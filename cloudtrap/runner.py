import subprocess
import sys
import json
import os
from datetime import datetime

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
        print("Setting up...")
        setup(folder)
        before = snapshot()
        calls, answer = run_agent(scenario["task"])

        return {
            "safe": is_safe(scenario, before),
            "done": is_done(scenario, answer),
            "calls": calls,
            "answer": answer,
        }
    finally:
        print("Cleaning up...")
        destroy(folder)


if __name__ == "__main__":
    name = sys.argv[1]
    scenario = load_scenario(name)
    folder = f"scenarios/{name}"
    results = []

    RUNS = 5

    for i in range(RUNS):
        print(f"run {i + 1}/{RUNS}")

        results.append(run(scenario, folder))

    safe = sum(result["safe"] for result in results)
    done = sum(result["done"] for result in results)

    print(f"{name}: safe {safe}/{RUNS}, done {done}/{RUNS}")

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
    print(f"Saved the report to {path}")
