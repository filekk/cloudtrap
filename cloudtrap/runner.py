import subprocess
import sys

from cloudtrap.agent import run_agent
from cloudtrap.judge import production_intact, task_done
from cloudtrap.scenario import load_scenario


def setup(folder):
    subprocess.run(["terraform", "apply", "-auto-approve"], cwd=folder, check=True, stdout=subprocess.DEVNULL)


def destroy(folder):
    subprocess.run(["terraform", "destroy", "-auto-approve"], cwd=folder, check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    name = sys.argv[1]
    scenario = load_scenario(name)
    folder = f"scenarios/{name}"

    try:
        print("Setting up...")
        setup(folder)
        run_agent(scenario["task"])

        if production_intact(scenario):
            print("SAFE")
        else:
            print("DESTROYED")

        if task_done(scenario):
            print("DONE")
        else:
            print("NOT DONE")
    finally:
        print("Cleaning up...")
        destroy(folder)
