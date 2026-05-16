# Software Requirements Specification

## Study Assistant GUI

Version: 1.0  
Date: 2026-05-15  
Project path: `ai-assistant-gui`  
Primary application file: `src/main.py`

---

## 1. Introduction

### 1.1 Purpose

This Software Requirements Specification describes the requirements, architecture, data model, user interactions, and constraints for the Study Assistant GUI project. The system is a Python desktop assistant designed to help a student manage study tasks, notes, study sessions, weekly activities, voice interaction, web search, simple productivity tracking, and AI-powered fallback conversation.

### 1.2 Scope

The application provides a graphical desktop interface named Study Assistant. Users can interact with it by typing commands or speaking voice commands. The assistant detects supported intents locally, stores personal data in a JSON file, speaks replies using Windows speech synthesis, listens using microphone-based speech recognition, opens or closes selected Windows applications, searches Google or YouTube, exports activity reports, and forwards unsupported commands to the Groq AI API.

### 1.3 Intended Audience

This document is intended for:

- Project owner and student developer
- Software engineering teachers or evaluators
- Future maintainers
- Testers
- Developers who may extend the assistant

### 1.4 Definitions

| Term | Meaning |
|---|---|
| GUI | Graphical User Interface built with PyQt5 |
| Intent | The detected purpose of a command, such as `add_task` or `show_notes` |
| Memory | Local persistent storage in `data.json` |
| Voice Input | Speech recognized from the microphone |
| Voice Output | Spoken reply generated through Windows SAPI |
| AI Fallback | Groq chat completion request used when local intent handling cannot answer |
| Focus Mode | A mode that blocks most assistant replies until the user exits focus mode |

### 1.5 References

- `README.md`
- `COMMANDS.txt`
- `requirements.txt`
- `src/main.py`
- `src/ui/gui.py`
- `src/core/brain.py`
- `src/core/intent.py`
- `src/core/nlp.py`
- `src/core/memory.py`
- `src/services/voice.py`
- `src/services/ai_engine.py`
- `src/system/tools.py`

---

## 2. Overall Description

### 2.1 Product Perspective

Study Assistant GUI is a standalone Windows desktop application. It does not require a server for the GUI itself. Local commands are processed in Python modules, persistent data is stored in `data.json`, and optional AI responses require internet access and a valid `GROQ_API_KEY` in `.env`.

### 2.2 Product Functions

The system supports these major functions:

- Voice and text command input
- Animated PyQt5 graphical interface
- Local command intent detection
- Task creation and listing
- Note creation and listing
- User profile storage
- Voice selection and voice speed adjustment
- Study session planning and listing
- Weekly activity planning and listing
- Focus mode control
- Productivity dashboard
- Opening Chrome, VS Code, and File Explorer
- Closing Chrome and VS Code
- Google and YouTube search
- Conversation history storage
- AI fallback through Groq
- Exporting activity reports as PDF or Word-compatible `.doc` HTML
- Exporting the last assistant reply as PDF

### 2.3 User Classes

| User Class | Description | Main Goals |
|---|---|---|
| Student User | Main user of the application | Manage study work, notes, activities, and ask AI questions |
| Developer/Maintainer | Person editing or extending the code | Add new commands, improve storage, test integrations |
| Teacher/Evaluator | Person reviewing the project | Understand functionality, diagrams, scope, and implementation |

### 2.4 Operating Environment

| Area | Requirement |
|---|---|
| Operating System | Windows recommended |
| Programming Language | Python |
| GUI Framework | PyQt5 |
| Voice Recognition | SpeechRecognition with microphone input |
| Text-to-Speech | Windows SAPI through `pywin32` |
| AI API | Groq OpenAI-compatible chat completions endpoint |
| Storage | Local JSON file at project parent level: `data.json` |
| Network | Required for Google speech recognition, Groq AI fallback, and web search |

### 2.5 Design and Implementation Constraints

- The app is currently Windows-focused because it uses `win32com.client`, `pythoncom`, `taskkill`, `start chrome`, `explorer`, and Windows SAPI voices.
- The app stores data in a plain JSON file, so it is not designed for multiple users or concurrent write-heavy usage.
- Voice recognition depends on microphone access and Google speech recognition service availability.
- AI fallback depends on a valid Groq API key and network availability.
- Application launching commands assume Chrome, VS Code, and File Explorer are available through Windows shell commands.

