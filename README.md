# JARVIS Assistant v1.0

A powerful Python-based voice and text-based virtual assistant inspired by JARVIS. This assistant can perform a wide range of tasks, from productivity management to entertainment, using both voice commands and text input.

## Features

- **Voice & Text Interaction**: Operates via voice commands or text input if no microphone is detected.
- **Productivity**: Create reminders, take notes, and manage files.
- **Information Retrieval**: Search Wikipedia, Google, get weather updates, and read news headlines.
- **System Control**: Open applications, monitor system resources (CPU, RAM, Battery), and shutdown commands.
- **Utilities**: Perform mathematical calculations, convert units, check time/date, and tell jokes.
- **Communication**: Send emails (requires configuration).
- **Entertainment**: Play music or videos on YouTube.

## Prerequisites

- Python 3.6 or higher
- An active internet connection for most features

## Installation

1.  **Clone the repository** (if applicable) or download the `main.py` file.

2.  **Install Required Libraries**:
    Open your terminal or command prompt and run the following command to install all dependencies:

    ```bash
    pip install pyttsx3 pywhatkit wikipedia pyjokes SpeechRecognition psutil requests pyaudio
    ```

    *Note regarding PyAudio*: If you encounter issues installing `pyaudio` on Windows, try:
    ```bash
    pip install pipwin
    pipwin install pyaudio
    ```

## Configuration (Optional)

To enable Weather and News features, you need to add your API keys in the `main.py` file:
1.  Open `main.py`.
2.  Search for `YOUR_API_KEY_HERE` inside the `get_weather` function and replace it with your OpenWeatherMap API key.
3.  Search for `YOUR_NEWS_API_KEY` inside the `get_news` function and replace it with your NewsAPI key.
4.  To use the email feature, update the `user_preferences` dictionary with your email credentials (use an App Password for Gmail).

## Usage

Run the script using Python:

```bash
python main.py
```

### Voice Mode
- Say **"Hey Jarvis"** or **"Jarvis"** to wake the assistant.
- Speak your command clearly.

### Text Mode
- If no microphone is detected or Speech Recognition fails, Jarvis will default to Text Mode.
- Type your commands directly into the console.

## Available Commands

### General
- `help`: Show available commands
- `time`: Get current time
- `date`: Get current date
- `quit` / `exit` / `shutdown`: Close the assistant

### Internet & Info
- `play [song name]`: Play music on YouTube
- `who is [person]`: Search Wikipedia for a person
- `tell me about [topic]`: Search Wikipedia for a topic
- `search [query]`: Google search
- `weather` / `weather in [city]`: Get weather info
- `news`: Get top news headlines

### Productivity
- `remind me to [task]`: Set a reminder
- `show reminders`: List all reminders
- `add note [content]`: Save a note
- `show notes`: List all notes
- `calculate [expression]`: Perform math (e.g., "calculate 5 plus 3")
- `convert [amount] [unit] to [unit]`: Unit conversion (e.g., "convert 10 km to miles")

### System
- `system status`: Show CPU, Memory, and Battery info
- `open [app name]`: Launch applications (notepad, calculator, browser, etc.)
- `create file [filename]`: Create a new text file
- `list files`: List files in the current directory
- `delete file [filename]`: Delete a file

## Troubleshooting

- **Microphone Error**: Ensure your microphone is connected and set as default. If errors persist, the assistant will switch to text mode.
- **Import Errors**: If you see "ModuleNotFoundError", ensure you have installed all the required libraries using pip.
