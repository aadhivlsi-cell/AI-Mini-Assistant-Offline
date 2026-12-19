from __future__ import annotations
import json, os, re, signal, subprocess, sys, time
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from vosk import Model, KaldiRecognizer

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
MODEL = BASE / os.getenv("VOSK_MODEL_PATH", "models/vosk-model-small-en-us-0.15")
DEVICE = os.getenv("AUDIO_DEVICE", "default")
RATE = int(os.getenv("AUDIO_RATE", "16000"))
CHANNELS = int(os.getenv("AUDIO_CHANNELS", "2"))
FMT = os.getenv("AUDIO_FORMAT", "S32_LE")
BLOCK = float(os.getenv("AUDIO_BLOCK_SECONDS", "0.25"))
WAKE = os.getenv("WAKE_WORD_REQUIRED", "true").lower() == "true"
WAKE_WORD = os.getenv("WAKE_WORD", "assistant").lower()
TTS = os.getenv("TTS_COMMAND", "espeak-ng")
VOICE = os.getenv("TTS_VOICE", "en-us")
SPEED = os.getenv("TTS_SPEED", "155")
running = True

def speak(message):
    print("ASSISTANT:", message, flush=True)
    try:
        subprocess.run([TTS, "-v", VOICE, "-s", SPEED, message], check=False)
    except FileNotFoundError:
        print("Install espeak-ng for spoken output.", file=sys.stderr)

def norm(s):
    return re.sub(r"[^a-z0-9 .?+-]", " ", s.lower()).strip()

def local_answer(query):
    try:
        entries = json.loads((BASE / "assistant/knowledge.json").read_text())
    except Exception:
        return None
    words = set(norm(query).split())
    best, answer = 0.0, None
    for item in entries:
        keys = set(norm(item.get("question", "")).split())
        score = len(words & keys) / max(1, len(words | keys))
        if score > best:
            best, answer = score, item.get("answer")
    return answer if best >= 0.18 else None

def arithmetic(q):
    s = " " + norm(q) + " "
    for phrase, op in [(" multiplied by ","*"),(" divided by ","/"),(" times ","*"),(" plus ","+"),(" minus ","-"),(" over ","/")]:
        s = s.replace(phrase, op)
    s = s.replace("calculate ", "").replace("what is ", "").strip()
    if not re.fullmatch(r"[0-9 .()+*/-]+", s):
        return None
    try:
        # The accepted expression contains only digits and arithmetic operators.
        result = eval(s, {"__builtins__": {}}, {})
        return f"The answer is {result:g}." if isinstance(result, (int,float)) else None
    except Exception:
        return "I could not calculate that."

def respond(q):
    q = norm(q)
    if any(x in q for x in ["goodbye", "stop listening", "exit assistant"]):
        return "Goodbye. I am stopping now.", True
    if "help" in q or "what can you do" in q:
        return "I can tell the time and date, calculate simple expressions, report system status, and answer questions stored in my local knowledge file.", False
    if "time" in q:
        return "The time is " + datetime.now().strftime("%I:%M %p") + ".", False
    if "date" in q or "today" in q:
        return "Today is " + datetime.now().strftime("%A, %d %B %Y") + ".", False
    if any(x in q for x in ["hello", "hi assistant", "hey assistant"]):
        return "Hello! I am your offline mini assistant. How can I help?", False
    if "status" in q:
        try: up = subprocess.check_output(["uptime","-p"], text=True).strip()
        except Exception: up = "not available"
        return "The Raspberry Pi is running. Uptime is " + up + ".", False
    calc = arithmetic(q)
    if calc: return calc, False
    answer = local_answer(q)
    if answer: return answer, False
    return "I do not have that answer in my offline knowledge yet. Add it to assistant knowledge dot json.", False

def main():
    global running
    if not MODEL.exists():
        raise SystemExit(f"Speech model missing: {MODEL}. Run ./install.sh with internet access once.")
    print("Loading offline speech model...")
    model = Model(str(MODEL))
    rec = KaldiRecognizer(model, RATE)
    rec.SetWords(False)
    cmd = ["arecord","-q","-D",DEVICE,"-t","raw","-f",FMT,"-r",str(RATE),"-c",str(CHANNELS)]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
    speak("Offline assistant is ready. Say assistant followed by a command.")
    sample_bytes = {"S16_LE":2,"S24_3LE":3,"S32_LE":4}.get(FMT,4)
    chunk = max(4096, int(RATE * CHANNELS * sample_bytes * BLOCK))
    try:
        while running:
            data = proc.stdout.read(chunk)
            if not data:
                if proc.poll() is not None:
                    error = proc.stderr.read().decode(errors="ignore")
                    raise RuntimeError("Microphone capture stopped: " + error)
                time.sleep(.05); continue
            if rec.AcceptWaveform(data):
                heard = json.loads(rec.Result()).get("text","").strip()
                if not heard: continue
                print("HEARD:", heard, flush=True)
                if WAKE:
                    if WAKE_WORD not in heard.lower(): continue
                    heard = re.sub(r"\\b" + re.escape(WAKE_WORD) + r"\\b", "", heard, flags=re.I).strip()
                    if not heard:
                        speak("Yes?"); continue
                answer, stop = respond(heard)
                speak(answer)
                if stop: running = False
    finally:
        proc.terminate()
        try: proc.wait(timeout=2)
        except subprocess.TimeoutExpired: proc.kill()

def stop_handler(_sig, _frame):
    global running
    running = False

if __name__ == "__main__":
    signal.signal(signal.SIGINT, stop_handler)
    signal.signal(signal.SIGTERM, stop_handler)
    main()