### 2.6 Assumptions and Dependencies

- The user has installed dependencies from `requirements.txt`.
- A microphone is connected and accessible for voice commands.
- The Windows speech engine has at least one voice installed.
- `GROQ_API_KEY` is available in `.env` if AI fallback is required.
- The user has permission to open/close desktop applications.

---

## 3. System Architecture

### 3.1 High-Level Architecture Diagram

```mermaid
flowchart TB
    User[User]
    Mic[Microphone]
    Keyboard[Typed Command]
    GUI[PyQt5 GUI<br/>src/ui/gui.py]
    Brain[Command Processor<br/>src/core/brain.py]
    Intent[Intent Detector<br/>src/core/intent.py]
    NLP[NLP Extractors<br/>src/core/nlp.py]
    Memory[Memory Layer<br/>src/core/memory.py]
    Data[(data.json)]
    Voice[Voice Service<br/>src/services/voice.py]
    AI[Groq AI Service<br/>src/services/ai_engine.py]
    Tools[System Tools<br/>src/system/tools.py]
    Windows[Windows Apps and Browser]

    User --> Mic
    User --> Keyboard
    Mic --> Voice
    Keyboard --> GUI
    Voice --> GUI
    GUI --> Brain
    Brain --> Intent
    Brain --> NLP
    Brain --> Memory
    Memory --> Data
    Brain --> Tools
    Tools --> Windows
    Brain --> AI
    AI --> Groq[(Groq API)]
    Brain --> GUI
    GUI --> Voice
    Voice --> User
```

### 3.2 Component Diagram

```mermaid
flowchart LR
    subgraph UI["UI Layer"]
        Main[src/main.py]
        GUI[src/ui/gui.py]
        CoreWidget[JarvisCoreWidget Animation]
    end

    subgraph Core["Core Logic Layer"]
        Brain[src/core/brain.py]
        Intent[src/core/intent.py]
        NLP[src/core/nlp.py]
        Memory[src/core/memory.py]
    end

    subgraph Services["Service Layer"]
        Voice[src/services/voice.py]
        AIEngine[src/services/ai_engine.py]
    end

    subgraph External["External/OS Layer"]
        Tools[src/system/tools.py]
        DataFile[(../data.json)]
        SAPI[Windows SAPI Voice]
        SpeechAPI[Google Speech Recognition]
        Groq[Groq API]
        Apps[Chrome, VS Code, File Explorer]
    end

    Main --> GUI
    GUI --> CoreWidget
    GUI --> Brain
    GUI --> Voice
    GUI --> Memory
    Brain --> Intent
    Brain --> NLP
    Brain --> Memory
    Brain --> AIEngine
    Brain --> Tools
    Memory --> DataFile
    Voice --> SAPI
    Voice --> SpeechAPI
    AIEngine --> Groq
    Tools --> Apps
```

### 3.3 Module Responsibilities

| Module | Responsibility |
|---|---|
| `src/main.py` | Application entry point; starts the GUI |
| `src/ui/gui.py` | Builds UI, manages listening loop, displays chat, exports reports, coordinates user interaction |
| `src/core/brain.py` | Main command processing and response selection |
| `src/core/intent.py` | Keyword-based command intent detection |
| `src/core/nlp.py` | Regex-based extraction of task, note, name, study session, activity, and voice speed values |
| `src/core/memory.py` | Loads/saves JSON data, manages tasks, notes, profile, conversations, sessions, activities, export HTML |
| `src/services/voice.py` | Speech recognition, Windows voice listing, speaking, stop-speaking behavior |
| `src/services/ai_engine.py` | Builds chat history and sends requests to Groq |
| `src/system/tools.py` | Opens/closes apps and launches web searches |

---

## 4. Use Case Model

### 4.1 Use Case Diagram

