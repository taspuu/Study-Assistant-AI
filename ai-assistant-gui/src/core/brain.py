import datetime

from core.intent import detect_intent
from core.memory import (
    add_conversation,
    add_activity,
    add_note,
    add_study_session,
    add_task,
    get_activities,
    get_conversations,
    get_notes,
    get_profile,
    get_profile_value,
    get_study_sessions,
    get_tasks,
    item_text,
    set_profile,
)
from core.nlp import (
    extract_activity,
    extract_name,
    extract_note,
    extract_planned_activity,
    extract_study_session,
    extract_task,
    extract_voice_rate,
)
from services.ai_engine import ask_ai
from system.tools import (
    close_chrome,
    close_vscode,
    google_search,
    open_chrome,
    open_file_explorer,
    open_vscode,
    youtube_search,
)


def get_last_context():
    conversations = get_conversations()
    if not conversations:
        return ""
    return conversations[-1]["user"]


def process_command(command):
    command = command.lower()
    intent = detect_intent(command)

    if get_profile_value("focus_mode") == "true" and intent not in ["end_focus_mode", "exit"]:
        return "Focus mode active. Say 'end focus mode' to exit."

    if intent == "time":
        return datetime.datetime.now().strftime("The time is %H:%M")
    if intent == "date":
        return f"Today is {datetime.date.today()}"
    if intent == "greet":
        name = get_profile_value("name")
        if name:
            return f"Hello {name}! How can I help you?"
        return "Hello! How can I help you?"

    if intent == "add_task":
        task = extract_task(command) or command.replace("add task", "").strip()
        if not task:
            return "Please say the task"
        add_task(task)
        return f"Task added: {task}"

    if intent == "show_tasks":
        tasks = get_tasks()
        task_text = [item_text(task) for task in tasks if item_text(task)]
        return "No tasks found" if not task_text else "Your tasks are: " + ", ".join(task_text)

    if intent == "add_note":
        note = extract_note(command) or command.replace("add note", "").strip()
        if not note:
            return "Please say the note"
        add_note(note)
        return f"Note saved: {note}"

    if intent == "show_notes":
        notes = get_notes()
        note_text = [item_text(note) for note in notes if item_text(note)]
        return "No notes found" if not note_text else "Your notes are: " + ", ".join(note_text)

    if intent == "set_name":
        name = extract_name(command)
        if not name:
            return "Please say your name"
        set_profile("name", name)
        return f"Name set to {name}"

    if intent == "show_profile":
        profile = get_profile()
        if not profile:
            return "No profile set yet. Say 'my name is [name]' to set it."
        return "Your profile: " + ", ".join(f"{k}: {v}" for k, v in profile.items())

    if intent == "set_voice_rate":
        rate = extract_voice_rate(command)
        if rate is None:
            return "Please say 'speak faster' or 'speak slower'"
        set_profile("voice_rate", str(rate))
        return f"Voice rate set to {rate}"

    if intent == "add_study_session":
        subject, duration = extract_study_session(command)
        if not subject or not duration:
            return "Please say something like 'study math for 1 hour'"
        add_study_session(subject, duration)
        return f"Study session added: {subject} for {duration} minutes"

    if intent == "show_study_sessions":
        sessions = get_study_sessions()
        if not sessions:
            return "No study sessions planned."
        response = "Your study sessions:\n"
        for index, session in enumerate(sessions):
            status = "Completed" if session["completed"] else "Pending"
            response += (
                f"{index + 1}. {session['subject']} - {session['duration']} min on "
                f"{session['date']} ({status})\n"
            )
        return response.strip()

    if intent == "add_activity":
        day, activity = extract_activity(command)
        if day and activity:
            add_activity(activity, day=day)
            set_profile("pending_activity_day", "")
            return f"Activity saved for {day.title()}: {activity}"
        if day:
            set_profile("pending_activity_day", day)
            return f"What activity should I save for {day.title()}?"
        return "Please say something like 'Monday will be football' or 'On Saturday I will play cricket'."

    if intent == "show_activities":
        activities = get_activities()
        if not activities:
            return "No activities planned."
        response = "Your activities:\n"
        for index, activity in enumerate(activities):
            response += (
                f"{index + 1}. {activity['day']} {activity['date']} - "
                f"{activity['activity']}\n"
            )
        return response.strip()

    if intent == "start_focus_mode":
        set_profile("focus_mode", "true")
        return "Focus mode started. I'll minimize responses to keep you focused."

    if intent == "end_focus_mode":
        set_profile("focus_mode", "false")
        return "Focus mode ended. How can I help?"

    if intent == "show_dashboard":
        tasks = len(get_tasks())
        notes = len(get_notes())
        sessions = get_study_sessions()
        total_study_time = sum(session["duration"] for session in sessions if session["completed"])
        completed_sessions = sum(1 for session in sessions if session["completed"])
        return (
            "Productivity Dashboard:\n"
            f"- Tasks: {tasks}\n"
            f"- Notes: {notes}\n"
            f"- Study Sessions: {len(sessions)} total, {completed_sessions} completed\n"
            f"- Total Study Time: {total_study_time} minutes"
        )

    if intent == "open_chrome":
        open_chrome()
        return "Opening Chrome"
    if intent == "open_vscode":
        open_vscode()
        return "Opening VS Code"
    if intent == "open_files":
        open_file_explorer()
        return "Opening File Explorer"
    if intent == "close_chrome":
        close_chrome()
        return "Closing Chrome"
    if intent == "close_vscode":
        close_vscode()
        return "Closing VS Code"

    if intent == "google":
        query = command.replace("google", "").strip()
        if not query:
            return "What should I search?"
        google_search(query)
        return f"Searching Google for {query}"

    if intent == "youtube":
        query = command.replace("youtube", "").strip()
        if not query:
            return "What should I search on YouTube?"
        youtube_search(query)
        return f"Opening YouTube results for {query}"

    if intent == "exit":
        return "exit"

    last_context = get_last_context()
    if any(text in command for text in ["what about that", "tell me more"]):
        if last_context:
            return f"You were talking about: {last_context}"
        return "Can you clarify?"

    pending_activity_day = get_profile_value("pending_activity_day")
    planned_activity = extract_planned_activity(command)
    if pending_activity_day and planned_activity:
        add_activity(planned_activity, day=pending_activity_day)
        set_profile("pending_activity_day", "")
        return f"Activity saved for {pending_activity_day.title()}: {planned_activity}"

    task = extract_task(command)
    if task:
        add_task(task)
        return f"Got it. I added: {task}"

    note = extract_note(command)
    if note:
        add_note(note)
        return f"Saved note: {note}"

    try:
        return ask_ai(command)
    except Exception as exc:
        print("AI Error:", exc)
        return "AI service not available right now."
