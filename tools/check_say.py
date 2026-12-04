"""Print how the voice will pronounce the risky words in an episode: acronyms, plurals of acronyms,
and words that are spelled the same but said two ways (live, read, lead, close, record...).
usage: python3 tools/check_say.py episodes/epNN_slug.json"""
import json, re, sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kokoro_onnx.tokenizer import Tokenizer
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_video.py")).read()
ns = {}; exec(src[src.index("SAY_FIX = ["):src.index("parts, scenes, t")], ns)
tok = Tokenizer()
HETERO = r"\b(live[sd]?|read|lead|close[sd]?|record[s]?|use[sd]?|wind[s]?|tear[s]?|minute|object|present|content|bass|row[s]?)\b"
for i, sc in enumerate(json.load(open(sys.argv[1]))["scenes"]):
    say = ns["tts_text"](sc.get("tts", sc["say"]))
    hits = set(re.findall(r"\b\w*[A-Z]{2,}\w*\b", sc["say"])) | set(m.group(0) for m in re.finditer(HETERO, say, re.I))
    if hits:
        print(f"scene {i}: {say}")
        for m in re.finditer(r"[^.?!,]*(" + "|".join(map(re.escape, hits)) + r")[^.?!,]*", say):
            print(f"   {m.group(0).strip()!r} -> {tok.phonemize(m.group(0), 'en-us')}")
