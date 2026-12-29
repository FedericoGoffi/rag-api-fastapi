from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="The question to ask the LLM."
    )
    
class ChatResponse(BaseModel):
    question: str = Field(description="The question that was asked.")
    answer: str = Field(description="The answer provided by the LLM.")
    model: str = Field(description="The model used to generate the answer.")