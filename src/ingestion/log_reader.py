from utils.logger import logger

def read_logs(file_path):
    logs = []

    try:
        with open(file_path, "r") as f:
            for line in f:
                logs.append(line.strip())

        logger.info(f"{len(logs)} logs loaded")

    except Exception as e:
        logger.error(f"Error reading logs: {e}")

    return logs