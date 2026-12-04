#!/usr/bin/env python3
"""summarize.py — 小示例：抽取式文本摘要

按词频给句子打分，挑出最能代表全文的几句。纯标准库，无需安装依赖。

用法：
    python3 summarize.py notes.txt            # 输出前 3 句摘要
    python3 summarize.py notes.txt -n 5       # 输出前 5 句
    cat notes.txt | python3 summarize.py      # 从标准输入读
"""

import argparse
import re
import sys
from collections import Counter

# 中英文常见停用词（很小一份，仅作示例）
STOPWORDS = set(
    "的了是在和与或但这那有没不也都就为对上中下个我们你们他们她它"
    "the a an and or but of to in on for with is are was were be been it this that"
    .split()
)


def split_sentences(text: str) -> list[str]:
    """按中英文句末标点切句，去掉过短的碎片。"""
    parts = re.split(r"(?<=[。！？.!?])\s*", text.strip())
    return [p.strip() for p in parts if len(p.strip()) > 8]


def score_sentences(sentences: list[str]) -> list[tuple[float, str]]:
    """词频打分：句子含有的高频实词越多，分越高，再除以长度防长句占优。"""
    words = re.findall(r"[\w\u4e00-\u9fff]+", " ".join(sentences).lower())
    freq = Counter(w for w in words if w not in STOPWORDS and len(w) > 1)
    scored = []
    for s in sentences:
        tokens = re.findall(r"[\w\u4e00-\u9fff]+", s.lower())
        score = sum(freq.get(t, 0) for t in tokens) / max(len(tokens), 1)
        scored.append((score, s))
    return scored


def summarize(text: str, n: int = 3) -> list[str]:
    """取分最高的 n 句，再按原文顺序排回，读起来不断章。"""
    sentences = split_sentences(text)
    if not sentences:
        return []
    scored = score_sentences(sentences)
    top = sorted(scored, key=lambda x: x[0], reverse=True)[:n]
    picked = {s for _, s in top}
    return [s for s in sentences if s in picked]


def main() -> int:
    parser = argparse.ArgumentParser(description="抽取式文本摘要小工具")
    parser.add_argument("file", nargs="?", help="要摘要的文本文件，缺省读标准输入")
    parser.add_argument("-n", type=int, default=3, help="摘要句数（默认 3）")
    args = parser.parse_args()

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    result = summarize(text, args.n)
    if not result:
        print("没有可摘要的内容。", file=sys.stderr)
        return 1
    print("\n".join(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
