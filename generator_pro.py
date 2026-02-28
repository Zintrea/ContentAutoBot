import asyncio
import edge_tts
import subprocess
import os
import random
import requests
from faster_whisper import WhisperModel
from dotenv import load_dotenv

load_dotenv()

# Configuration
FFMPEG_PATH = r"C:\ffmpeg\ffmpeg.exe"
# ... (rest of config)
OUTPUT_DIR = "output"
FONT_PATH = r"C\:/Windows/Fonts/arialbd.ttf" # Bold for EN
TH_FONT_PATH = r"C\:/Windows/Fonts/tahomabd.ttf" # Bold for TH

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

# 10 High-impact Quotes (5 EN, 5 TH)
QUOTES = [
    {"text": "STOP WAITING FOR THE PERFECT MOMENT. TAKE THE MOMENT AND MAKE IT PERFECT.", "lang": "en", "voice": "en-US-ChristopherNeural"},
    {"text": "YOUR ONLY LIMIT IS YOUR MIND.", "lang": "en", "voice": "en-US-ChristopherNeural"},
    {"text": "DISCIPLINE IS THE BRIDGE BETWEEN GOALS AND ACCOMPLISHMENT.", "lang": "en", "voice": "en-US-ChristopherNeural"},
    {"text": "SOMETIMES LATER BECOMES NEVER. DO IT NOW.", "lang": "en", "voice": "en-US-ChristopherNeural"},
    {"text": "WORK HARD IN SILENCE, LET YOUR SUCCESS BE YOUR NOISE.", "lang": "en", "voice": "en-US-ChristopherNeural"},
    {"text": "อย่ารอให้พร้อม เพราะความพร้อมไม่มีอยู่จริง เริ่มตอนที่ไม่พร้อมนั่นแหละดีที่สุด", "lang": "th", "voice": "th-TH-PremwadeeNeural"},
    {"text": "วินัยคือสิ่งที่แยกคนสำเร็จออกจากคนช่างฝัน", "lang": "th", "voice": "th-TH-PremwadeeNeural"},
    {"text": "ความล้มเหลวที่น่ากลัวที่สุด คือการไม่กล้าแม้แต่จะเริ่มต้น", "lang": "th", "voice": "th-TH-PremwadeeNeural"},
    {"text": "เหนื่อยได้ พักได้ แต่ห้ามหยุดเดิน เพราะเป้าหมายไม่เคยวิ่งหนีเรา", "lang": "th", "voice": "th-TH-PremwadeeNeural"},
    {"text": "จงเป็นตัวเราในเวอร์ชันที่ดีที่สุด ไม่ใช่วิ่งตามเงาของคนอื่น", "lang": "th", "voice": "th-TH-PremwadeeNeural"}
]

async def generate_audio(text, voice, index):
    audio_path = os.path.join(OUTPUT_DIR, f"voice_{index}.mp3")
    if os.path.exists(audio_path): os.remove(audio_path)
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(audio_path)
    return audio_path

def get_word_timestamps(audio_path):
    print(f"AI Listening to {audio_path}...")
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio_path, word_timestamps=True)
    words_data = []
    for segment in segments:
        for word in segment.words:
            words_data.append({
                "word": word.word.strip(),
                "start": word.start,
                "end": word.end
            })
    return words_data

def render_pro_short(audio_path, words_data, index, lang):
    output_name = f"Short_{index}_{lang}.mp4"
    output_path = os.path.join(OUTPUT_DIR, output_name)
    total_duration = words_data[-1]["end"] + 1.2
    
    # Random cinematic background from Unsplash (Nature/Dark/Urban)
    bg_keywords = ["nature", "dark", "space", "city", "ocean"]
    bg_url = f"https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?q=80&w=1080&h=1920&auto=format&fit=crop&sig={random.randint(1,1000)}"
    bg_img_path = os.path.join(OUTPUT_DIR, f"bg_{index}.jpg")
    
    # Download unique background for each clip
    r = requests.get(bg_url)
    with open(bg_img_path, 'wb') as f: f.write(r.content)

    # Visual pipeline
    num_frames = int(total_duration * 25)
    vf = [f"scale=4000:-1,zoompan=z='min(zoom+0.0006,1.4)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={num_frames}:s=1080x1920"]

    font = TH_FONT_PATH if lang == "th" else FONT_PATH
    color = "yellow" if lang == "en" else "white"

    for item in words_data:
        word = item["word"].replace("'", "").upper() if lang == "en" else item["word"]
        start, end = item["start"], item["end"]
        vf.append(
            f"drawtext=text='{word}':fontcolor={color}:fontsize=140:fontfile='{font}':"
            f"x=(w-text_w)/2:y=(h-text_h)/2:shadowcolor=black@0.8:shadowx=8:shadowy=8:"
            f"enable='between(t,{start},{end})'"
        )

    cmd = [
        FFMPEG_PATH, "-y",
        "-loop", "1", "-t", str(total_duration), "-i", bg_img_path,
        "-i", audio_path,
        "-vf", ",".join(vf),
        "-c:v", "mpeg4", "-q:v", "5",
        "-c:a", "aac", "-shortest",
        output_path
    ]
    
    subprocess.run(cmd, capture_output=True)
    print(f"DONE: {output_name}")

async def run_batch():
    print(f"--- Starting Pro Batch Generation (10 Clips) ---")
    for i, item in enumerate(QUOTES):
        print(f"Processing Clip {i+1}/10...")
        try:
            audio_path = await generate_audio(item["text"], item["voice"], i)
            words_data = get_word_timestamps(audio_path)
            if words_data:
                render_pro_short(audio_path, words_data, i, item["lang"])
        except Exception as e:
            print(f"Error on Clip {i}: {str(e)}")

if __name__ == "__main__":
    asyncio.run(run_batch())
