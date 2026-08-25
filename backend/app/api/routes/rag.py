from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.rag_service import (
    search_documents,
    generate_answer
)


router = APIRouter(
    prefix="/rag",
    tags=["RAG"]
)


class RAGRequest(BaseModel):

    question: str

    top_k: int = 5


@router.post("/search")
def search_rag(
    request: RAGRequest
):

    try:

        results = search_documents(
            query=request.question,
            top_k=request.top_k
        )

        return {
            "question": request.question,
            "results": results
        }

    except FileNotFoundError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/ask")
def ask_rag(
    request: RAGRequest
):

    try:

        answer = generate_answer(
            question=request.question,
            top_k=request.top_k
        )

        return {
            "question": request.question,
            "answer": answer
        }

    except FileNotFoundError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )