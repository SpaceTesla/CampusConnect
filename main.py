from pydantic_ai import Agent
from dotenv import load_dotenv
import asyncio
import speech_recognition as sr
import edge_tts

load_dotenv()

agent = Agent(
    'google-gla:gemini-2.5-flash-lite',
    system_prompt="You are a helpful assistant. Detect the user's language from their message and reply strictly in that same language."
)

recognizer = sr.Recognizer()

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
        communicate = edge_tts.Communicate(text)
        await communicate.save("output.mp3")
        
        import subprocess
        import os
        subprocess.run(["start", "/min", "output.mp3"], shell=True, check=False)
        
        import time
        time.sleep(2)
        
        if os.path.exists("output.mp3"):
            os.remove("output.mp3")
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