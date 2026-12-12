#!/usr/bin/env python3
"""Write speaker_notes.json into the deck's speaker notes (stdlib only).

Usage: python3 apply_notes.py [deck.pptx] [notes.json]
Keys of the JSON are 1-based slide numbers in presentation order; each value
becomes the notes text (one paragraph per line). Keys starting with "_" are ignored.
build_deck.js runs this automatically after writing the deck.
"""
import json
import os
import re
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
deck = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "OnDevice_WalkingAssist_RubikPi3.pptx")
notes_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "speaker_notes.json")

with open(notes_path, encoding="utf-8") as f:
    notes = {int(k): v for k, v in json.load(f).items() if not k.startswith("_")}

HANGUL = re.compile(r"[가-힣]")


def paragraphs(text):
    if not text.strip():
        return '<a:p><a:endParaRPr lang="en-US" dirty="0"/></a:p>'
    out = []
    for line in text.split("\n"):
        if not line:
            out.append('<a:p><a:endParaRPr lang="en-US" dirty="0"/></a:p>')
            continue
        lang = "ko-KR" if HANGUL.search(line) else "en-US"
        bold = ' b="1"' if re.fullmatch(r"\[(EN|KO)[^\]]*\]", line) else ""
        out.append(f'<a:p><a:r><a:rPr lang="{lang}" altLang="en-US"{bold} dirty="0"/>'
                   f'<a:t>{escape(line)}</a:t></a:r></a:p>')
    return "".join(out)


with zipfile.ZipFile(deck) as z:
    names = z.namelist()
    data = {n: z.read(n) for n in names}
    infos = {n: z.getinfo(n) for n in names}

# slide order: presentation.xml sldIdLst -> rIds -> slide part names
pres = data["ppt/presentation.xml"].decode("utf-8")
rels = data["ppt/_rels/presentation.xml.rels"].decode("utf-8")
rid_target = dict(re.findall(r'Id="(rId\d+)"[^>]*?Target="([^"]+)"', rels))
rid_target.update({a: b for b, a in re.findall(r'Target="([^"]+)"[^>]*?Id="(rId\d+)"', rels)})
order = [os.path.basename(rid_target[r]) for r in re.findall(r'<p:sldId [^>]*r:id="(rId\d+)"', pres)]

# slide part -> notes slide part
slide_to_notes = {}
for n in names:
    m = re.fullmatch(r"ppt/notesSlides/_rels/(notesSlide\d+\.xml)\.rels", n)
    if m:
        t = re.search(r'Target="\.\./slides/(slide\d+\.xml)"', data[n].decode("utf-8"))
        if t:
            slide_to_notes[t.group(1)] = "ppt/notesSlides/" + m.group(1)

for num, text in sorted(notes.items()):
    if num > len(order):
        sys.exit(f"slide {num} in notes JSON but deck has only {len(order)} slides")
    part = slide_to_notes.get(order[num - 1])
    if not part:
        sys.exit(f"slide {num} ({order[num - 1]}) has no notes slide")
    xml = data[part].decode("utf-8")
    sp = next((m for m in re.finditer(r"<p:sp>.*?</p:sp>", xml, re.S) if 'type="body"' in m.group(0)), None)
    if not sp:
        sys.exit(f"slide {num}: no notes body placeholder in {part}")
    new_sp = re.sub(r"<p:txBody>.*?</p:txBody>",
                    lambda _: "<p:txBody><a:bodyPr/><a:lstStyle/>" + paragraphs(text) + "</p:txBody>",
                    sp.group(0), count=1, flags=re.S)
    data[part] = (xml[:sp.start()] + new_sp + xml[sp.end():]).encode("utf-8")

fd, tmp = tempfile.mkstemp(suffix=".pptx", dir=os.path.dirname(os.path.abspath(deck)))
os.close(fd)
with zipfile.ZipFile(tmp, "w") as out:
    for n in names:
        out.writestr(infos[n], data[n], compress_type=infos[n].compress_type)
os.replace(tmp, deck)
print(f"notes written for {len(notes)} slides -> {deck}")
