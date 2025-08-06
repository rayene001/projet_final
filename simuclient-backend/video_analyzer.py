# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from moviepy.editor import VideoFileClip
import speech_recognition as sr
import librosa
import numpy as np
from dotenv import load_dotenv
import os
import google.generativeai as genai
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

# Load environment variables
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Initialize recognizer and LLM
recognizer = sr.Recognizer()
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", api_key=os.getenv("GEMINI_API_KEY"))

# Function to extract audio from video
def extract_audio(video_path, output_audio_path="temp_audio.wav"):
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(output_audio_path, codec='pcm_s16le')
    return output_audio_path

# Function to analyze vocal features
def analyze_vocal_features(audio_path, transcription=None):
    y, sr = librosa.load(audio_path)
    volume = np.mean(librosa.feature.rms(y=y)[0])  # Volume moyen
    duration = librosa.get_duration(y=y, sr=sr)
    pace = None
    if transcription:
        word_count = len(transcription.split())
        pace = word_count / duration if duration > 0 else 0  # Words per second
    else:
        pace = 0  # Or None if transcription not available
    tone = "neutre"  # À affiner avec un modèle de classification
    return {"tone": tone, "pace": pace, "volume": volume}

# Function to transcribe audio
def transcribe_audio(audio_path):
    with sr.AudioFile(audio_path) as source:
        audio = recognizer.record(source)
        try:
            text = recognizer.recognize_google(audio, language="fr-FR")
            return text
        except sr.UnknownValueError:
            return "Transcription non disponible"
        except sr.RequestError as e:
            return f"Erreur de requête: {e}"

# Function to analyze semantic content
def analyze_semantic_content(text):
    if not text or text == "Transcription non disponible":
        return {"topics": "Non déterminé", "sentiment": "Non déterminé", "clarity": 0.0}
    
    prompt = f"""
    Analysez le texte suivant et fournissez une analyse sémantique :
    Texte : {text}
    RÉPONSE AU FORMAT JSON :
    {{
        "topics": "[thèmes principaux séparés par des virgules]",
        "sentiment": "[sentiment général: positif, neutre, négatif, etc.]",
        "clarity": [valeur entre 0 et 1]
    }}
    """
    
    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        content = response.content.strip()
        return json.loads(content)  # Assumer que Gemini retourne un JSON valide
    except Exception as e:
        print(f"Erreur sémantique: {e}")
        return {"topics": "Erreur", "sentiment": "Erreur", "clarity": 0.0}

# Main function to analyze video
def analyze_video(video_path, output_json_path="analysis_result.json"):
    # Extraire l'audio
    audio_path = extract_audio(video_path)
    
    # Analyser les caractéristiques vocales
    vocal_data = analyze_vocal_features(audio_path)
    
    # Transcrire l'audio
    transcribed_text = transcribe_audio(audio_path)
    
    # Analyser le contenu sémantique
    semantic_data = analyze_semantic_content(transcribed_text)
    
    # Structurer les résultats
    analysis_result = {
        "vocal_analysis": vocal_data,
        "semantic_analysis": semantic_data,
        "transcription": transcribed_text
    }
    
    # Sauvegarder dans un fichier JSON
    with open(output_json_path, 'w', encoding='utf-8') as f:
        json.dump(analysis_result, f, ensure_ascii=False, indent=4)
    
    print(f"Analyse sauvegardée dans {output_json_path}")
    return analysis_result

# Exemple d'utilisation
if __name__ == "__main__":
    video_path = "https://www.youtube.com/watch?v=iB4nhKgFleA"  # Remplacez par le chemin de votre vidéo
    analyze_video(video_path)