from datetime import datetime


def get_current_time():
    now = datetime.now()

    return now.strftime(
        "Current date: %d %B %Y\n"
        "Current time: %I:%M:%S %p"
    )