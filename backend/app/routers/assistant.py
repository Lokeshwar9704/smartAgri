from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Dict, Any, List
from app.auth.helpers import require_farmer
from app.services.assistant_service import AssistantService
import app.database.connection as db_conn
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/api/assistant", tags=["AI Farming Assistant"])

class ChatRequest(BaseModel):
    message: str

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: str

class ChatHistoryResponse(BaseModel):
    user_id: str
    messages: List[ChatMessage]

@router.post("/chat")
async def chat_with_assistant(
    request: ChatRequest,
    current_user: dict = Depends(require_farmer)
):
    """Ask farming questions. Leverages LangChain RAG vector space and logs conversation histories."""
    user_id = str(current_user["_id"])
    query = request.message.strip()
    
    if not query:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be blank"
        )
        
    # 1. Fetch user's previous conversations for chat memory context
    history_record = await db_conn.db["chat_history"].find_one({"user_id": user_id})
    history_list = []
    if history_record:
        # Pass last 10 messages as memory bounds
        history_list = history_record.get("messages", [])[-10:]
        
    # Format memory for LLM helper
    formatted_mem = [{"role": msg["role"], "content": msg["content"]} for msg in history_list]
    
    # 2. Query AI Chat Chain
    response_txt = await AssistantService.chat(query, user_id, formatted_mem)
    
    # 3. Append to MongoDB chat history
    timestamp = datetime.utcnow().isoformat()
    new_user_msg = {"role": "user", "content": query, "timestamp": timestamp}
    new_assistant_msg = {"role": "assistant", "content": response_txt, "timestamp": timestamp}
    
    await db_conn.db["chat_history"].update_one(
        {"user_id": user_id},
        {
            "$push": {
                "messages": {
                    "$each": [new_user_msg, new_assistant_msg]
                }
            }
        },
        upsert=True
    )
    
    return {"response": response_txt}

@router.get("/history", response_model=Dict[str, Any])
async def get_chat_history(current_user: dict = Depends(require_farmer)):
    """Retrieve full conversational log history for the current farmer."""
    user_id = str(current_user["_id"])
    history_record = await db_conn.db["chat_history"].find_one({"user_id": user_id})
    if not history_record:
        return {"user_id": user_id, "messages": []}
        
    history_record["_id"] = str(history_record["_id"])
    return history_record