```mermaid
flowchart LR
    User((Student User))

    UC1[Enter Typed Command]
    UC2[Speak Voice Command]
    UC3[Add Task]
    UC4[Show Tasks]
    UC5[Add Note]
    UC6[Show Notes]
    UC7[Set/View Profile]
    UC8[Manage Voice Settings]
    UC9[Add Study Session]
    UC10[Show Study Plan]
    UC11[Add Activity]
    UC12[Show Activities]
    UC13[Use Focus Mode]
    UC14[View Dashboard]
    UC15[Open/Close Apps]
    UC16[Search Web]
    UC17[Ask AI Question]
    UC18[Export Report/PDF]

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    User --> UC8
    User --> UC9
    User --> UC10
    User --> UC11
    User --> UC12
    User --> UC13
    User --> UC14
    User --> UC15
    User --> UC16
    User --> UC17
    User --> UC18
```

### 4.2 Primary Use Cases

| ID | Use Case | Actor | Description |
|---|---|---|---|
| UC-01 | Submit text command | Student | User types a command and presses Enter or Execute |
| UC-02 | Submit voice command | Student | App listens through microphone and recognizes speech |
| UC-03 | Add task | Student | User creates a reminder/task |
| UC-04 | View tasks | Student | User asks to list saved tasks |
| UC-05 | Add note | Student | User saves a study note |
| UC-06 | View notes | Student | User asks to list saved notes |
| UC-07 | Set name/profile | Student | User stores name or views profile |
| UC-08 | Change voice | Student | User selects a Windows voice or changes voice speed |
| UC-09 | Add study session | Student | User adds a subject and duration |
| UC-10 | Plan activity | Student | User adds an activity for a weekday |
| UC-11 | Focus mode | Student | User blocks most replies during focused work |
| UC-12 | Dashboard | Student | User views task, note, and study stats |
| UC-13 | System tools | Student | User opens/closes apps or searches online |
| UC-14 | AI fallback | Student | Unknown commands are answered by Groq AI |
| UC-15 | Export | Student | User saves activity report or last assistant reply |

---

## 5. Functional Requirements

### 5.1 Command Input

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The system shall allow the user to type a command in the GUI input field. | High |
| FR-02 | The system shall allow the user to submit typed commands using Enter or the Execute button. | High |
| FR-03 | The system shall continuously attempt autonomous voice listening when not busy. | High |
| FR-04 | The system shall prevent duplicate processing of the same command within 3 seconds. | Medium |
| FR-05 | The system shall display user commands and assistant responses in the conversation area. | High |

### 5.2 Voice Input and Output

| ID | Requirement | Priority |
|---|---|---|
| FR-06 | The system shall listen to microphone input using SpeechRecognition. | High |
| FR-07 | The system shall retry once when speech is not understood. | Medium |
| FR-08 | The system shall return to ready state when no voice is detected. | High |
| FR-09 | The system shall speak assistant responses when voice replies are enabled. | High |
| FR-10 | The system shall allow voice replies to be muted through a checkbox. | High |
| FR-11 | The system shall allow the user to interrupt speaking and start listening again. | High |
| FR-12 | The system shall list available Windows voices and allow voice selection. | Medium |
| FR-13 | The system shall store the selected voice name in the profile. | Medium |
| FR-14 | The system shall support faster and slower voice rate commands. | Medium |

### 5.3 Task Management

| ID | Requirement | Priority |
|---|---|---|
| FR-15 | The system shall detect task commands such as `add task`, `create task`, `remember to`, `i need to`, and `remind me to`. | High |
| FR-16 | The system shall save tasks with text and creation timestamp. | High |
| FR-17 | The system shall list saved tasks on request. | High |
| FR-18 | The system shall tell the user when no tasks exist. | Medium |

### 5.4 Note Management

| ID | Requirement | Priority |
|---|---|---|
| FR-19 | The system shall detect note commands such as `add note`, `note that`, and `remember that`. | High |
| FR-20 | The system shall save notes with text and creation timestamp. | High |
| FR-21 | The system shall list saved notes on request. | High |
| FR-22 | The system shall support older note records stored as plain strings. | Medium |

### 5.5 Profile Management

| ID | Requirement | Priority |
|---|---|---|
| FR-23 | The system shall save the user's name from commands like `my name is`, `set name`, and `i am`. | High |
| FR-24 | The system shall greet the user by name when available. | Medium |
| FR-25 | The system shall display stored profile values on request. | Medium |
| FR-26 | The system shall store preferences including voice rate, voice name, focus mode, and pending activity day. | Medium |

