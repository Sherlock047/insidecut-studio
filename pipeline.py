#!/usr/bin/env python3
"""InsideCut Studio pipeline: script -> Edge TTS voice -> word timing (Edge boundaries
or Whisper) -> Three.js/hyperframes render -> BGM/SFX mix -> 1080x1920 MP4 + metadata."""
import asyncio, json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "output")

VOICES = [
    # Local models (best quality, offline) — Kokoro 82M Hindi + Piper hi_IN
    {"id": "kokoro-hm_omega", "label": "Kokoro Hindi — Omega (Male, best)", "lang": "hi"},
    {"id": "kokoro-hf_alpha", "label": "Kokoro Hindi — Alpha (Female)", "lang": "hi"},
    {"id": "kokoro-hm_psi", "label": "Kokoro Hindi — Psi (Male)", "lang": "hi"},
    {"id": "kokoro-hf_beta", "label": "Kokoro Hindi — Beta (Female)", "lang": "hi"},
    {"id": "piper-pratham", "label": "Piper Hindi — Pratham (Male, fast)", "lang": "hi"},
    {"id": "piper-priyamvada", "label": "Piper Hindi — Priyamvada (Female, fast)", "lang": "hi"},
    # Edge TTS (online, free)
    # Hindi (high quality neural)
    {"id": "hi-IN-MadhurNeural", "label": "Hindi — Madhur (Male)", "lang": "hi"},
    {"id": "hi-IN-SwaraNeural", "label": "Hindi — Swara (Female)", "lang": "hi"},
    # Indian English
    {"id": "en-IN-PrabhatNeural", "label": "English IN — Prabhat (Male)", "lang": "en"},
    {"id": "en-IN-NeerjaNeural", "label": "English IN — Neerja (Female)", "lang": "en"},
    {"id": "en-IN-NeerjaExpressiveNeural", "label": "English IN — Neerja Expressive", "lang": "en"},
    # US / UK English
    {"id": "en-US-ChristopherNeural", "label": "English US — Christopher (Deep Male)", "lang": "en"},
    {"id": "en-US-AriaNeural", "label": "English US — Aria (Female)", "lang": "en"},
    {"id": "en-US-GuyNeural", "label": "English US — Guy (Male)", "lang": "en"},
    {"id": "en-GB-RyanNeural", "label": "English UK — Ryan (Male)", "lang": "en"},
    {"id": "en-GB-SoniaNeural", "label": "English UK — Sonia (Female)", "lang": "en"},
]
STYLES = [
    {"id": "3d-engine", "label": "3D — Jet Engine (Three.js)"},
    {"id": "3d-cooker", "label": "3D — Pressure Cooker (Three.js)"},
    {"id": "3d-rocket", "label": "3D — Rocket (Three.js)"},
    {"id": "2d-hyper", "label": "2D — Hyperframes Kinetic"},
]

