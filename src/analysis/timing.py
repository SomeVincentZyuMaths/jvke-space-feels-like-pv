"""Refine MMS timing on the sung refrains, extend held vowels and align translated phrases."""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
# Phrase lengths in English tokens, followed by the corresponding Chinese segment.
PHRASES = {
    0: [(1,"我"), (1,"只是"), (1,"需要"), (1,"些")],
    2: [(1,"我"), (1,"只是"), (1,"需要"), (1,"些"), (1,"空间")],
    9: [(4,"向上攀升"), (5,"如今身处高空")],
    10: [(2,"俯瞰地面"), (2,"整座城市"), (2,"喧嚣至极")],
    11: [(1,"如今"), (3,"我却"), (2,"只能耳闻"), (2,"你一人")],
    12: [(2,"如今"), (2,"他们议论纷纷"), (2,"而我"), (2,"无法听见"), (2,"一丝声响")],
    13: [(2,"现在"), (1,"我"), (1,"刚刚登上"), (2,"B榜")],
    14: [(2,"流行男孩"), (3,"掌握"), (3,"写个技巧")],
    15: [(2,"向下兼容"), (1,"不"), (1,"他们"), (2,"无法令"), (2,"我俯首称臣")],
    16: [(4,"我与上帝交谈"), (2,"如今"), (3,"祂告诉我："), (2,"“孩子去"), (3,"让我骄傲吧”")],
    17: [(1,"所以"), (2,"如今我无法"), (2,"慢下来"), (1,"不"), (2,"我不会"), (2,"下降")],
    18: [(3,"大脑"), (3,"置身九霄云外"), (2,"感觉")],
    28: [(1,"空间"), (2,"就像"), (4,"在豪车里兜风")],
    29: [(5,"我会如同"), (1,"NASA"), (2,"翱翔天际"), (4,"哪怕我只是在舞台漫步")],
    30: [(4,"脑中正患幽闭恐惧症"), (2,"希望"), (3,"你未曾看出"), (4,"我脸上的恐惧")],
    31: [(2,"将一切"), (3,"放置身外"), (3,"可内部的我"), (3,"即将分崩离析")],
    32: [(3,"我需要空间"), (4,"但我也需要爱"), (1,"回忆往昔"), (2,"但我患有失忆")],
    33: [(3,"老天让我"), (3,"挺过四季"), (3,"可我并未"), (3,"了解缘由")],
    34: [(3,"如今我"), (3,"正朝着"), (1,"恒星"), (2,"以及火星射击")],
    35: [(1,"因为"), (1,"我"), (1,"只是"), (1,"需要"), (1,"一些")],
    45: [(1,"我"), (1,"只是"), (1,"需要"), (1,"些-")],
}

# Keep rapid syllables in musical order where the consonant detector bunched words.
PICKUPS = {
    9: [100,320,890,1100,1310,1430,1550,1730,1900],
    10: [100,300,510,705,905,1110],
    11: [75,205,320,492,700,940,1280,1450],
    12: [95,290,870,1090,1310,1430,1550,1680,1830,1950],
    16: [65,290,590,790,1040,1240,1430,1610,1840,2040,2250,2440,2680,2850],
    17: [90,215,350,590,820,1650,1830,1970,2140,2300],
    18: [20,140,290,435,550,690,1020,1200],
    29: [25,355,565,705,855,1030,1780,1960,2090,2360,2510,2690],
    30: [90,720,870,1040,1280,1620,1750,1870,2060,2270,2380,2500,2650],
    32: [50,210,410,650,840,995,1340,1780,2300,2470],
    33: [20,290,435,605,880,1150,1680,1840,1990,2190,2350,2500],
    34: [20,740,950,1120,1570,1720,1890,2440,2690],
    35: [20,340,620,1050,1420],
}


def main(work):
    rows = json.loads((work/"alignment.json").read_text(encoding="utf8"))
    zh = (ROOT/"lyric/space.zh.lrc").read_text(encoding="utf-8-sig")
    translations = {int(m)*60000+round(1000*float(s)):text.strip()
                    for m,s,text in re.findall(r"(?m)^\[(\d+):([\d.]+)\](.+)$",zh)}
    mapping = {}
    for i,row in enumerate(rows):
        mark = row["lrc_ms"]
        tokens = row["text"].split()
        spans = row["spans_ms"]
        onsets = [a for a,b in spans]
        if i in PICKUPS:
            onsets = [mark+d for d in PICKUPS[i]]
        elif tokens[:3] == ["I","just","need"] and i != 43:
            onsets = [mark+d for d in [170,515,932,1335,1725][:len(tokens)]]
        elif len(tokens) == 1:
            onsets = [mark+95]
        assert len(onsets)==len(tokens)
        for j in range(1,len(onsets)):
            onsets[j] = max(onsets[j], onsets[j-1]+100)
        stop = rows[i+1]["lrc_ms"] if i+1<len(rows) else 182780
        tail = 3700 if i in (43,44) else 1410 if tokens[-1].lower()=="space" else 530
        end = min(stop, max(spans[-1][1], onsets[-1]+tail))
        assert end>onsets[-1], i
        row["spans_ms"] = list(zip(onsets, onsets[1:]+[end]))
        phrase = PHRASES.get(i, PHRASES.get(0 if len(tokens)==4 else 2))
        text = ''.join(translations[mark].split())
        if len(tokens)==1:
            phrase = [(1,text)]
        assert ''.join(part for size,part in phrase)==text,(i,text)
        groups = []
        start = 0
        for j,(size,part) in enumerate(phrase):
            groups.append([' '.join(tokens[start:start+size]),j+1])
            start += size
        assert start == len(tokens)
        mapping['|'.join(part for _,part in phrase)] = groups
    for name,data in [("word_times",rows),("zh_phrases",mapping)]:
        (ROOT/"lyric"/(name+".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