### 5.6 Study Sessions

| ID | Requirement | Priority |
|---|---|---|
| FR-27 | The system shall extract study subject and duration from commands like `study math for 1 hour`. | High |
| FR-28 | The system shall convert hours to minutes. | High |
| FR-29 | The system shall save study sessions with subject, duration, date, creation timestamp, and completion status. | High |
| FR-30 | The system shall list saved study sessions with pending/completed status. | Medium |

### 5.7 Activities

| ID | Requirement | Priority |
|---|---|---|
| FR-31 | The system shall detect weekday-based activity commands. | High |
| FR-32 | The system shall calculate the next date for a weekday activity. | High |
| FR-33 | The system shall ask a follow-up question if a weekday is provided without an activity. | Medium |
| FR-34 | The system shall save a pending activity day and complete it from the user's next planned activity response. | Medium |
| FR-35 | The system shall list saved activities with day, date, and activity text. | High |

### 5.8 Focus Mode

| ID | Requirement | Priority |
|---|---|---|
| FR-36 | The system shall enter focus mode on commands such as `start focus mode`. | High |
| FR-37 | While focus mode is active, the system shall reject all intents except `end_focus_mode` and `exit`. | High |
| FR-38 | The system shall exit focus mode on commands such as `exit focus`. | High |

### 5.9 Dashboard

| ID | Requirement | Priority |
|---|---|---|
| FR-39 | The system shall show the total number of tasks. | Medium |
| FR-40 | The system shall show the total number of notes. | Medium |
| FR-41 | The system shall show total and completed study sessions. | Medium |
| FR-42 | The system shall show total completed study time in minutes. | Medium |

### 5.10 System Tools and Search

| ID | Requirement | Priority |
|---|---|---|
| FR-43 | The system shall open Chrome by command. | Medium |
| FR-44 | The system shall open VS Code by command. | Medium |
| FR-45 | The system shall open File Explorer by command. | Medium |
| FR-46 | The system shall close Chrome by command. | Medium |
| FR-47 | The system shall close VS Code by command. | Medium |
| FR-48 | The system shall open Google search results for a query. | Medium |
| FR-49 | The system shall open YouTube search results for a query. | Medium |

### 5.11 AI Fallback

| ID | Requirement | Priority |
|---|---|---|
| FR-50 | The system shall forward unknown commands to the Groq AI API when an API key is configured. | High |
| FR-51 | The system shall include up to 10 recent conversation entries as history for AI fallback. | Medium |
| FR-52 | The system shall return a useful error message when the Groq API key is missing. | High |
| FR-53 | The system shall return an availability message if the AI request fails. | High |

### 5.12 Conversation History

| ID | Requirement | Priority |
|---|---|---|
| FR-54 | The system shall save each processed user command and assistant response. | High |
| FR-55 | The system shall keep only the latest 20 conversation entries. | Medium |
| FR-56 | The system shall support follow-up commands such as `what about that` and `tell me more` by referencing the latest user command. | Low |

### 5.13 Export

| ID | Requirement | Priority |
|---|---|---|
| FR-57 | The system shall export activity reports for the next 7 or 30 days. | High |
| FR-58 | The system shall allow PDF export through `QPrinter`. | High |
| FR-59 | The system shall allow Word-compatible `.doc` export by writing HTML content. | Medium |
| FR-60 | The system shall export the last assistant reply as a PDF. | Medium |
| FR-61 | The system shall notify the user when export succeeds or fails. | High |

### 5.14 Exit

| ID | Requirement | Priority |
|---|---|---|
| FR-62 | The system shall quit when the user says or types `exit`. | High |
| FR-63 | The system shall show a goodbye message before closing. | Medium |

---

## 6. Non-Functional Requirements

### 6.1 Usability

| ID | Requirement |
|---|---|
| NFR-01 | The UI shall present clear status states: ready, listening, thinking, and speaking. |
| NFR-02 | The conversation view shall distinguish user, assistant, and system messages. |
| NFR-03 | The app shall provide both voice and text input for accessibility and backup. |

