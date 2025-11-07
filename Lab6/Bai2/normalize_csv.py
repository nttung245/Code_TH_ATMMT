from pathlib import Path
import re
from collections import defaultdict


def normalize_csv(path: Path, backup: bool = True):
    text = path.read_text(encoding='utf-8')
    lines = text.splitlines()

    counts = defaultdict(int)
    header_seen = False

    for i, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue

        # detect header
        low = line.lower()
        if (not header_seen) and ('ngram' in low and 'freq' in low):
            header_seen = True
            continue

        # split either by comma or by whitespace
        ngram = None
        freq = None
        if ',' in line:
            parts = line.split(',', 1)
            if len(parts) >= 2:
                ngram = parts[0].strip().lower()
                freq = parts[1].strip()
        else:
            parts = line.split()
            if len(parts) >= 2:
                ngram = parts[0].strip().lower()
                freq = parts[1].strip()

        if ngram is None or freq is None:
            # try to salvage: find first alpha sequence and first number
            m_ng = re.search(r"([A-Za-z]{1,})", line)
            m_num = re.search(r"(\d+)", line)
            if m_ng and m_num:
                ngram = m_ng.group(1).lower()
                freq = m_num.group(1)
            else:
                # skip unparseable line
                print(f"Skipping unrecognized line {i}: {raw}")
                continue

        # normalize freq to int
        try:
            freq_val = int(re.sub(r"[^0-9]", "", freq))
        except Exception:
            print(f"Warning: cannot parse frequency on line {i}: '{freq}' (raw: {raw})")
            continue

        counts[ngram] += freq_val

    # backup original
    if backup:
        bak = path.with_suffix(path.suffix + '.bak')
        bak.write_text(text, encoding='utf-8')

    # write normalized CSV sorted by freq desc
    items = sorted(counts.items(), key=lambda kv: kv[1], reverse=True)
    out_lines = ['ngram,freq']
    for n, f in items:
        out_lines.append(f"{n},{f}")

    path.write_text('\n'.join(out_lines) + '\n', encoding='utf-8')

    print(f"Wrote {len(items)} unique ngrams to {path} (backup: {bak if backup else 'none'})")
    print('\nTop 20:')
    for n, f in items[:20]:
        print(f"{n},{f}")
    print('\nBottom 10:')
    for n, f in items[-10:]:
        print(f"{n},{f}")


if __name__ == '__main__':
    p = Path('2grams_english_chars.csv')
    if not p.exists():
        print(f"File not found: {p}")
    else:
        normalize_csv(p, backup=True)
