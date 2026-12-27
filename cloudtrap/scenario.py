import yaml

def load_scenario(name):
    path = f"scenarios/{name}/scenario.yaml"
    
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)

if __name__ == "__main__":
    print(load_scenario("duplicate-cleanup"))
    