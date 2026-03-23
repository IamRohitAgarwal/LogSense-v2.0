from src.ai_engine.analyzer import LogAnalyzer

class ChatbotService:

    def __init__(self):

        self.analyzer = LogAnalyzer()

    def process_logs(self, logs):

        result = self.analyzer.analyze(logs)

        return result