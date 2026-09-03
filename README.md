# 🤖 Study Assistant AI

### An AI-Powered Desktop Productivity Assistant for Students

**Study Assistant AI** is a Python-based desktop application designed to help students manage study activities, organize tasks and notes, track productivity, interact through voice or text commands, and access AI-powered assistance.

The application combines multiple student productivity tools into a single desktop interface.

---

## ✨ Features

### 📚 Study Management

* Create and manage study tasks
* Create and manage notes
* Plan and manage study sessions
* Manage weekly activities
* Organize study-related information

### 🎙️ Voice & Command Interaction

* Text-based commands
* Voice interaction
* Voice selection
* Speech-speed control
* Command-based interactions

### 🎯 Focus & Productivity

* Focus mode
* Study session management
* Productivity tracking
* Productivity dashboard
* Activity monitoring

### 🔎 Web Search

* Google search integration
* YouTube search integration

### 🤖 AI Assistance

* AI-powered fallback conversation
* Assistance when predefined commands cannot handle a request
* Conversation history

### 💻 System Interaction

* Open selected Windows applications
* Close selected Windows applications

### 📄 Reports & Data

* Local JSON-based data storage
* Export reports in PDF format
* Word-compatible report export

---

## 🛠️ Technologies Used

* **Python**
* **PyQt5** — Desktop graphical user interface
* **JSON** — Local data storage
* **Speech Recognition** — Voice command input
* **Text-to-Speech** — Voice responses
* **Web Search Integration**
* **Groq AI** — AI-powered fallback conversation
* **PDF Report Generation**
* **Word-Compatible Report Export**

---

## 📂 Project Structure

```text
Study-Assistant-AI/
│
├── ai-assistant-gui/
│   └── src/
│       ├── main.py         # Application entry point
│       ├── core/           # Core application logic
│       ├── services/       # Services and integrations
│       ├── system/         # System-related functionality
│       └── ui/             # Graphical user interface
│
├── COMMANDS.txt            # Supported commands
├── SRS.md                  # Software Requirements Specification
├── data.json               # Local application data
├── requirements.txt        # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/taspuu/Study-Assistant-AI.git
```

### 2. Navigate to the Project

```bash
cd Study-Assistant-AI
```

### 3. Install Dependencies

Install the required Python packages using:

```bash
pip install -r requirements.txt
```

### 4. Run the Application

Navigate to the application directory:

```bash
cd ai-assistant-gui
```

Then run the application:

```bash
python src/main.py
```

---

## ⚙️ How It Works

Study Assistant AI provides a desktop interface where students can manage their academic and productivity-related activities.

Users can interact with the application using supported text or voice commands. The system processes these commands and performs actions such as managing tasks, notes, study sessions, and other productivity features.

When a user request cannot be handled by the predefined commands, the application can use AI-powered fallback conversation to provide additional assistance.

The application also supports web search, productivity tracking, focus tools, system interactions, and report generation.

---

## 📋 Documentation

The repository includes additional project documentation:

* **SRS.md** — Software Requirements Specification containing detailed system requirements and features.
* **COMMANDS.txt** — Supported commands and interactions.
* **requirements.txt** — Required Python packages and dependencies.

---

## 🧠 What I Learned

Through this project, I practiced:

* Python application development
* Building desktop applications with PyQt5
* Designing graphical user interfaces
* Organizing a larger Python project
* Managing application data with JSON
* Voice and text-based interaction
* Speech recognition concepts
* Text-to-speech functionality
* Web search integration
* AI API integration
* Productivity application design
* Report generation
* System interaction through Python
* Software requirements documentation

---

## 🔮 Future Improvements

* ☁️ Add cloud synchronization
* 📱 Develop a mobile version
* 📊 Add more advanced productivity analytics
* 🔔 Add study reminders and notifications
* 📅 Add calendar integration
* 🎨 Further improve the UI/UX
* 🧠 Add more advanced AI capabilities
* 🌐 Add additional online integrations

---

## 👨‍💻 Author

**Fahidul Islam Taspi**

CSE Student | Aspiring Full-Stack Web Developer

🔗 [LinkedIn](https://www.linkedin.com/in/taspi180/)

---

⭐ If you find this project interesting, consider giving it a star!
