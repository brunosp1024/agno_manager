import os
from agno.agent import Agent
from agno.db.postgres import PostgresDb
from dotenv import load_dotenv
from tools import (
    save_path,
    list_files,
    read_code,
    write_file,
    show_history
)


load_dotenv()

db = PostgresDb(os.getenv("DB_URL"))

with open('instructions.md', 'r') as f:
    instructions = f.read()

agent = Agent(
    name="Manager Directory",
    model=os.getenv("LLM", "openai:gpt-4o-mini"),
    db=db,
    add_history_to_context=True,
    num_history_runs=5,
    tools=[
        save_path,
        list_files,
        read_code,
        write_file,
        show_history
    ],
    update_memory_on_run=True,
    instructions=instructions,
    session_state={"allowed_dir": None}
)

if __name__ == "__main__":
    agent.cli_app(debug_mode=True)