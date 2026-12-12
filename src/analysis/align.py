"""Time the released English lyric against the separated vocal with MMS."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch
import torchaudio

ROOT = Path(__file__).resolve().parents[2]


def main(work):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(work / "stems/vocals.wav"),
                                   "-ar", "16000", "-ac", "1", "-f", "f32le", "-"])
    voice = torch.from_numpy(np.frombuffer(raw, "<f4").copy())
    lyrics = (ROOT / "lyric/space.en.lrc").read_text(encoding="utf-8-sig")
    lines = [(60000*int(m)+round(float(s)*1000), text.strip()) for m,s,text in
             re.findall(r"(?m)^\[(\d+):([\d.]+)\](.+)$", lyrics)]
    torch.set_num_threads(6)
    bundle = torchaudio.pipelines.MMS_FA
    model = bundle.get_model(with_star=False).eval()
    vocab = bundle.get_dict(star=None)
    results = []
    with torch.inference_mode():
        for i, (mark, line) in enumerate(lines):
            start = mark/1000 - .55
            stop = lines[i+1][0]/1000 - .55 if i+1 < len(lines) else len(voice)/16000
            lo = round((start-.6)*16000)
            wav = voice[lo:round((stop+.60)*16000)]
            output, _ = model(wav[None])
            emissions = output[:,30:30+round((stop-start)*50)].contiguous()
            tokens = [[vocab[c] for c in word.lower().replace("’","'") if c in vocab] for word in line.split()]
            targets = torch.tensor([[v for word in tokens for v in word]], dtype=torch.int32)
            path, scores = torchaudio.functional.forced_align(emissions, targets, blank=0)
            units = torchaudio.functional.merge_tokens(path[0],scores[0].exp())
            ranges = []
            pos = 0
            for word in tokens:
                segment = units[pos:pos+len(word)]
                pos += len(word)
                ranges.append([round(start*1000+segment[0].start*20+12),
                               round(start*1000+segment[-1].end*20+12)])
            print(i,mark, ranges[0][0], ranges[-1][-1], round(np.mean([u.score for u in units]),2),flush=True)
            results.append(dict(lrc_ms=mark, text=line, spans_ms=ranges))
    (work/"alignment.json").write_text(json.dumps(results,ensure_ascii=False,indent=1),encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