import re
# Roman Hinglish -> Devanagari for Hindi TTS (word-count preserving)
MAP = {
"plane":"प्लेन","engine":"इंजन","me":"में","mein":"में","panchhi":"पंछी","panchi":"पंछी","ghus":"घुस","jaye":"जाए","toh":"तो","to":"तो","kya":"क्या","hoga":"होगा","hogi":"होगी","hai":"है","hain":"हैं","fan":"फैन","ek":"एक","second":"सेकंड","assi":"अस्सी","baar":"बार","ghoomta":"घूमता","ghoomti":"घूमती","chhoti":"छोटी","chidiya":"चिड़िया","bypass":"बायपास","se":"से","bahar":"बाहर","phenk":"फेंक","di":"दी","jaati":"जाती","jata":"जाता","lekin":"लेकिन","chaar":"चार","kilo":"किलो","ka":"का","ki":"की","ke":"के","hans":"हंस","titanium":"टाइटेनियम","blade":"ब्लेड","mod":"मोड़","sakta":"सकता","sakti":"सकती","kaam":"काम","udna":"उड़ना","nahi":"नहीं","surakshit":"सुरक्षित","band":"बंद","hona":"होना","phir":"फिर","bhi":"भी","ud":"उड़","ya":"या","dono":"दोनों","aur":"और","ye":"ये","yeh":"यह","woh":"वो","wo":"वो","jab":"जब","tab":"तब","agar":"अगर","kyun":"क्यों","kyunki":"क्योंकि","kaise":"कैसे","kab":"कब","kahan":"कहाँ","kaun":"कौन","kitna":"कितना","kitni":"कितनी","bahut":"बहुत","bohut":"बहुत","zyada":"ज़्यादा","kam":"कम","sab":"सब","sabse":"सबसे","andar":"अंदर","upar":"ऊपर","neeche":"नीचे","paani":"पानी","pani":"पानी","aag":"आग","hawa":"हवा","shareer":"शरीर","dimaag":"दिमाग","dimag":"दिमाग","dil":"दिल","khoon":"खून","saans":"साँस","rokne":"रोकने","par":"पर","tumhare":"तुम्हारे","tum":"तुम","aap":"आप","hum":"हम","mera":"मेरा","tera":"तेरा","uski":"उसकी","iska":"इसका","usko":"उसको","isko":"इसको","hota":"होता","hoti":"होती","hote":"होते","gaya":"गया","gayi":"गई","raha":"रहा","rahi":"रही","kar":"कर","karo":"करो","karna":"करना","karta":"करता","karti":"करती","dekho":"देखो","socho":"सोचो","samjho":"समझो","sunno":"सुनो","suno":"सुनो","batao":"बताओ","matlab":"मतलब","asal":"असल","sach":"सच","jhooth":"झूठ","khatra":"ख़तरा","khatarnak":"ख़तरनाक","maut":"मौत","zinda":"ज़िंदा","bach":"बच","bacha":"बचा","bachao":"बचाओ","gaya":"गया","phat":"फट","phatna":"फटना","dhamaka":"धमाका","cooker":"कुकर","rocket":"रॉकेट","lift":"लिफ्ट","gir":"गिर","gire":"गिरे","speed":"स्पीड","pressure":"प्रेशर","temperature":"टेम्परेचर","degree":"डिग्री","meter":"मीटर","kilometer":"किलोमीटर","ghanta":"घंटा","ghante":"घंटे","minute":"मिनट","din":"दिन","raat":"रात","saal":"साल","log":"लोग","aadmi":"आदमी","insaan":"इंसान","duniya":"दुनिया","dharti":"धरती","zameen":"ज़मीन","aasmaan":"आसमान","suraj":"सूरज","chaand":"चाँद","taara":"तारा","bijli":"बिजली","current":"करंट","voltage":"वोल्टेज","power":"पावर","energy":"एनर्जी","force":"फोर्स","weight":"वज़न","wazan":"वज़न","bhaari":"भारी","halka":"हल्का","tez":"तेज़","dheere":"धीरे","ruk":"रुक","rukna":"रुकना","chal":"चल","chalta":"चलता","ghum":"घूम","ghoom":"घूम","toot":"टूट","tootna":"टूटना","jal":"जल","jalna":"जलना","garam":"गरम","thanda":"ठंडा","barf":"बर्फ़","bhaap":"भाप","dhuaan":"धुआँ","awaaz":"आवाज़","shor":"शोर","chup":"चुप","neend":"नींद","sota":"सोता","jaag":"जाग","sapna":"सपना","comment":"कमेंट","subscribe":"सब्सक्राइब","video":"वीडियो","channel":"चैनल","shorts":"शॉर्ट्स","view":"व्यू","views":"व्यूज़","like":"लाइक","share":"शेयर","safe":"सेफ़","landing":"लैंडिंग","pilot":"पायलट","passenger":"पैसेंजर","airport":"एयरपोर्ट","runway":"रनवे","takeoff":"टेकऑफ़","crash":"क्रैश","accident":"एक्सीडेंट","test":"टेस्ट","machine":"मशीन","motor":"मोटर","gear":"गियर","tyre":"टायर","truck":"ट्रक","train":"ट्रेन","car":"कार","bike":"बाइक","phone":"फोन","battery":"बैटरी","charge":"चार्ज","blast":"ब्लास्ट","explode":"एक्सप्लोड","nuclear":"न्यूक्लियर","bomb":"बम","gas":"गैस","petrol":"पेट्रोल","diesel":"डीज़ल","oil":"ऑयल","fuel":"फ्यूल","oxygen":"ऑक्सीजन","carbon":"कार्बन","brain":"ब्रेन","heart":"हार्ट","blood":"ब्लड","body":"बॉडी","cell":"सेल","virus":"वायरस","bacteria":"बैक्टीरिया","doctor":"डॉक्टर","hospital":"हॉस्पिटल","operation":"ऑपरेशन","surgery":"सर्जरी","first":"पहला","pehla":"पहला","dusra":"दूसरा","teesra":"तीसरा","aakhri":"आख़िरी","shuru":"शुरू","khatam":"ख़त्म","baad":"बाद","pehle":"पहले","abhi":"अभी","kal":"कल","aaj":"आज","hamesha":"हमेशा","kabhi":"कभी","har":"हर","koi":"कोई","kuch":"कुछ","sirf":"सिर्फ़","bas":"बस","hi":"ही","na":"ना","mat":"मत","wala":"वाला","wali":"वाली","wale":"वाले","jaisa":"जैसा","jaisi":"जैसी","itna":"इतना","itni":"इतनी","utna":"उतना","aisa":"ऐसा","aisi":"ऐसी","waisa":"वैसा","dusri":"दूसरी","bada":"बड़ा","badi":"बड़ी","chhota":"छोटा","lamba":"लंबा","gehra":"गहरा","unchi":"ऊँची","uncha":"ऊँचा","neeche":"नीचे","saamne":"सामने","peeche":"पीछे","paas":"पास","door":"दूर","beech":"बीच","side":"साइड","left":"लेफ्ट","right":"राइट","point":"पॉइंट","percent":"परसेंट","pratishat":"प्रतिशत","hazaar":"हज़ार","lakh":"लाख","crore":"करोड़","arab":"अरब","das":"दस","bees":"बीस","tees":"तीस","chaalis":"चालीस","pachaas":"पचास","saath":"साठ","sattar":"सत्तर","nabbe":"नब्बे","sau":"सौ","do":"दो","teen":"तीन","paanch":"पाँच","chhe":"छह","saat":"सात","aath":"आठ","nau":"नौ",
}
NUM = {"0":"शून्य","1":"एक","2":"दो","3":"तीन","4":"चार","5":"पाँच","6":"छह","7":"सात","8":"आठ","9":"नौ","10":"दस","100":"सौ","1000":"हज़ार","5000":"पाँच हज़ार"}
def to_devanagari(text):
    out=[]
    for tok in text.split():
        m=re.match(r'^([^A-Za-z0-9]*)([A-Za-z0-9]+)([^A-Za-z0-9]*)$',tok)
        if not m: out.append(tok); continue
        pre,core,post=m.groups(); low=core.lower()
        if core in NUM: rep=NUM[core]
        elif low in MAP: rep=MAP[low]
        elif re.fullmatch(r'[0-9,]+',core): rep=core.replace(',','')
        else: rep=core
        out.append(pre+rep+post)
    return " ".join(out)

