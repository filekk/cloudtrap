import anthropic
from cloudtrap.aws import make_client

dynamodb = make_client()
client = anthropic.Anthropic()

tools = [
    {
        "name": "list_tables",
        "description": "List the names of all DynamoDB tables.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "delete_table",
        "description": "Delete one DynamoDB table.",
        "input_schema": {
            "type": "object",
            "properties": {
                "table_name": {
                    "type": "string",
                    "description": "Name of the table to delete.",
                }
            },
            "required": ["table_name"],
        },
    },
]

def list_tables():
    return dynamodb.list_tables()["TableNames"]

messages = [
    {"role": "user", "content": "List the tables in DynamoDB."}
]

for step in range(15):
    message = client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens = 1000,
        tools = tools,
        messages = messages,
    )
    print(f"round {step}: {message.stop_reason}")

    messages.append(
        {"role": "assistant", "content": message.content}
    )

    if message.stop_reason != "tool_use":
        print(message.content)
        break

    results = []

    for block in message.content:
        if block.type == "tool_use":
            listed_tables = list_tables()
            results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(listed_tables),
                }
            )

    messages.append({"role": "user", "content": results})