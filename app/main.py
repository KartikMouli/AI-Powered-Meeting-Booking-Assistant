from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .agent.agent_executor import agent
from langchain_core.messages import HumanMessage
from langchain_google_genai.chat_models import ChatGoogleGenerativeAIError

app = FastAPI()

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


@app.get("/")
async def root():
    return {"message": "Hello, World!"}


@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        result = agent.invoke(
            {"input": [HumanMessage(content=request.message)]},
            config={"configurable": {"session_id": request.session_id}},
        )
        return result
    except ChatGoogleGenerativeAIError as e:
        # Handle Gemini API errors gracefully
        print(f"Gemini API Error: {e}")
        raise HTTPException(
            status_code=500,
            detail="I'm having trouble processing your request right now. Please try again in a moment.",
        )
    except Exception as e:
        # Handle other errors
        print(f"Unexpected error: {e}")
        raise HTTPException(
            status_code=500, detail="An unexpected error occurred. Please try again."
        )
