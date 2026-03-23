import re

def clean_log(log):

    log = log.lower()

    log = re.sub(r"\d{4}-\d{2}-\d{2}", "", log)
    log = re.sub(r"\d{2}:\d{2}:\d{2}", "", log)

    log = re.sub(r"\s+", " ", log)

    return log.strip()