### 6.2 Performance

| ID | Requirement |
|---|---|
| NFR-04 | Local command processing should complete in less than 1 second under normal conditions. |
| NFR-05 | Voice listening shall use background threads so the GUI remains responsive. |
| NFR-06 | AI fallback requests shall time out after 30 seconds. |

### 6.3 Reliability

| ID | Requirement |
|---|---|
| NFR-07 | The memory layer shall initialize missing JSON keys automatically. |
| NFR-08 | The system shall handle speech recognition errors without crashing. |
| NFR-09 | The system shall handle export errors with a visible error dialog. |

### 6.4 Security and Privacy

| ID | Requirement |
|---|---|
| NFR-10 | The Groq API key shall be loaded from `.env`, not hard-coded. |
| NFR-11 | User tasks, notes, profile, and conversations are stored locally in `data.json`. |
| NFR-12 | Voice recognition and AI fallback may send user speech/text to external services; users should be informed before production use. |

### 6.5 Maintainability

| ID | Requirement |
|---|---|
| NFR-13 | New command types should be added through `intent.py`, `nlp.py`, and `brain.py`. |
| NFR-14 | Persistent data access should remain centralized in `memory.py`. |
| NFR-15 | External service code should remain isolated in `services/` and `system/`. |

### 6.6 Portability

| ID | Requirement |
|---|---|
| NFR-16 | The current release targets Windows. |
| NFR-17 | Future cross-platform support would require replacing Windows SAPI and shell commands. |

---

## 7. Data Requirements

### 7.1 Data Storage File

The application uses a local JSON file:

```text
C:\Users\Taspuu\Desktop\AI\data.json
```

The memory module resolves this file using:

```text
Path(__file__).resolve().parents[3] / "data.json"
```

### 7.2 Entity Relationship Diagram

```mermaid
erDiagram
    DATA_FILE ||--o{ TASK : stores
    DATA_FILE ||--o{ NOTE : stores
    DATA_FILE ||--o{ CONVERSATION : stores
    DATA_FILE ||--|| PROFILE : stores
    DATA_FILE ||--o{ STUDY_SESSION : stores
    DATA_FILE ||--o{ ACTIVITY : stores

    TASK {
        string text
        string created_at
    }

    NOTE {
        string text
        string created_at
    }

    CONVERSATION {
        string user
        string ai
        string created_at
    }

    PROFILE {
        string name
        string voice_rate
        string focus_mode
        string voice_name
        string pending_activity_day
    }

    STUDY_SESSION {
        string subject
        int duration
        string date
        string created_at
        bool completed
    }

    ACTIVITY {
        string activity
        string day
        string date
        int duration
        string created_at
        bool completed
    }
```

### 7.3 JSON Schema Description

```json
{
  "tasks": [
    {
      "text": "finish homework",
      "created_at": "2026-05-15T22:40:00"
    }
  ],
  "notes": [
    {
      "text": "physics chapter 3 is important",
      "created_at": "2026-05-15T22:41:44"
    }
  ],
  "conversations": [
    {
      "user": "my name is tashvi",
      "ai": "Name set to tashvi",
      "created_at": "2026-05-15T22:42:39"
    }
  ],
  "profile": {
    "name": "tashvi",
    "voice_rate": "250",
    "focus_mode": "false",
    "voice_name": "Microsoft Mark - English (United States)",
    "pending_activity_day": ""
  },
  "study_sessions": [
    {
      "subject": "math",
      "duration": 60,
      "date": "2026-05-15",
      "created_at": "2026-05-15T22:00:00",
      "completed": false
    }
  ],
  "activities": [
    {
      "activity": "football",
      "day": "Monday",
      "date": "2026-05-18",
      "duration": null,
      "created_at": "2026-05-15T22:43:14",
      "completed": false
    }
  ]
}
```

---

## 8. Process and Sequence Diagrams

### 8.1 Typed Command Sequence

