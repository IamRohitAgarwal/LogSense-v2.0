class RecommendationEngine:

    def suggest(self, log):

        if "database" in log:
            return "Check DB connections or increase pool size"

        if "timeout" in log:
            return "Investigate network latency"

        if "memory" in log:
            return "Check memory usage or restart service"

        return "Check system logs for additional context"