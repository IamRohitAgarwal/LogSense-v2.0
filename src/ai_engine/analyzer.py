from groq import Groq
from src.config.settings import settings

class LogAnalyzer:

    def __init__(self):
        try:
            self.client = Groq(api_key=settings.GROQ_API_KEY)
            self.use_groq = True
        except Exception as e:
            print(f"Groq client initialization failed: {e}")
            self.use_groq = False

    def analyze(self, logs):
        if self.use_groq:
            try:
                prompt = f"""
                Analyze the following system logs and identify the root cause.

                Logs:
                {logs}

                Provide:
                1. Root cause
                2. Possible reasons
                3. Suggested fixes
                """

                response = self.client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}]
                )

                return response.choices[0].message.content
            except Exception as e:
                print(f"Groq API call failed: {e}")
                return self._mock_analysis(logs)
        else:
            return self._mock_analysis(logs)

    def _mock_analysis(self, logs):
        return f"""
        Mock Analysis for logs: {logs}
        
        1. Root cause: Database connectivity issues detected
        2. Possible reasons: 
           - Database server is down
           - Network connectivity problems
           - Incorrect database credentials
        3. Suggested fixes:
           - Check database server status
           - Verify network connection
           - Review database configuration
        """