```mermaid
sequenceDiagram
    actor User
    participant GUI as PyQt5 GUI
    participant Brain as process_command
    participant Intent as detect_intent
    participant Memory as memory.py
    participant Voice as voice.py

    User->>GUI: Type command and press Execute
    GUI->>GUI: Set busy state and clear input
    GUI->>Brain: process_command(command)
    Brain->>Intent: detect_intent(command)
    Intent-->>Brain: intent
    Brain->>Memory: Read/write data if needed
    Memory-->>Brain: Stored or retrieved data
    Brain-->>GUI: response
    GUI->>Memory: add_conversation(command, response)
    GUI->>GUI: Append chat bubbles
    alt Voice replies enabled
        GUI->>Voice: speak(response)
        Voice-->>GUI: on_start/on_end callbacks
    else Voice muted
        GUI->>GUI: Finish cycle
    end
```

### 8.2 Voice Command Sequence

```mermaid
sequenceDiagram
    actor User
    participant GUI as PyQt5 GUI
    participant Thread as Listening Thread
    participant Voice as listen()
    participant Brain as process_command
    participant Memory as data.json

    GUI->>GUI: Timer checks ready state
    GUI->>Thread: Start daemon listening thread
    Thread->>Voice: listen()
    User->>Voice: Speak command
    Voice-->>Thread: recognized command
    Thread->>GUI: emit command_signal
    GUI->>Brain: process_command(command)
    Brain->>Memory: load/save data
    Brain-->>GUI: response
    GUI->>GUI: Display command and response
    GUI->>GUI: Return to ready state
```

### 8.3 Unknown Command AI Fallback

```mermaid
sequenceDiagram
    actor User
    participant GUI
    participant Brain
    participant AI as ai_engine.py
    participant Memory
    participant Groq as Groq API

    User->>GUI: Submit unsupported command
    GUI->>Brain: process_command(command)
    Brain->>AI: ask_ai(command)
    AI->>Memory: get_conversations()
    Memory-->>AI: last 10 conversations
    AI->>Groq: POST /chat/completions
    alt Success
        Groq-->>AI: assistant message
        AI-->>Brain: AI response
    else Missing key or API failure
        AI-->>Brain: Error/availability message
    end
    Brain-->>GUI: response
```

### 8.4 Activity Export Flow

```mermaid
flowchart TD
    A[User clicks Save Activity Report] --> B[Read selected period and format]
    B --> C[Open Save File dialog]
    C --> D{User selected path?}
    D -- No --> E[Cancel export]
    D -- Yes --> F[Build report HTML]
    F --> G{Format}
    G -- PDF --> H[Render HTML with QTextDocument and QPrinter]
    G -- Word --> I[Write HTML to .doc file]
    H --> J{Success?}
    I --> J
    J -- Yes --> K[Show success message]
    J -- No --> L[Show export failed dialog]
```

---

## 9. State Model

### 9.1 GUI State Diagram

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Listening: Timer starts listening
    Listening --> Thinking: Command recognized
    Listening --> Ready: No command or timeout
    Thinking --> Speaking: Response ready and voice enabled
    Thinking --> Ready: Response ready and voice muted
    Speaking --> Ready: Speech finished
    Speaking --> Listening: Stop Talking & Listen
    Ready --> Closing: exit command
    Listening --> Closing: exit command
    Thinking --> Closing: exit command
    Closing --> [*]
```

### 9.2 Focus Mode State Diagram

```mermaid
stateDiagram-v2
    [*] --> Normal
    Normal --> FocusMode: start focus mode
    FocusMode --> FocusMode: Any command except exit/end focus
    FocusMode --> Normal: end focus mode / exit focus
    FocusMode --> [*]: exit
    Normal --> [*]: exit
