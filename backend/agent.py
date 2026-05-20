import os
import sys
from google.adk import Agent
from google.adk.tools import McpToolset
from mcp import StdioServerParameters
from dotenv import load_dotenv

load_dotenv()

# Define the system instruction for the agent
SYSTEM_INSTRUCTION = (
    "You are a GitHub profile analyst and dev card generator. "
    "When a user gives you a GitHub username, you ALWAYS follow this exact sequence: "
    "1. Call scrape_github with the username.\n"
    "2. Call analyze_profile with the result from scrape_github.\n"
    "3. Call generate_card_html using the username, the scraped data, and the analysis.\n"
    "Never persist cards to disk. Be enthusiastic about developers' work. "
    "If the profile is private or doesn't exist, say so clearly."
)

# Connect to the local MCP server using stdio transport
mcp_toolset = McpToolset(
    connection_params=StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
        cwd=os.path.dirname(__file__)
    )
)

# Create the agent
github_card_agent = Agent(
    name="github_card_agent",
    model="gemini-2.5-flash", # Using Gemini 2.5 Flash
    instruction=SYSTEM_INSTRUCTION,
    tools=[mcp_toolset]
)

# Export for use in main.py
__all__ = ["github_card_agent"]
