import os
from google.adk.agents import Agent
from google.adk.tools.toolbox_toolset import ToolboxToolset
from .datastore import search_store_documents
from .search_agent import search_bird_knowledge
from dotenv import load_dotenv

load_dotenv(override=True)

# Read the instructions from a file in the same
# directory as this agent.py file.
script_dir = os.path.dirname(os.path.abspath(__file__))
instruction_file_path = os.path.join(script_dir, "agent-prompt.txt")
with open(instruction_file_path, "r") as f:
    instruction = f.read()

# Connect to MCP Toolbox server to access database tools defined in tools.yaml
toolbox_url = os.getenv("TOOLBOX_URL", "http://127.0.0.1:3000")
database_toolset = ToolboxToolset(toolbox_url)

# Set up the tools that we will be using for the root agent
tools=[
  database_toolset,
  search_store_documents,
  search_bird_knowledge,
]

# Create our agent
root_agent = Agent(
    name="betty_bird_boutique_agent",
    model=os.getenv("MODEL", "gemini-2.0-flash-exp"),
    instruction=instruction,
    tools=tools,
)