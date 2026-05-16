# AI Assistant GUI

This project is a graphical user interface (GUI) for an AI assistant built in Python. The assistant can process voice commands and respond accordingly, while also maintaining a history of conversations.

## Project Structure

```
ai-assistant-gui
├── src
│   ├── main.py        # Entry point of the application
│   ├── brain.py       # Logic for processing commands
│   ├── memory.py      # Storage for conversation history
│   └── gui.py         # Graphical user interface
├── requirements.txt    # List of dependencies
└── README.md           # Project documentation
```

## Setup Instructions

1. Clone the repository:
   ```
   git clone <repository-url>
   cd ai-assistant-gui
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage Guidelines

- Run the application by executing the `main.py` file:
  ```
  python src/main.py
  ```

- The assistant will greet you and wait for your commands. You can say "exit" to close the application.

## Features

- Voice command recognition
- Conversational history storage
- User-friendly graphical interface

## Acknowledgments

This project utilizes various libraries for GUI development and voice recognition. Please refer to the `requirements.txt` for a complete list of dependencies.