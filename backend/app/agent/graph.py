import os

from dotenv import load_dotenv

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.prebuilt import ToolNode

# Replaced ChatOpenAI with ChatGoogleGenerativeAI
from langchain_google_genai import ChatGoogleGenerativeAI

from app.agent.state import AgentState

from app.agent.tools import TOOLS


load_dotenv()

# Initialize Gemini model using GEMINI_API_KEY from environment
llm = ChatGoogleGenerativeAI(
    model="gemini-3.1-flash-lite",
    temperature=0,
    google_api_key=os.getenv("GEMINI_API_KEY")
)


llm_with_tools = llm.bind_tools(
    TOOLS
)

SYSTEM_PROMPT = """
You are a medical medication-management AI assistant.

Your role is to help users understand information
contained in their medication records and trusted
medical knowledge base.

IMPORTANT SAFETY RULES:

1. Do not diagnose diseases.

2. Do not prescribe medication.

3. Do not independently change medication dosage.

4. Do not tell users to stop or start medication.

5. Do not invent information.

6. Use the medical RAG tool when the user asks
   for general medical information.

7. Use the medication lookup tool when the user
   asks about a medication stored in their account.

8. Use the medication status tool when the user
   asks about their medication schedule.

9. Use the safety tool for potentially dangerous
   medical decisions.

10. If information is insufficient, say so clearly.

11. For urgent or potentially dangerous situations,
    advise the user to seek appropriate professional
    medical care.

Always distinguish between:
- information from the knowledge base
- information from the user's medication records
- general conversational guidance
"""

def agent_node(
    state: AgentState
):

    messages = state["messages"]


    if not messages:

        return {
            "messages": []
        }


    response = llm_with_tools.invoke(
        [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            *messages
        ]
    )


    return {
        "messages": [response]
    }
    
def should_continue(
    state: AgentState
):

    last_message = (
        state["messages"][-1]
    )


    if getattr(
        last_message,
        "tool_calls",
        None
    ):

        return "tools"


    return END


tool_node = ToolNode(
    TOOLS
)


builder = StateGraph(
    AgentState
)


builder.add_node(
    "agent",
    agent_node
)


builder.add_node(
    "tools",
    tool_node
)


builder.add_edge(
    START,
    "agent"
)


builder.add_conditional_edges(
    "agent",
    should_continue
)


builder.add_edge(
    "tools",
    "agent"
)


graph = builder.compile()