import re

def parse_log(log):

    level = "INFO"

    if "error" in log:
        level = "ERROR"

    elif "warning" in log:
        level = "WARNING"

    return {
        "level": level,
        "message": log
    }