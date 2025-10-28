# CampusConnect - GenAI Project

A multilingual voice assistant for college administrative tasks. CampusConnect AI helps students with inquiries about admissions, academics, campus facilities, schedules, and general college information in multiple Indian languages.

## Features

- **Multilingual Support**: Supports Hindi, Tamil, Telugu, Kannada, Malayalam, Gujarati, Bengali, and English
- **Natural Language Processing**: Powered by Google Gemini AI
- **Voice Interaction**: Speech-to-text and text-to-speech capabilities
- **Native Script Support**: Responses in appropriate native scripts (Devanagari, Tamil, Telugu, etc.)

## Prerequisites

- Python 3.13 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Microphone (for voice input)
- Google API key with Gemini access

## Installation

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd CampusConnect
   ```

2. **Install dependencies using uv**:

   ```bash
   uv sync
   ```

3. **Set up environment variables**:

   Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Google API key:

   ```
   GOOGLE_API_KEY=your_actual_api_key_here
   ```

## Running the Application

Run the application using uv:

```bash
uv run main.py
```

The voice assistant will start and you can interact with it by speaking. Say 'quit', 'exit', or 'bye' to exit the application.

## Usage

1. The assistant will greet you when it starts
2. Speak your question in any supported language
3. The assistant will respond in the same language
4. For complex queries, the assistant may suggest contacting specific departments

## Dependencies

- `pydantic-ai` - AI agent framework
- `google-genai` - Google Gemini integration
- `python-dotenv` - Environment variable management
- `SpeechRecognition` - Speech-to-text
- `PyAudio` - Audio input handling
- `edge-tts` - Text-to-speech
- `pygame` - Audio playback

## Troubleshooting

- **Microphone not working**: Ensure your microphone is properly connected and permissions are granted
- **API errors**: Verify your Google API key is correct and has Gemini access enabled
- **Audio issues**: Check that your system audio is working properly
