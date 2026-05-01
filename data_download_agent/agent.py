# Conceptual Example: Defining Hierarchy
from google.adk.agents import LlmAgent, BaseAgent
from tcga_agent import agent as tcga
from geo_agent import agent as geo

# Define individual agents
greeter = LlmAgent(name="Greeter", model="gemini-flash-latest")


# Create parent agent and assign children via sub_agents
root_agent = LlmAgent(
    name="Coordinator",
    model="gemini-flash-latest",
    description="I coordinate downloading of datasets, assigning them to the appropriate agents.",
    instruction=(
        "You are a helpful agent coordinate greetings and tasks. Use the 'Greeter' agent to greet users, and either the 'tcga' agent or the 'geo' agent to download datasets."
    ),
    sub_agents=[
        greeter,
        tcga.root_agent, # Access the root_agent defined in tcga_agent/agent.py
        geo.root_agent, # Access the root_agent defined in geo_agent/agent.py
    ]
)
