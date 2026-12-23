import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def lyric_lines():
    result = []
    for match in re.finditer(r"\[(\d+):([\d.]+)\](.*)", (ROOT / "lyric.txt").read_text(encoding="utf-8-sig")):
        minute, second, text = match.groups()
        cue = int(minute) * 60 + float(second)
        if cue > 8:
            result.append((cue, text.strip()))
    return result


def whisper_words():
    result = []
    for raw in (ROOT / ".work/music/word-align.json").read_text(encoding="utf-8").splitlines():
        if not raw.strip():
            continue
        row = json.loads(raw)
        words = WORD.findall(row["text"])
        if not words:
            continue
        start, end = row["start"] / 1000, row["end"] / 1000
        widths = [max(1, len(word)) for word in words]
        total = sum(widths)
        cursor = start
        for index, (word, width) in enumerate(zip(words, widths)):
            stop = end if index == len(words) - 1 else start + (end - start) * width / total
            result.append({"word": word, "start": cursor, "end": stop})
            cursor = stop
    return result


def normalized(word):
    return re.sub(r"[^a-z]", "", word.lower())


def similarity(left, right):
    left, right = normalized(left), normalized(right)
    if left == right:
        return 1.0
    if not left or not right:
        return 0.0
    previous = list(range(len(right) + 1))
    for i, char_left in enumerate(left, 1):
        current = [i]
        for j, char_right in enumerate(right, 1):
            current.append(min(
                current[-1] + 1,
                previous[j] + 1,
                previous[j - 1] + (char_left != char_right),
            ))
        previous = current
    return 1 - previous[-1] / max(len(left), len(right))


def align(expected, heard):
    rows, cols = len(expected), len(heard)
    delete_expected, insert_heard = 1.0, 0.55
    costs = [[0.0] * (cols + 1) for _ in range(rows + 1)]
    steps = [[None] * (cols + 1) for _ in range(rows + 1)]
    for i in range(1, rows + 1):
        costs[i][0] = i * delete_expected
        steps[i][0] = "expected"
    for j in range(1, cols + 1):
        costs[0][j] = j * insert_heard
        steps[0][j] = "heard"

    for i in range(1, rows + 1):
        for j in range(1, cols + 1):
            match = similarity(expected[i - 1], heard[j - 1]["word"])
            substitute = 0.0 if match == 1 else 0.2 + 0.9 * (1 - match) if match >= .55 else 2.0
            choices = (
                (costs[i - 1][j - 1] + substitute, "match"),
                (costs[i - 1][j] + delete_expected, "expected"),
                (costs[i][j - 1] + insert_heard, "heard"),
            )
            costs[i][j], steps[i][j] = min(choices, key=lambda item: item[0])

    mapping = [None] * rows
    quality = [0.0] * rows
    i, j = rows, cols
    while i or j:
        step = steps[i][j]
        if step == "match":
            match = similarity(expected[i - 1], heard[j - 1]["word"])
            if match >= .55 and heard[j - 1]["end"] - heard[j - 1]["start"] >= .01:
                mapping[i - 1] = heard[j - 1]
                quality[i - 1] = match
            i -= 1
            j -= 1
        elif step == "expected":
            i -= 1
        else:
            j -= 1
    return mapping, quality


def main():
    source_lines = lyric_lines()
    expected_lines = [WORD.findall(text) for _, text in source_lines]
    heard = whisper_words()
    output = []
    assignments = [[] for _ in expected_lines]
    for line_index, ((cue, _), words) in enumerate(zip(source_lines, expected_lines)):
        next_cue = source_lines[line_index + 1][0] if line_index + 1 < len(source_lines) else cue + 4
        low, high = max(0, cue - 2), next_cue + .15
        heard_indexes = [
            index for index, item in enumerate(heard)
            if low <= (item["start"] + item["end"]) / 2 <= high
        ]
        local_heard = [heard[index] for index in heard_indexes]
        local_map, local_quality = align(words, local_heard)
        exact = sum(
            item is not None and normalized(word) == normalized(item["word"])
            for word, item in zip(words, local_map)
        )
        line_quality = (2 * exact + sum(local_quality)) / max(1, len(words) ** .5)
        for word_index, (item, confidence) in enumerate(zip(local_map, local_quality)):
            if item is not None:
                assignments[line_index].append(
                    (word_index, heard.index(item), confidence, line_quality)
                )

    # Overlapping cue windows are common in sung phrases. Give each ASR token
    # to the lyric line whose local sequence match provides the stronger context.
    contenders = {}
    for line_index, links in enumerate(assignments):
        for word_index, heard_index, confidence, line_quality in links:
            item = heard[heard_index]
            rank = confidence * 2 + line_quality
            contenders.setdefault(heard_index, []).append(
                (rank, line_index, word_index, item)
            )
    mapping = [[None] * len(words) for words in expected_lines]
    for choices in contenders.values():
        _, line_index, word_index, item = max(choices, key=lambda choice: choice[0])
        mapping[line_index][word_index] = item

    matched = 0
    for (cue, text), words, aligned in zip(source_lines, expected_lines, mapping):
        matched += sum(item is not None for item in aligned)
        output.append({
            "cue": round(cue, 3),
            "text": text,
            "words": [
                None if item is None else [
                    round(item["start"], 3),
                    round(item["end"], 3),
                    item["word"],
                ]
                for item in aligned
            ],
        })
        details = " ".join(
            f"{word}={item['start']:.2f}-{item['end']:.2f}" if item else f"{word}=?"
            for word, item in zip(words, aligned)
        )
        print(f"{len(output)-1:02d} {cue:7.3f} {details}")

    (ROOT / ".work/build/word_times.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    expected_count = sum(map(len, expected_lines))
    print(f"\nMatched {matched}/{expected_count} lyric words across {len(source_lines)} lines.")


if __name__ == "__main__":
    main()
