import os
from google.adk.agents import Agent
from toolbox_core import ToolboxClient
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

# Create a direct function tool for product price lookup
async def get_product_price(product_name: str) -> str:
    """
    Look up the price of a product by its name from Betty's Bird Boutique inventory.

    Args:
        product_name: The name of the product to search for (partial matches allowed)

    Returns:
        Product name and price information, or a message if not found
    """
    try:
        async with ToolboxClient(toolbox_url) as client:
            tool = await client.load_tool('get-product-price')
            result = await tool(product_name=product_name)
            return result
    except Exception as e:
        return f"Error looking up price: {str(e)}"

# Set up the tools that we will be using for the root agent
tools=[
  get_product_price,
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