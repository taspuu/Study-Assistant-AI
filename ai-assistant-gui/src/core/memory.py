import datetime
import html
import json
from pathlib import Path


DATA_FILE = Path(__file__).resolve().parents[3] / "data.json"


def load_data():
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception:
        data = {"tasks": [], "notes": [], "conversations": [], "profile": {}, "study_sessions": [], "activities": []}

    if "tasks" not in data:
        data["tasks"] = []
    if "notes" not in data:
        data["notes"] = []
    if "conversations" not in data:
        data["conversations"] = []
    if "profile" not in data:
        data["profile"] = {}
    if "study_sessions" not in data:
        data["study_sessions"] = []
    if "activities" not in data:
        data["activities"] = []

    return data


def save_data(data):
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def current_timestamp():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def parse_activity_date(value):
    if not value:
        return None
    try:
        return datetime.datetime.fromisoformat(str(value)).date()
    except ValueError:
        try:
            return datetime.date.fromisoformat(str(value))
        except ValueError:
            return None


def item_text(item, key="text"):
    if isinstance(item, dict):
        return str(item.get(key, "")).strip()
    return str(item).strip()


def item_date(item):
    if not isinstance(item, dict):
        return None
    return parse_activity_date(item.get("created_at") or item.get("date"))


def add_task(task):
    data = load_data()
    data["tasks"].append({"text": task, "created_at": current_timestamp()})
    save_data(data)


def get_tasks():
    return load_data()["tasks"]


def add_note(note):
    data = load_data()
    data["notes"].append({"text": note, "created_at": current_timestamp()})
    save_data(data)


def get_notes():
    return load_data()["notes"]


def set_profile(key, value):
    data = load_data()
    data["profile"][key] = value
    save_data(data)


def get_profile():
    return load_data().get("profile", {})


def get_profile_value(key, default=""):
    profile = get_profile()
    return profile.get(key, default)


def add_study_session(subject, duration, date=None):
    data = load_data()
    session = {
        "subject": subject,
        "duration": duration,
        "date": date or str(datetime.date.today()),
        "created_at": current_timestamp(),
        "completed": False,
    }
    data["study_sessions"].append(session)
    save_data(data)


def get_study_sessions():
    return load_data()["study_sessions"]


def activity_date_for_day(day_name):
    day_lookup = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6,
    }
    today = datetime.date.today()
    target_weekday = day_lookup.get(str(day_name).lower())
    if target_weekday is None:
        return today
    days_ahead = (target_weekday - today.weekday()) % 7
    return today + datetime.timedelta(days=days_ahead)


def add_activity(activity, day=None, date=None, duration=None):
    data = load_data()
    activity_date = parse_activity_date(date)
    if activity_date is None and day:
        activity_date = activity_date_for_day(day)
    if activity_date is None:
        activity_date = datetime.date.today()

    data["activities"].append(
        {
            "activity": activity,
            "day": str(day or activity_date.strftime("%A")).title(),
            "date": str(activity_date),
            "duration": duration,
            "created_at": current_timestamp(),
            "completed": False,
        }
    )
    save_data(data)


def get_activities():
    return load_data()["activities"]


def complete_study_session(index):
    data = load_data()
    if 0 <= index < len(data["study_sessions"]):
        data["study_sessions"][index]["completed"] = True
        save_data(data)
        return True
    return False


def add_conversation(user, ai):
    data = load_data()

    if "conversations" not in data:
        data["conversations"] = []

    data["conversations"].append({"user": user, "ai": ai, "created_at": current_timestamp()})
    data["conversations"] = data["conversations"][-20:]
    save_data(data)


def get_conversations():
    data = load_data()
    return data.get("conversations", [])