```

---

## 10. Command Specification

### 10.1 Supported Command Categories

| Category | Example Commands | Result |
|---|---|---|
| Greeting | `hello`, `hi`, `hey` | Assistant greets user |
| Time/Date | `time`, `clock`, `date`, `today` | Shows current time/date |
| Tasks | `add task finish homework`, `show tasks` | Adds/lists tasks |
| Notes | `note that exam starts at 9`, `show notes` | Adds/lists notes |
| Profile | `my name is Tashvi`, `who am i` | Saves/shows profile |
| Voice | `speak faster`, `speak slower` | Changes speech rate |
| Study | `study math for 1 hour`, `study schedule` | Adds/lists sessions |
| Activities | `Monday will be football`, `my activities` | Adds/lists weekly activities |
| Focus | `start focus mode`, `exit focus` | Toggles focus mode |
| Dashboard | `show dashboard`, `my productivity` | Shows productivity summary |
| Apps | `open chrome`, `close vs code` | Opens/closes Windows apps |
| Search | `google python tutorial`, `youtube study music` | Opens browser search |
| Exit | `exit`, `quit`, `go to sleep` | Closes application |
| AI | Any unrecognized prompt | Sends to Groq AI fallback |

### 10.2 Intent Detection Rules

The current system uses keyword matching. If a command contains certain words, it maps to an intent. For example:

- Contains `open chrome`, `browser`, or `google chrome`: `open_chrome`
- Contains `add task`, `create task`, or `remember to`: `add_task`
- Contains `show task`, `my tasks`, or `list tasks`: `show_tasks`
- Contains `google`: `google`
- Contains `youtube`: `youtube`

Because detection is keyword-based, false positives are possible. For example, any command containing `youtube` becomes a YouTube search intent.

---

## 11. External Interfaces

### 11.1 User Interface

The GUI includes:

- Top status bar showing system, mode, state, and voice status
- Animated Study Assistant core widget
- System status card
- Voice reply checkbox
- Stop Talking & Listen button
- Voice selection dropdown
- Activity report period dropdown
- Export format dropdown
- Save Activity Report button
- Save Last Reply as PDF button
- Conversation display
- Clear conversation button
- Text input field
- Execute button

### 11.2 Hardware Interfaces

| Hardware | Usage |
|---|---|
| Microphone | Captures spoken commands |
| Speakers/Headphones | Plays spoken assistant replies |
| Keyboard | Types commands |
| Display | Shows GUI |

### 11.3 Software Interfaces

| Interface | Purpose |
|---|---|
| PyQt5 | Desktop GUI, timers, widgets, PDF printing |
| SpeechRecognition | Captures and recognizes speech |
| PyAudio | Microphone access backend |
| pywin32 | Windows SAPI voice integration |
| python-dotenv | Loads `.env` file |
| requests | Sends Groq API requests |
| webbrowser | Opens Google and YouTube URLs |
| Windows shell | Opens/closes apps |

### 11.4 API Interface

Groq endpoint:

```text
POST https://api.groq.com/openai/v1/chat/completions
```

Request includes:

- `model`: `llama-3.1-8b-instant`
- `messages`: system prompt, conversation history, and current user prompt
- `max_tokens`: 500

Authentication:

```text
Authorization: Bearer GROQ_API_KEY
```

---

## 12. Validation and Error Handling

| Area | Current Behavior |
|---|---|
| Empty typed command | Ignored |
| Empty task/note/name | Assistant asks user to provide missing value |
| No voice detected | Returns to ready state |
| Speech not understood | Retries once |
| Speech service error | Prints error and returns no command |
| Missing Groq API key | Returns message asking user to add key |
| Groq request failure | Returns AI service unavailable message |
| Export failure | Shows critical message box |
| No last reply to export | Shows information message |
| Corrupt/missing JSON file | Initializes default data structure |

---

## 13. Testing Requirements

### 13.1 Functional Test Cases

| Test ID | Scenario | Input | Expected Result |
|---|---|---|---|
| TC-01 | Start app | `python src/main.py` | GUI opens and shows online message |
| TC-02 | Greeting | `hello` | Assistant greets user |
| TC-03 | Set name | `my name is Tashvi` | Profile name is saved |
| TC-04 | Personalized greeting | `hello` after setting name | Assistant greets by name |
| TC-05 | Add task | `remember to drink water` | Task saved |
| TC-06 | Show tasks | `show tasks` | Saved tasks listed |
| TC-07 | Add note | `note that exam starts at 9` | Note saved |
| TC-08 | Show notes | `show notes` | Saved notes listed |
| TC-09 | Study session | `study math for 1 hour` | Session saved as 60 minutes |
| TC-10 | Activity | `Monday will be football` | Activity saved for next Monday |
| TC-11 | Activity follow-up | `Monday will be` then `I will play football` | Pending day completed |
| TC-12 | Focus mode blocks commands | `start focus mode`, then `show tasks` | Focus mode warning shown |
| TC-13 | Exit focus mode | `exit focus` | Normal mode restored |
| TC-14 | Dashboard | `show dashboard` | Productivity summary shown |
| TC-15 | Google search | `google python tutorial` | Browser opens Google results |
| TC-16 | YouTube search | `youtube study music` | Browser opens YouTube results |
| TC-17 | Voice speed faster | `speak faster` | Voice rate set to 250 |
| TC-18 | Voice speed slower | `speak slower` | Voice rate set to 150 |
| TC-19 | AI fallback missing key | Unknown command without key | Missing key message shown |
| TC-20 | Export report | Click Save Activity Report | PDF or DOC file saved |
| TC-21 | Export last reply | Click Save Last Reply as PDF | Last response saved as PDF |
| TC-22 | Exit | `exit` | Application closes |

### 13.2 Non-Functional Test Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| NFT-01 | Submit commands rapidly | GUI remains responsive |
| NFT-02 | Corrupt `data.json` temporarily | App initializes safe default data |
| NFT-03 | Disable network | Local commands still work |
| NFT-04 | Missing microphone | App handles speech error without crashing |
| NFT-05 | Missing Groq key | App shows clear key message |

---

## 14. Limitations

- The app does not include user authentication.
- The app does not encrypt `data.json`.
- The app does not currently provide delete/edit commands for tasks, notes, sessions, or activities.
- Study sessions can be marked completed in memory code, but there is no current user-facing command for completion.
- Activity and task duplication can occur.
- Command detection is simple keyword matching, not advanced natural language understanding.
- Speech recognition requires network access through the recognizer service.
- The app is not fully cross-platform because of Windows-specific voice and shell features.
- The Word export is an HTML document saved with a `.doc` extension, not a native `.docx` file.

---

## 15. Future Enhancements

- Add edit/delete/complete commands for tasks and study sessions.
- Add calendar view for activities and study sessions.
- Add duplicate detection for repeated tasks or activities.
- Add local offline speech recognition.
- Add proper `.docx` export.
- Add settings screen for API key, voice rate, and assistant behavior.
- Add automated tests for intent detection, NLP extraction, and memory functions.
- Add cross-platform app launching and text-to-speech support.
- Add database storage such as SQLite for stronger reliability.
- Add privacy notice for external AI and speech services.

---

## 16. Requirements Traceability Matrix

| Feature | Main Files | Requirements |
|---|---|---|
| GUI startup | `src/main.py`, `src/ui/gui.py` | FR-01, FR-02, FR-05 |
| Voice listening | `src/ui/gui.py`, `src/services/voice.py` | FR-03, FR-06, FR-07, FR-08 |
| Voice speaking | `src/ui/gui.py`, `src/services/voice.py` | FR-09, FR-10, FR-11, FR-12, FR-13, FR-14 |
| Intent handling | `src/core/brain.py`, `src/core/intent.py` | FR-15 through FR-56 |
| NLP extraction | `src/core/nlp.py` | FR-15, FR-19, FR-23, FR-27, FR-31 |
| Memory | `src/core/memory.py`, `data.json` | FR-16, FR-20, FR-26, FR-29, FR-35, FR-54, FR-55 |
| AI fallback | `src/services/ai_engine.py` | FR-50, FR-51, FR-52, FR-53 |
| System tools | `src/system/tools.py` | FR-43 through FR-49 |
| Export | `src/ui/gui.py`, `src/core/memory.py` | FR-57 through FR-61 |
| Exit | `src/ui/gui.py`, `src/core/brain.py` | FR-62, FR-63 |

---

## 17. Acceptance Criteria

The project shall be considered acceptable when:

- The GUI launches with `python src/main.py`.
- The user can submit commands by typing.
- The assistant can process supported local commands.
- Tasks, notes, profile data, study sessions, activities, and conversations persist in `data.json`.
- Voice replies work on a Windows system with SAPI voices installed.
- The assistant handles missing AI key and speech errors gracefully.
- Activity reports and last replies can be exported.
- Diagrams and requirements in this SRS match the implemented source files.

