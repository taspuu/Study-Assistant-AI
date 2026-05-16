def detect_intent(command):
    command = command.lower()

    if any(x in command for x in ["open chrome", "browser", "google chrome"]):
        return "open_chrome"

    if any(x in command for x in ["visual studio", "vs code", "open code"]):
        return "open_vscode"

    if any(x in command for x in ["file explorer", "open files", "my computer"]):
        return "open_files"

    if any(x in command for x in ["close chrome", "close browser", "close google chrome"]):
        return "close_chrome"

    if any(x in command for x in ["close visual studio", "close vs code", "close code"]):
        return "close_vscode"

    if any(x in command for x in ["time", "clock"]):
        return "time"

    if any(x in command for x in ["date", "today"]):
        return "date"

    if any(x in command for x in ["hello", "hi", "hey"]):
        return "greet"

    if any(x in command for x in ["add task", "create task", "remember to"]):
        return "add_task"

    if any(x in command for x in ["show task", "my tasks", "list tasks"]):
        return "show_tasks"

    if any(x in command for x in ["add note", "note that", "remember that"]):
        return "add_note"

    if any(x in command for x in ["show note", "my notes", "list notes"]):
        return "show_notes"

    if any(x in command for x in ["set name", "my name is", "i am"]):
        return "set_name"

    if any(x in command for x in ["my profile", "show profile", "who am i"]):
        return "show_profile"

    if any(x in command for x in ["set voice speed", "voice rate", "speak faster", "speak slower"]):
        return "set_voice_rate"

    if any(x in command for x in ["add study session", "plan study", "study for"]):
        return "add_study_session"

    if any(x in command for x in ["show study plan", "my study sessions", "study schedule"]):
        return "show_study_sessions"

    if any(x in command for x in ["show activities", "my activities", "activity schedule"]):
        return "show_activities"

    if any(day in command for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]):
        if any(x in command for x in ["will be", "i will", "going to", "plan to", "activity"]):
            return "add_activity"

    if any(x in command for x in ["start focus mode", "focus mode on", "enter focus"]):
        return "start_focus_mode"

    if any(x in command for x in ["end focus mode", "focus mode off", "exit focus"]):
        return "end_focus_mode"

    if any(x in command for x in ["show dashboard", "productivity stats", "my productivity"]):
        return "show_dashboard"

    if "google" in command:
        return "google"

    if "youtube" in command:
        return "youtube"

    if any(x in command for x in ["exit", "quit", "stop", "go to sleep"]):
        return "exit"

    return "unknown"
