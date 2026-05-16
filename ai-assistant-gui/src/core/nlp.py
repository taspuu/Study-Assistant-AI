import re


def extract_task(command):
    patterns = [
        r"remember to (.+)",
        r"add task (.+)",
        r"i need to (.+)",
        r"remind me to (.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, command)
        if match:
            return match.group(1)

    return None


def extract_note(command):
    patterns = [
        r"note that (.+)",
        r"remember that (.+)",
        r"add note (.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, command)
        if match:
            return match.group(1)

    return None


def extract_name(command):
    patterns = [
        r"my name is (.+)",
        r"i am (.+)",
        r"set name (.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, command)
        if match:
            return match.group(1).strip()

    return None


def extract_voice_rate(command):
    if "faster" in command:
        return 250
    if "slower" in command:
        return 150
    return None


def extract_study_session(command):
    match = re.search(r"study (.+?) for (\d+) (\w+)", command.lower())
    if match:
        subject = match.group(1).strip()
        amount = int(match.group(2))
        unit = match.group(3).lower()
        if "hour" in unit:
            duration = amount * 60
        elif "minute" in unit or "min" in unit:
            duration = amount
        else:
            duration = amount
        return subject, duration
    return None, None


def is_study_plan_pdf_request(command):
    command = command.lower()
    has_study_context = any(word in command for word in ["study", "exam", "revision", "task", "tasks"])
    asks_for_plan = any(word in command for word in ["plan", "schedule", "routine", "give me", "make", "create"])
    asks_for_length = any(
        word in command
        for word in ["7 day", "7 days", "seven day", "seven days", "one day", "one days", "1 day", "1 days"]
    )
    asks_for_pdf = "pdf" in command or "save" in command or "not the history" in command
    return has_study_context and asks_for_plan and asks_for_length and (
        asks_for_pdf or "upcoming exam" in command or "studying" in command
    )


def extract_study_plan_days(command):
    command = command.lower()
    if any(text in command for text in ["7 day", "7 days", "seven day", "seven days", "week"]):
        return 7
    if any(text in command for text in ["one day", "one days", "1 day", "1 days", "today"]):
        return 1
    return 7


def extract_activity(command):
    day_pattern = r"(monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
    day_only_match = re.search(rf"{day_pattern}\s+(?:will be|is|activity is)\s*$", command, re.IGNORECASE)
    if day_only_match:
        return day_only_match.group(1).lower(), ""

    patterns = [
        rf"{day_pattern}\s+(?:will be|is|activity is)\s+(.+)",
        rf"on\s+{day_pattern}\s+(?:i will|i am going to|i'm going to|going to|plan to)\s+(.+)",
        rf"{day_pattern}\s*:\s*(.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, command, re.IGNORECASE)
        if match:
            day = match.group(1).lower()
            activity = clean_activity(match.group(2))
            return day, activity

    return None, None


def extract_planned_activity(command):
    patterns = [
        r"i will (.+)",
        r"i am going to (.+)",
        r"i'm going to (.+)",
        r"going to (.+)",
        r"plan to (.+)",
    ]

    for pattern in patterns:
        match = re.search(pattern, command, re.IGNORECASE)
        if match:
            return clean_activity(match.group(1))

    return None


def clean_activity(activity):
    activity = activity.strip(" .")
    if activity.startswith("be "):
        activity = activity[3:].strip()
    return activity
