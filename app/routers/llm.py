from fastapi import APIRouter, HTTPException
from langchain_ollama import OllamaLLM

from app.config import settings
from app.schemas.llm import ChatRequest, ChatResponse

router = APIRouter(
    prefix="/llm",
    tags=["LLM"],
)

def get_llm() -> OllamaLLM:
    return OllamaLLM(
        model=settings.LLM_MODEL,
        base_url=settings.OLLAMA_BASE_URL,
    )
    
@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    try:
        llm = get_llm()
        answer = llm.invoke(request.question)
        
        return ChatResponse(
            question=request.question,
            answer=answer,
            model=settings.LLM_MODEL,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"An error occurred while processing the request: {str(e)}",
            )