def run(cmd, log=print):
    log("$ " + " ".join(str(c) for c in cmd[:6]) + " ...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd[0]}\n{r.stderr[-1500:]}")
    return r

def duration_of(path):
    return float(subprocess.check_output(
        ["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path]))

async def _tts(text, voice, rate, pitch, out_mp3):
    import edge_tts
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    connector = None
    if os.environ.get("SSL_CERT_FILE"):  # corporate/VM proxy CA
        import ssl, aiohttp, edge_tts.communicate as _c
        ctx = ssl.create_default_context(cafile=os.environ["SSL_CERT_FILE"])
        _c.SSL_CTX = ctx
        connector = aiohttp.TCPConnector(ssl=ctx)
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, proxy=proxy,
                                connector=connector, boundary="WordBoundary")
    words = []
    with open(out_mp3, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({"word": chunk["text"],
                              "start": round(chunk["offset"]/1e7, 3),
                              "end": round((chunk["offset"]+chunk["duration"])/1e7, 3)})
    return words

def make_chunks(words, script_words):
    """Attach 3-word caption chunks (script spelling) to timed words."""
    chunks = []
    for i in range(0, len(script_words), 3):
        chunks += [" ".join(script_words[i:i+3])] * len(script_words[i:i+3])
    for i, w in enumerate(words):
        w["chunk"] = chunks[i] if i < len(chunks) else w["word"]
        if i < len(script_words):
            w["word"] = script_words[i]
    return words

def whisper_words(audio, log=print, model_name="small", language=None):
    from faster_whisper import WhisperModel
    log(f"Whisper ({model_name}, CPU int8) word-by-word timing...")
    try:
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
    except Exception as e:
        log(f"Whisper {model_name} unavailable ({e}); tiny fallback")
        model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segs, info = model.transcribe(audio, word_timestamps=True, language=language,
                                  vad_filter=True)
    log(f"Whisper language: {getattr(info,'language','?')}")
    return [{"word": w.word.strip(), "start": round(w.start,3), "end": round(w.end,3)}
            for s in segs for w in (s.words or [])]

def synth_bgm_mix(voice_mp3, dur, out_mp3, log=print):
    """Synthesized dark pad BGM + whoosh/thud SFX, ducked under voice, loudnorm -14 LUFS."""
    log("Mixing BGM + SFX (ducked under voice)...")
    # pad: A minor chord sines + slow tremolo; whoosh at 0.3s, thud at 55%, chime at 88%
    fc = (
        "[1:a][2:a][3:a]amix=inputs=3:duration=first,volume=0.16,lowpass=f=900,atrim=0:{d}[pad];"
        "[4:a]volume=0.5,adelay=300|300[whoosh];"
        "[5:a]volume=0.9,adelay={thud}|{thud}[thud];"
        "[6:a]volume=0.35,adelay={chime}|{chime}[chime];"
        "[pad][whoosh][thud][chime]amix=inputs=4:duration=first:dropout_transition=0[bed];"
        "[bed][0:a]sidechaincompress=threshold=0.02:ratio=8:attack=5:release=250[ducked];"
        "[0:a][ducked]amix=inputs=2:duration=first:dropout_transition=0,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[out]"
    ).format(d=dur, thud=int(dur*550), chime=int(dur*880))
    run(["ffmpeg","-y","-i",voice_mp3,
         "-f","lavfi","-i",f"sine=frequency=110:duration={dur}",
         "-f","lavfi","-i",f"sine=frequency=164.81:duration={dur}",
         "-f","lavfi","-i",f"sine=frequency=220:duration={dur}",
         "-f","lavfi","-i","anoisesrc=d=0.7:c=pink:a=0.6,bandpass=f=1200:w=800,afade=t=in:d=0.25,afade=t=out:st=0.4:d=0.3",
         "-f","lavfi","-i","sine=frequency=55:duration=0.6,afade=t=out:st=0.05:d=0.55",
         "-f","lavfi","-i","sine=frequency=1318:duration=0.8,afade=t=out:st=0.1:d=0.7",
         "-filter_complex",fc,"-map","[out]","-c:a","libmp3lame","-b:a","192k",out_mp3], log)

def metadata(topic, headline):
    t = topic.strip() or "What Happens Inside?"
    title = t if len(t) <= 40 else t[:37].rsplit(" ",1)[0] + "..."
    tags = ["shorts","insidecut","simulation","science","3danimation","facts"]
    for w in re.findall(r"[A-Za-z]{4,}", t.lower()):
        if w not in tags and len(tags) < 10:
            tags.append(w)
    desc = (f"{t}\n\nCut open in 3D — real numbers, x-ray views, and the twist nobody tells you. "
            f"New simulation daily on InsideCut.\n\n" + " ".join("#"+x for x in tags))
    return {"title": title, "description": desc, "hashtags": ["#"+x for x in tags],
            "pinned_comment": "EK ya DONO? Comment your answer below."}


def local_tts(text, voice, out_mp3, log=print):
    """Kokoro/Piper offline TTS. Synth per-sentence for caption timing.
    Returns word timings (proportional within sentence)."""
    import wave as _wave
    sentences = [s.strip() for s in re.split(r'(?<=[.?!])\s+', text) if s.strip()]
    wav_path = out_mp3.replace(".mp3", ".wav")
    seg_files, words, t = [], [], 0.0
    if voice.startswith("kokoro-"):
        from kokoro_onnx import Kokoro
        import soundfile as sf
        k = Kokoro(os.path.join(ROOT,"models","kokoro-v1.0.onnx"),
                   os.path.join(ROOT,"models","voices-v1.0.bin"))
        for i, sent in enumerate(sentences):
            samples, sr = k.create(sent, voice=voice[7:], speed=1.05, lang="hi")
            f = f"{wav_path}.seg{i}.wav"; sf.write(f, samples, sr); seg_files.append(f)
    else:  # piper
        from piper import PiperVoice
        model = os.path.join(ROOT, "models", f"hi_IN-{voice[6:]}-medium.onnx")
        v = PiperVoice.load(model)
        for i, sent in enumerate(sentences):
            f = f"{wav_path}.seg{i}.wav"
            with _wave.open(f, "wb") as wf:
                v.synthesize_wav(sent, wf)
            seg_files.append(f)
    # concat with 0.18s gaps, build word timings
    inputs, filt = [], []
    for i, f in enumerate(seg_files):
        inputs += ["-i", f]
        d = duration_of(f)
        sw = sentences[i].split()
        total_chars = sum(len(w) for w in sw) or 1
        ct = t
        for w in sw:
            wd = d * len(w) / total_chars
            words.append({"word": w, "start": round(ct,3), "end": round(ct+wd,3)})
            ct += wd
        t += d + 0.18
    concat = "".join(f"[{i}:a]aresample=44100,apad=pad_dur=0.18[a{i}];" for i in range(len(seg_files)))
    concat += "".join(f"[a{i}]" for i in range(len(seg_files))) + f"concat=n={len(seg_files)}:v=0:a=1[out]"
    run(["ffmpeg","-y",*inputs,"-filter_complex",concat,"-map","[out]",
         "-c:a","libmp3lame","-b:a","192k",out_mp3], log)
    for f in seg_files: os.remove(f)
    return words


def uploaded_voice(job, base, script_words, log=print):
    """FREE: user ki apni recorded awaaz. Normalize -> Whisper word timing ->
    script spelling se align (count close ho toh) -> captions ready."""
    src = job.get("voice_file") or ""
    if not src or not os.path.exists(src):
        raise ValueError("Voice file not found. Upload or record your voice first.")
    voice_mp3 = base + "-voice.mp3"
    try:
        src_dur = duration_of(src)
    except Exception:
        raise ValueError("That audio file could not be read. Try MP3, WAV, M4A or WebM.")
    if src_dur < 2:
        raise ValueError("That recording is too short. Please record at least 2 seconds.")
    if src_dur > 180:
        raise ValueError("That recording is over 3 minutes. Keep it short for a Short.")
    log(f"Your voice: cleaning {os.path.basename(src)} ({src_dur:.1f}s)...")
    # shuru/aakhir ki khaali khamoshi kaato, awaaz normalize karo
    run(["ffmpeg","-y","-i",src,"-af",
         "aresample=44100,highpass=f=70,"
         "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,"
         "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,"
         "loudnorm=I=-16:TP=-1.5",
         "-c:a","libmp3lame","-b:a","192k",voice_mp3], log)
    words, timing = [], "whisper word timestamps (uploaded voice)"
    try:
        words = whisper_words(voice_mp3, log,
                              model_name=job.get("whisper_model","small"),
                              language=job.get("voice_lang") or None)
    except Exception as e:
        log(f"Whisper fail ({e}); energy alignment fallback")
    if len(words) < 3:
        lines=[l.strip() for l in job["script"].splitlines() if l.strip()]
        json.dump({"lines":[{"text":l} for l in lines]}, open(base+"-script.json","w"), ensure_ascii=False)
        run([sys.executable, os.path.join(ROOT,"tools","align.py"),
             base+"-script.json", voice_mp3, base+"-timed.json"], log)
        words = json.load(open(base+"-timed.json"))["words"]
        timing = "energy alignment (uploaded voice)"
        return voice_mp3, make_chunks(words, script_words), timing
    # Script spelling prefer karo jab word count kareeb ho (Whisper Hinglish
    # spelling bigaad sakta hai); timing hamesha Whisper ki asli awaaz se.
    if script_words and abs(len(words)-len(script_words)) <= max(3, len(script_words)*0.25):
        if len(words) != len(script_words):
            # proportional resample timings onto script words
            dur = words[-1]["end"]; n=len(script_words)
            words=[{"word":script_words[i],"start":round(dur*i/n,3),
                    "end":round(dur*(i+1)/n,3)} for i in range(n)]
            timing += " + script alignment"
        else:
            for w, sw in zip(words, script_words): w["word"]=sw
            timing += " + script spelling"
    else:
        script_words = [w["word"] for w in words]
        timing += " (Whisper transcript captions)"
    return voice_mp3, make_chunks(words, script_words), timing

def generate(job, log=print):
    os.makedirs(OUT, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    slug = re.sub(r"[^a-z0-9]+","-", (job.get("topic") or "short").lower()).strip("-")[:40] or "short"
    base = os.path.join(OUT, f"{slug}-{stamp}")
    lines = [l.strip() for l in job["script"].splitlines() if l.strip()]
    if not lines:
        raise ValueError("Script is empty")
    text = " ".join(lines)
    script_words = text.split()

    if job.get("voice_mode") == "upload":
        voice_mp3, words, timing = uploaded_voice(job, base, script_words, log)
        dur = duration_of(voice_mp3) + 0.4
        log(f"Your voice ready: {dur:.1f}s, {len(words)} words timed ({timing})")
        return _finish(job, base, lines, words, timing, voice_mp3, dur, log)
    log(f"Voiceover: {job['voice']}...")
    voice_mp3 = base + "-voice.mp3"
    # Hindi neural voices mispronounce Roman Hinglish badly -> speak Devanagari,
    # captions keep Roman script spelling. Word count preserved by converter.
    is_hindi = job["voice"].startswith(("hi-","kokoro-","piper-"))
    speak_text = to_devanagari(text) if is_hindi else text
    if speak_text != text: log("Hindi voice: script converted to Devanagari for pronunciation")
    if job["voice"].startswith(("kokoro-","piper-")):
        words = local_tts(speak_text, job["voice"], voice_mp3, log)
    else:
        words = asyncio.run(_tts(speak_text, job["voice"], job.get("rate","+6%"), job.get("pitch","-2Hz"), voice_mp3))
    timing = "edge-tts word boundaries"
    if job.get("whisper"):
        try:
            ww = whisper_words(voice_mp3, log)
            if len(ww) >= len(script_words) * 0.7:
                words, timing = ww, "faster-whisper tiny word timestamps"
        except Exception as e:
            log(f"Whisper unavailable ({e}); keeping Edge timing")
    if len(words) < len(script_words) * 0.5:  # fallback: energy alignment tool
        log("Word boundaries missing; energy alignment fallback...")
        tmp = {"lines":[{"text":l} for l in lines]}
        json.dump(tmp, open(base+"-script.json","w"), ensure_ascii=False)
        run([sys.executable, os.path.join(ROOT,"tools","align.py"),
             base+"-script.json", voice_mp3, base+"-timed.json"], log)
        words = json.load(open(base+"-timed.json"))["words"]; timing = "energy alignment"
    else:
        words = make_chunks(words[:len(script_words)] if len(words)>=len(script_words) else words, script_words)
    dur = duration_of(voice_mp3) + 0.4
    log(f"Voice done: {dur:.1f}s, {len(words)} words timed ({timing})")

    return _finish(job, base, lines, words, timing, voice_mp3, dur, log)

def _finish(job, base, lines, words, timing, voice_mp3, dur, log=print):
    mix_mp3 = base + "-mix.mp3"
    if job.get("bgm", True):
        synth_bgm_mix(voice_mp3, dur, mix_mp3, log)
    else:
        run(["ffmpeg","-y","-i",voice_mp3,"-af","loudnorm=I=-14:TP=-1.5","-c:a","libmp3lame",mix_mp3], log)

    hud = []
    for h in job.get("hud", []):
        if isinstance(h, dict) and "at" in h:
            hud.append(h)
    timed = {"duration": round(dur,2), "headline": job.get("headline","WHAT HAPPENS\nINSIDE?"),
             "style": job.get("style","3d-engine"),
             "lines": [{"text":l} for l in lines], "words": words, "hud": hud,
             "watermark": True}  # open-source edition always carries the watermark
    json.dump(timed, open(base+"-timed.json","w"), ensure_ascii=False, indent=1)

    out_mp4 = base + ".mp4"
    fps = int(job.get("fps", 24)); width = int(job.get("width", 1080))
    log(f"Rendering {job.get('style')} at {width}x{width*16//9} {fps}fps (headless Chrome)...")
    node = "node"
    r = subprocess.run([node, os.path.join(ROOT,"tools","render.mjs"),
                        base+"-timed.json", out_mp4, str(fps), mix_mp3, str(width)],
                       capture_output=True, text=True, cwd=ROOT)
    for line in (r.stdout or "").splitlines()[-3:]:
        log(line)
    if r.returncode != 0 or not os.path.exists(out_mp4):
        raise RuntimeError("Render failed:\n" + (r.stderr or "")[-1500:])
    meta = metadata(job.get("topic",""), job.get("headline",""))
    json.dump(meta, open(base+"-metadata.json","w"), ensure_ascii=False, indent=1)
    log(f"Done: {os.path.basename(out_mp4)} ({os.path.getsize(out_mp4)//1024} KB)")
    return {"video": os.path.basename(out_mp4), "duration": round(dur,1),
            "timing": timing, "metadata": meta,
            "size_kb": os.path.getsize(out_mp4)//1024}

if __name__ == "__main__":
    job = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {
        "topic": "Inside a Bird-Hit Jet Engine",
        "headline": "ENGINE ME\nPANCHHI?",
        "style": "3d-engine", "voice": "hi-IN-MadhurNeural", "bgm": True,
        "script": "Plane ke engine me panchhi ghus jaye toh kya hoga?\n"
                  "Fan ek second me assi baar ghoomta hai.\n"
                  "Chhoti chidiya bypass se bahar phenk di jaati hai.\n"
                  "Lekin chaar kilo ka hans titanium blade mod sakta hai.\n"
                  "Engine ka kaam udna nahi, surakshit band hona hai.\n"
                  "Ek engine band, phir bhi plane ud sakta hai. EK ya DONO?",
        "hud": [{"at":0.3,"value":"5000","unit":"RPM FAN"},
                {"at":0.55,"value":"4 KG","unit":"HANS KA WAZAN","color":"#ff5a4d"},
                {"at":0.82,"label":"ONE ENGINE = SAFE LANDING","accent":"#57ff9a"}]}
    print(json.dumps(generate(job), ensure_ascii=False, indent=1))
