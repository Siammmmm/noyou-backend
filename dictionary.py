import urllib.request
import gzip
import io
import re

DICTIONARY = {}

TONE_TO_NUMBER = {
    'ā': ('a','1'), 'á': ('a','2'), 'ǎ': ('a','3'), 'à': ('a','4'),
    'ē': ('e','1'), 'é': ('e','2'), 'ě': ('e','3'), 'è': ('e','4'),
    'ī': ('i','1'), 'í': ('i','2'), 'ǐ': ('i','3'), 'ì': ('i','4'),
    'ō': ('o','1'), 'ó': ('o','2'), 'ǒ': ('o','3'), 'ò': ('o','4'),
    'ū': ('u','1'), 'ú': ('u','2'), 'ǔ': ('u','3'), 'ù': ('u','4'),
    'ǖ': ('v','1'), 'ǘ': ('v','2'), 'ǚ': ('v','3'), 'ǜ': ('v','4'),
}

def has_tone_marks(pinyin):
    return any(c in TONE_TO_NUMBER for c in pinyin)

def syllable_to_numbered(syllable):
    syllable = syllable.lower()
    tone_number = '5'
    result = syllable
    for mark, (plain, num) in TONE_TO_NUMBER.items():
        if mark in syllable:
            result = syllable.replace(mark, plain)
            tone_number = num
            break
    return result + tone_number

def pinyin_to_numbered(pinyin):
    syllables = pinyin.strip().lower().split()
    return ' '.join(syllable_to_numbered(s) for s in syllables)

def load_dictionary():
    global DICTIONARY
    print("📥 Downloading CC-CEDICT dictionary...")
    url = "https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz"
    try:
        with urllib.request.urlopen(url) as response:
            compressed = response.read()
        with gzip.open(io.BytesIO(compressed), 'rt', encoding='utf-8') as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if line.startswith('#') or not line:
                continue
            match = re.match(r'(\S+)\s+(\S+)\s+\[([^\]]+)\]\s+/(.+)/', line)
            if match:
                simplified = match.group(2)
                pinyin_numbered = match.group(3).lower()
                meaning = match.group(4).split('/')[0]
                if pinyin_numbered not in DICTIONARY:
                    DICTIONARY[pinyin_numbered] = []
                DICTIONARY[pinyin_numbered].append({
                    'hanzi': simplified,
                    'meaning': meaning
                })
        print(f"✅ Dictionary loaded! {len(DICTIONARY)} entries ready.")
    except Exception as e:
        print(f"❌ Error: {e}")

def lookup_pinyin(pinyin_marked):
    numbered = pinyin_to_numbered(pinyin_marked)
    return DICTIONARY.get(numbered, [])