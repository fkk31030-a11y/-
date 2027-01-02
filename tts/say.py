"""venv/bin/python say.py "text" out.wav [--voice am_onyx | ar_JO-kareem-medium | en_US-ryan-medium] [--speed 0.9]
Arabic text uses Piper (kareem) by default, everything else Kokoro (am_onyx)."""
import argparse, os, re, wave
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')
p = argparse.ArgumentParser(); p.add_argument('text'); p.add_argument('out'); p.add_argument('--voice'); p.add_argument('--speed', type=float, default=1.0); a = p.parse_args()
voice = a.voice or ('ar_JO-kareem-medium' if re.search('[\u0600-\u06ff]', a.text) else 'am_onyx')
if os.path.exists(f'{M}/{voice}.onnx'):
    from piper_tts import PiperVoice, SynthesisConfig
    with wave.open(a.out, 'wb') as w: PiperVoice.load(f'{M}/{voice}.onnx').synthesize_wav(a.text, w, syn_config=SynthesisConfig(length_scale=1/a.speed))
else:
    import soundfile as sf
    from kokoro_onnx import Kokoro
    x, sr = Kokoro(f'{M}/kokoro-v1.0.int8.onnx', f'{M}/voices-v1.0.bin').create(a.text, voice=voice, speed=a.speed, lang='en-gb' if voice[0] == 'b' else 'en-us'); sf.write(a.out, x, sr)
print(voice, '->', a.out)
