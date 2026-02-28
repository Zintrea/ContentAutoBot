import asyncio
import edge_tts
import subprocess
import os
import requests
from faster_whisper import WhisperModel

# Configuration
FFMPEG_PATH = r"C:\ffmpeg\ffmpeg.exe"
OUTPUT_DIR = "output"
VOICE = "en-US-ChristopherNeural"
FONT_PATH = r"C\:/Windows/Fonts/arialbd.ttf"
BG_IMAGE_URL = "https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?q=80&w=1080&h=1920&auto=format&fit=crop"

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def get_background_image():
    bg_path = os.path.join(OUTPUT_DIR, "background.jpg")
    if not os.path.exists(bg_path):
        print("Fetching background...")
        r = requests.get(BG_IMAGE_URL)
        with open(bg_path, 'wb') as f: f.write(r.content)
    return bg_path

async def generate_voice(text):
    print("Generating voice...")
    audio_path = os.path.join(OUTPUT_DIR, "voice.mp3")
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(audio_path)
    return audio_path

def get_word_timestamps(audio_path):
    print("AI is listening to the audio for perfect sync (Whisper)...")
    # Using 'base' model for speed and accuracy balance
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, word_timestamps=True)
    
    words_data = []
    for segment in segments:
        for word in segment.words:
            words_data.append({
                "word": word.word.strip().upper(),
                "start": word.start,
                "end": word.end
            })
    return words_data

def render_whisper_video(audio_path, words_data, bg_path):
    print(f"--- Rendering Whisper-Synced Video ({len(words_data)} words) ---")
    output_path = os.path.join(OUTPUT_DIR, "pro_whisper_sync.mp4")
    total_duration = words_data[-1]["end"] + 1.0
    
    num_frames = int(total_duration * 25)
    vf = [f"scale=4000:-1,zoompan=z='min(zoom+0.0006,1.4)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={num_frames}:s=1080x1920"]

    for item in words_data:
        word = item["word"].replace("'", "").replace(":", "")
        start = item["start"]
        end = item["end"]
        
        vf.append(
            f"drawtext=text='{word}':fontcolor=yellow:fontsize=150:fontfile='{FONT_PATH}':"
            f"x=(w-text_w)/2:y=(h-text_h)/2:shadowcolor=black@0.8:shadowx=8:shadowy=8:"
            f"enable='between(t,{start},{end})'"
        )

    cmd = [
        FFMPEG_PATH, "-y",
        "-loop", "1", "-t", str(total_duration), "-i", bg_path,
        "-i", audio_path,
        "-vf", ",".join(vf),
        "-c:v", "mpeg4", "-q:v", "4",
        "-c:a", "aac", "-shortest",
        output_path
    ]
    
    process = subprocess.run(cmd, capture_output=True, text=True)
    if process.returncode == 0:
        print(f"SUCCESS! Whisper-Synced Video created: {output_path}")
    else:
        print(f"FFMPEG ERROR: {process.stderr}")

async def main():
    script = (
        "STOP WAITING FOR THE PERFECT MOMENT. TAKE THE MOMENT AND MAKE IT PERFECT. "
        "YOUR ONLY LIMIT IS YOUR MIND."
    )
    
    bg_path = get_background_image()
    audio_path = await generate_voice(script)
    words_data = get_word_timestamps(audio_path)
    
    if words_data:
        render_whisper_video(audio_path, words_data, bg_path)
    else:
        print("Error: Whisper could not detect any words.")

if __name__ == "__main__":
    asyncio.run(main())
