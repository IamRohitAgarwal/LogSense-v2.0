from fastapi import APIRouter
from src.chatbot.chatbot_service import ChatbotService

router = APIRouter()

chatbot = ChatbotService()

@router.post("/analyze")

def analyze_logs(logs: list[str]):

    result = chatbot.process_logs(logs)

    return {
        "analysis": result
    }