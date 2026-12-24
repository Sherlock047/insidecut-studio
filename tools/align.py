#!/usr/bin/env python3
"""Word timing: faster-whisper if available, else energy/silence alignment of script to voice audio.
Better than proportional guessing: words are distributed only inside detected speech segments,
weighted by word length, with pauses respected."""
import json, subprocess, sys, re

def speech_segments(audio):
    r = subprocess.run(['ffmpeg','-i',audio,'-af','silencedetect=noise=-38dB:d=0.18','-f','null','-'],
                       capture_output=True, text=True)
    segs, start = [], 0.0
    for line in r.stderr.splitlines():
        m = re.search(r'silence_start: ([\d.]+)', line)
        if m and float(m.group(1)) > start: segs.append((start, float(m.group(1))))
        m = re.search(r'silence_end: ([\d.]+)', line)
        if m: start = float(m.group(1))
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio]))
    if dur > start: segs.append((start, dur))
    return [s for s in segs if s[1]-s[0] > 0.08], dur

def align(script_path, audio_path, out_path):
    script = json.load(open(script_path))
    words = []
    for line in script['lines']:
        ws = line['text'].split()
        for i in range(0, len(ws), 3):
            chunk = ' '.join(ws[i:i+3])
            for w in ws[i:i+3]: words.append({'word': w, 'chunk': chunk})
    try:
        import os
        if os.environ.get('NO_WHISPER'): raise RuntimeError('skipped')
        from faster_whisper import WhisperModel
        model = WhisperModel('small', device='cpu', compute_type='int8')
        segments, _ = model.transcribe(audio_path, word_timestamps=True)
        timed = [w for s in segments for w in (s.words or [])]
        if len(timed) >= len(words) * 0.7:
            for w, tw in zip(words, timed): w['start'], w['end'] = round(tw.start,3), round(tw.end,3)
            script['words'] = words; script['timing'] = 'faster-whisper word timestamps'
            json.dump(script, open(out_path,'w'), ensure_ascii=False, indent=1); return
    except Exception as e:
        print('whisper unavailable, energy alignment:', e, file=sys.stderr)
    segs, dur = speech_segments(audio_path)
    total_speech = sum(b-a for a,b in segs) or dur
    weights = [max(2, len(re.sub(r'\W','',w['word']))) for w in words]
    # map cumulative weighted position onto speech segments only
    def pos_to_time(frac):
        target = frac * total_speech; acc = 0
        for a,b in segs:
            if acc + (b-a) >= target: return a + (target-acc)
            acc += b-a
        return segs[-1][1] if segs else dur
    tw = sum(weights); acc = 0
    for w, wt in zip(words, weights):
        w['start'] = round(pos_to_time(acc/tw),3); acc += wt
        w['end'] = round(pos_to_time(acc/tw),3)
    script['words'] = words; script['duration'] = round(dur,2)
    script['timing'] = 'energy/silence segment alignment (install faster-whisper for exact)'
    json.dump(script, open(out_path,'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    align(sys.argv[1], sys.argv[2], sys.argv[3])
