import whisper
import librosa
import numpy as np
import os
from moviepy.editor import VideoFileClip

def extract_audio(video_path, audio_path="temp_audio.wav"):
    print("Extracting audio...")
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(audio_path, verbose=False, logger=None)
    return audio_path

def analyze_speech(audio_path):
    print("Analyzing speech...")
    model = whisper.load_model("base")
    result = model.transcribe(audio_path)
    transcript = result["text"]
    filler_words = ["um", "uh", "like", "you know", "basically", "actually", "literally"]
    word_count = len(transcript.split())
    filler_count = sum(transcript.lower().count(word) for word in filler_words)
    filler_ratio = filler_count / max(word_count, 1)
    y, sr = librosa.load(audio_path)
    duration = librosa.get_duration(y=y, sr=sr)
    words_per_second = word_count / max(duration, 1)
    rms = librosa.feature.rms(y=y)[0]
    energy_std = np.std(rms)
    energy_mean = np.mean(rms)
    energy_consistency = 1 - min(energy_std / max(energy_mean, 0.001), 1)
    intervals = librosa.effects.split(y, top_db=30)
    total_speech = sum(end - start for start, end in intervals) / sr
    pause_ratio = 1 - (total_speech / max(duration, 1))
    return {"transcript": transcript, "word_count": word_count, "filler_ratio": filler_ratio, "words_per_second": words_per_second, "energy_consistency": energy_consistency, "pause_ratio": pause_ratio, "duration": duration}

def calculate_confidence(speech_data):
    filler_score = 1 - min(speech_data["filler_ratio"] * 10, 1)
    wps = speech_data["words_per_second"]
    if 2.0 <= wps <= 3.5:
        pace_score = 1.0
    elif 1.5 <= wps < 2.0 or 3.5 < wps <= 4.0:
        pace_score = 0.7
    else:
        pace_score = 0.4
    energy_score = speech_data["energy_consistency"]
    pause_score = 1 - min(speech_data["pause_ratio"] * 2, 1)
    confidence = (filler_score * 0.35 + pace_score * 0.30 + energy_score * 0.20 + pause_score * 0.15)
    return round(min(confidence * 100, 100), 1)

def calculate_tolerance(speech_data):
    energy_stability = speech_data["energy_consistency"]
    pr = speech_data["pause_ratio"]
    if 0.1 <= pr <= 0.3:
        pause_control = 1.0
    elif pr < 0.1:
        pause_control = 0.6
    else:
        pause_control = 0.4
    consistency = 1 - min(abs(speech_data["words_per_second"] - 2.5) / 2.5, 1)
    filler_score = 1 - min(speech_data["filler_ratio"] * 10, 1)
    tolerance = (energy_stability * 0.35 + pause_control * 0.30 + consistency * 0.20 + filler_score * 0.15)
    return round(min(tolerance * 100, 100), 1)

def analyze_video(video_path):
    print(f"Analyzing: {video_path}")
    audio_path = extract_audio(video_path)
    speech_data = analyze_speech(audio_path)
    confidence = calculate_confidence(speech_data)
    tolerance = calculate_tolerance(speech_data)
    print("========== RESULTS ==========")
    print(f"Confidence Score : {confidence}%")
    print(f"Tolerance Score  : {tolerance}%")
    print("=============================")
    if os.path.exists(audio_path):
        os.remove(audio_path)
    return confidence, tolerance

if __name__ == "__main__":
    analyze_video("student.mp4")
