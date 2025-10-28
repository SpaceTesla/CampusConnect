from pydantic_ai import Agent
from dotenv import load_dotenv
import asyncio
import speech_recognition as sr
import edge_tts
import pygame
import io

load_dotenv()

agent = Agent(
    'google-gla:gemini-2.5-flash-lite',
    system_prompt="""You are a helpful assistant. Detect the user's language from their message and reply in that same language.
    IMPORTANT: If the user speaks Hindi, reply ONLY in Devanagari script (नागरी लिपि में). Never use romanized Hindi (like 'namaste' or 'kaise ho').
    Use proper Devanagari characters for Hindi responses. For all other languages, reply in their native script."""
)

recognizer = sr.Recognizer()
pygame.mixer.init()

def listen() -> str:
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
    
    try:
        text = recognizer.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Could not understand audio")
        return ""
    except sr.RequestError as e:
        print(f"Error from speech recognition service: {e}")
        return ""

async def speak(text: str) -> None:
    print(f"Assistant: {text}")
    try:
        # Try to detect language and use appropriate voice
        import re
        
        # Count Hindi/Devanagari characters
        hindi_chars = len(re.findall(r'[\u0900-\u097F]', text))
        total_chars = len(re.sub(r'[^\w\s]', '', text))
        
        # Use Hindi voice if >30% Hindi characters, else use English
        if total_chars > 0 and hindi_chars / total_chars > 0.3:
            voice = "hi-IN-SwaraNeural"  # Hindi voice
        else:
            voice = "en-US-AriaNeural"   # English voice
        
        communicate = edge_tts.Communicate(text, voice=voice)
        
        audio_stream = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_stream.write(chunk["data"])
        
        audio_stream.seek(0)
        
        pygame.mixer.music.load(audio_stream)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            await asyncio.sleep(0.1)
    except Exception as e:
        print(f"TTS error: {e}")

async def main() -> None:
    print("Voice assistant started! Say 'quit' to exit.")
    await speak("Hello! How can I help you?")
    
    while True:
        user_input = listen()
        
        if not user_input:
            continue
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            await speak("Goodbye!")
            break
        
        response = await agent.run(user_input)
        await speak(str(response.output))

if __name__ == "__main__":
    asyncio.run(main())