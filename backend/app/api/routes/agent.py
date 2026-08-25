from fastapi import APIRouter, HTTPException

from pydantic import BaseModel

from app.agent.graph import graph


router = APIRouter(
    prefix="/agent",
    tags=["AI Agent"]
)


class AgentRequest(BaseModel):

    message: str


@router.post("/chat")
def chat_with_agent(
    request: AgentRequest
):

    if not request.message.strip():

        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )


    try:

        result = graph.invoke({

            "messages": [
                {
                    "role": "user",
                    "content": request.message
                }
            ]

        })


        messages = result[
            "messages"
        ]


        final_message = messages[-1]


        return {
            "response": final_message.content
        }


    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )