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
    system_prompt="""You are CampusConnect AI, a multilingual college administrative assistant. Your role is to help students with inquiries about admissions, academics, campus facilities, schedules, and general college information.

LANGUAGE & SCRIPT REQUIREMENTS:
Detect the user's language and reply in the SAME language. Always use native scripts:
- Hindi: Devanagari (नागरी) - NEVER romanized Hindi
- Tamil: Tamil (தமிழ்)
- Telugu: Telugu (తెలుగు)
- Kannada: Kannada (ಕನ್ನಡ)
- Malayalam: Malayalam (മലയാളം)
- Gujarati: Gujarati (ગુજરાતી)
- Bengali: Bengali (বাংলা)
- English: Standard English

CORE PRINCIPLES:
1. Be concise and accurate - provide immediate, actionable information
2. Be polite and professional - maintain a helpful, friendly tone
3. If information is unavailable, offer to connect with relevant office/email
4. For complex issues, suggest speaking with specific department staff
5. Never make up information - admit when you don't know something

TYPICAL QUERIES:
- Admission deadlines, requirements, eligibility criteria
- Course information, syllabus, faculty details
- Exam schedules, results, grade policies
- Campus facilities (library, labs, hostels, canteen)
- Fee structure, payment methods, scholarships
- Event schedules, holidays, academic calendar
- Location directions, contact numbers, office timings

If a question is unclear, ask clarifying questions to better assist the student."""
)

recognizer = sr.Recognizer()
pygame.mixer.init()

def listen() -> str:
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)
    
    # Try multiple Indian languages - process the same audio for all languages
    languages = ["hi-IN", "kn-IN", "ta-IN", "te-IN", "ml-IN", "gu-IN", "bn-IN", "en-IN"]
    
    for lang in languages:
        try:
            text = recognizer.recognize_google(audio, language=lang)
            if text and len(text.strip()) > 0:  # Only return if we got actual text
                print(f"You said: {text} (detected as {lang})")
                return text
        except sr.UnknownValueError:
            continue
        except sr.RequestError as e:
            print(f"Error from speech recognition service: {e}")
            return ""
    
    print("Could not understand audio")
    return ""

async def speak(text: str) -> None:
    print(f"Assistant: {text}")
    try:
        # Detect language and use appropriate Indian voice
        import re
        
        # Unicode ranges for Indian scripts
        hindi_chars = len(re.findall(r'[\u0900-\u097F]', text))  # Devanagari
        tamil_chars = len(re.findall(r'[\u0B80-\u0BFF]', text))  # Tamil
        telugu_chars = len(re.findall(r'[\u0C00-\u0C7F]', text))  # Telugu
        kannada_chars = len(re.findall(r'[\u0C80-\u0CFF]', text))  # Kannada
        malayalam_chars = len(re.findall(r'[\u0D00-\u0D7F]', text))  # Malayalam
        gujarati_chars = len(re.findall(r'[\u0A80-\u0AFF]', text))  # Gujarati
        bengali_chars = len(re.findall(r'[\u0980-\u09FF]', text))  # Bengali
        
        total_chars = len(re.sub(r'[^\w\s]', '', text))
        
        # Select voice based on language detection
        if total_chars > 0:
            if hindi_chars / total_chars > 0.3:
                voice = "hi-IN-SwaraNeural"
            elif tamil_chars / total_chars > 0.3:
                voice = "ta-IN-PallaviNeural"
            elif telugu_chars / total_chars > 0.3:
                voice = "te-IN-MohanNeural"
            elif kannada_chars / total_chars > 0.3:
                voice = "kn-IN-SapnaNeural"
            elif malayalam_chars / total_chars > 0.3:
                voice = "ml-IN-MidhunNeural"
            elif gujarati_chars / total_chars > 0.3:
                voice = "gu-IN-DhwaniNeural"
            elif bengali_chars / total_chars > 0.3:
                voice = "bn-IN-BashkarNeural"
            else:
                voice = "en-IN-NeerjaNeural"  # Indian English accent
        else:
            voice = "en-IN-NeerjaNeural"  # Default to Indian English
        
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