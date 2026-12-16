import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os

# pip install pocketsphinx

recognizer = sr.Recognizer()
engine = pyttsx3.init() 
newsapi = os.getenv("your key")

def speak_old(text):
    engine.say(text)
    engine.runAndWait()

def speak(text):
    tts = gTTS(text)
    tts.save('temp.mp3') 

    # Initialize Pygame mixer
    pygame.mixer.init()

    # Load the MP3 file
    pygame.mixer.music.load('temp.mp3')

    # Play the MP3 file
    pygame.mixer.music.play()

    # Keep the program running until the music stops playing
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    
    pygame.mixer.music.unload()
    os.remove("temp.mp3") 

def aiProcess(command):
    client = OpenAI(your key)

    completion = client.chat.completions.create(
    model="gpt-3.5-turbo",
    messages=[
        {"role": "system", "content": "You are a virtual assistant named jarvis skilled in general tasks like Alexa and Google Cloud. Give short responses please"},
        {"role": "user", "content": command}
    ]
    )

    return completion.choices[0].message.content

def processCommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://google.com")
    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com")
    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in c.lower():
        webbrowser.open("https://linkedin.com")
    elif c.lower().startswith("play"):
        song = c.lower().split(" ")[1]
        link = musicLibrary.music[song]
        webbrowser.open(link)

    elif "news" in c.lower():
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            # Parse the JSON response
            data = r.json()
            
            # Extract the articles
            articles = data.get('articles', [])
            
            # Print the headlines
            for article in articles:
                speak(article['title'])

    else:
        # Let OpenAI handle the request
        output = aiProcess(c)
        speak(output) 

    
if __name__ == "__main__":
    r = sr.Recognizer()

    r.dynamic_energy_threshold = True
    r.pause_threshold = 0.8

    speak("Initializing Bot")

    with sr.Microphone() as source:
        print("Calibrating microphone...")
        r.adjust_for_ambient_noise(source, duration=2)

    while True:
        try:
            with sr.Microphone() as source:
                print("Listening for Bot...")
                audio = r.listen(
                    source,
                    timeout=10,
                    phrase_time_limit=5
                )

            print("Recognizing...")
            word = r.recognize_google(audio, language="en-IN")
            print("Detected:", word)

            if "jarvis" in word.lower():
                speak("Yes, how can I help you?")

                with sr.Microphone() as source:
                    print("Jarvis Active...")
                    audio = r.listen(
                        source,
                        timeout=10,
                        phrase_time_limit=10
                    )

                command = r.recognize_google(
                    audio, language="en-IN"
                )

                print("Command:", command)
                processCommand(command)

        except sr.WaitTimeoutError:
            print("Waiting for your voice...")

        except sr.UnknownValueError:
            print("Could not understand. Try again.")

        except sr.RequestError as e:
            print("Speech recognition network error:", e)

        except KeyboardInterrupt:
            print("Assistant stopped.")
            break

        except Exception as e:
            print("Error:", repr(e))
