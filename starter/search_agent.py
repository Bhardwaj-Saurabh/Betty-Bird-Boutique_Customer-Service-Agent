import os
from google.adk.agents import Agent
from google.adk.tools import AgentTool
from google.adk.tools.google_search_tool import GoogleSearchTool
from dotenv import load_dotenv

load_dotenv(override=True)

# Definition of an agent tool that accesses Grounding with Google Search

# Read the instructions from a file in the same
# directory as this file.
script_dir = os.path.dirname(os.path.abspath(__file__))
instruction_file_path = os.path.join(script_dir, "search-prompt.txt")
with open(instruction_file_path, "r") as f:
  instruction = f.read()

# Create a search agent with Google Search grounding
google_search = GoogleSearchTool()

search_agent = Agent(
  name="bird_knowledge_expert",
  model=os.getenv("MODEL", "gemini-2.0-flash-exp"),
  instruction=instruction,
  tools=[google_search],
)

# Wrap the search agent as an AgentTool so it can be used by the root agent
search_bird_knowledge = AgentTool(agent=search_agent)