def get_study_sessions_report(days):
    data = load_data()
    today = datetime.date.today()
    start_date = today
    end_date = today + datetime.timedelta(days=days - 1)
    sessions = []

    for session in data.get("study_sessions", []):
        date = item_date(session)
        if not date or not start_date <= date <= end_date:
            continue

        sessions.append(
            {
                "date": date,
                "type": "Study",
                "activity": str(session.get("subject", "Study")).strip() or "Study",
                "duration": session.get("duration"),
                "status": "Completed" if session.get("completed") else "Pending",
            }
        )

    for activity in data.get("activities", []):
        date = item_date(activity)
        if not date or not start_date <= date <= end_date:
            continue

        sessions.append(
            {
                "date": date,
                "type": "Activity",
                "activity": str(activity.get("activity", "Activity")).strip() or "Activity",
                "duration": activity.get("duration"),
                "status": "Completed" if activity.get("completed") else "Planned",
            }
        )

    sessions.sort(key=lambda session: session["date"])
    return {
        "days": days,
        "start_date": start_date,
        "end_date": end_date,
        "sessions": sessions,
    }


def build_study_sessions_report_html(days):
    report = get_study_sessions_report(days)
    title = f"{days}-Day Activity Report"
    date_range = f"{report['start_date']} to {report['end_date']}"

    if report["sessions"]:
        rows = "".join(
            "<tr>"
            f"<td>{html.escape(str(session['date']))}</td>"
            f"<td>{html.escape(session['type'])}</td>"
            f"<td>{html.escape(session['activity'])}</td>"
            f"<td>{html.escape(format_duration(session['duration']))}</td>"
            f"<td>{html.escape(session['status'])}</td>"
            "</tr>"
            for session in report["sessions"]
        )
    else:
        rows = '<tr><td colspan="5">No activities saved in this period.</td></tr>'

    generated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{html.escape(title)}</title>
    <style>
        body {{ font-family: Arial, sans-serif; color: #172033; line-height: 1.45; }}
        h1 {{ color: #0f4c81; font-size: 24px; margin-bottom: 4px; }}
        p {{ color: #4c5c70; }}
        table {{ border-collapse: collapse; width: 100%; margin-top: 18px; }}
        th {{ background: #0f4c81; color: white; text-align: left; }}
        th, td {{ border: 1px solid #c8d3df; padding: 10px; }}
        tr:nth-child(even) {{ background: #f4f8fc; }}
    </style>
</head>
<body>
    <h1>{html.escape(title)}</h1>
    <p><strong>Period:</strong> {html.escape(date_range)}</p>
    <p><strong>Generated:</strong> {html.escape(generated_at)}</p>
    <table>
        <thead>
            <tr>
                <th>Date</th>
                <th>Type</th>
                <th>Activity</th>
                <th>Duration</th>
                <th>Status</th>
            </tr>
        </thead>
        <tbody>
            {rows}
        </tbody>
    </table>
</body>
</html>"""


def build_text_export_html(title, content, source_request=""):
    generated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    safe_content = html.escape(str(content).strip()).replace("\n", "<br>")
    safe_request = html.escape(str(source_request).strip())

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{html.escape(title)}</title>
    <style>
        body {{ font-family: Arial, sans-serif; color: #172033; line-height: 1.65; font-size: 12pt; }}
        h1 {{ color: #0f4c81; font-size: 24pt; margin-bottom: 8px; }}
        p {{ color: #4c5c70; font-size: 11pt; }}
        .plan {{
            border: 1px solid #c8d3df;
            background: #f7fbff;
            padding: 22px;
            margin-top: 22px;
            font-size: 14pt;
            line-height: 1.7;
        }}
    </style>
</head>
<body>
    <h1>{html.escape(title)}</h1>
    {"<p><strong>Request:</strong> " + safe_request + "</p>" if safe_request else ""}
    <p><strong>Generated:</strong> {html.escape(generated_at)}</p>
    <div class="plan" style="font-family: Arial, sans-serif; font-size: 14pt; line-height: 1.7; color: #172033;">
        {safe_content}
    </div>
</body>
</html>"""


def build_study_plan_html(plan_text, days, source_request):
    title = f"{days}-Day Study Task Plan" if days != 1 else "One-Day Study Task Plan"
    return build_text_export_html(title, plan_text, source_request)


def format_duration(value):
    if value in (None, ""):
        return ""
    return f"{value} minutes"
