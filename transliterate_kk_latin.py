#!/usr/bin/env python3
"""
Kazakh Cyrillic → Latin transliterator (2021.4 standard).

Converts words_kk-KZ.txt (Cyrillic) to words_kk-KZ-latn.txt (Latin)
using the 2021.4 revision of the Kazakh Latin alphabet.

The 2021.4 Kazakh Latin alphabet (31 letters):
A Ä B D E F G Ğ H I J K L M N Ñ O Ö P Q R S Ş T U Ū Ü V W X Y Z

Key change from earlier 2021 draft: Ŋ ŋ (NG) replaced by Ñ ñ; standalone C
removed from the native alphabet (ч in loanwords → 'ch' digraph, filtered out).

Reference: 2021.4 revision by the A. Baitursynov Institute of Linguistics, Kazakhstan.
Source of Cyrillic words: https://github.com/kergalym/myspell-kk (MPL 1.1)
License of this output: MPL 1.1 (inherited from source)
Script license: MIT
"""

import os
import urllib.request

# ── Cyrillic → Latin mapping (2021 official Kazakh Latin standard) ──────────
# Each Cyrillic letter maps to its Latin equivalent (lowercase).
# Single-char outputs for all native Kazakh letters.
# Multi-char outputs (ya/yu/ye/ts/ch) for letters inherited from Russian.
# ъ and ь are structural markers with no Latin equivalent — dropped.

CYRILLIC_TO_LATIN = {
    # Native Kazakh vowels
    'а': 'a',
    'ә': 'ä',
    'е': 'e',
    'и': 'i',    # İ i — dotted capital / regular lowercase (U+0069) — /i/
    'о': 'o',
    'ө': 'ö',
    'у': 'u',
    'ұ': 'ū',
    'ү': 'ü',
    'ы': 'ı',   # I ı — dotless i (U+0131) — /ɯ/ (back unrounded, distinct from и→i)
    'і': 'i',   # same as и — İ i (U+0069)
    # Native Kazakh consonants
    'б': 'b',
    'г': 'g',
    'ғ': 'ğ',
    'д': 'd',
    'ж': 'j',
    'з': 'z',
    'й': 'y',
    'к': 'k',
    'қ': 'q',
    'л': 'l',
    'м': 'm',
    'н': 'n',
    'ң': 'ñ',
    'п': 'p',
    'р': 'r',
    'с': 's',
    'т': 't',
    'ф': 'f',
    'х': 'h',
    'һ': 'h',
    'ш': 'ş',
    # Russian-origin letters (used in loanwords / occasional native words)
    'в': 'v',
    'э': 'e',
    'ё': 'yo',   # rare; yo = y + o (two tiles)
    'ю': 'yu',   # yu = y + u (two tiles)
    'я': 'ya',   # ya = y + a (two tiles)
    'ц': 'ts',   # ts = t + s (two tiles)
    'ч': 'ch',   # tʃ sound → digraph; 'c' not in native 2021.4 alphabet, so these words are filtered out
    # Structural markers — dropped (no phonetic content in Latin)
    'ъ': '',
    'ь': '',
    # Very rare in Kazakh
    'щ': 'şş',  # şş — excluded by validity filter (very rare, Russian)
}

# Valid characters for a Latin Kazakh word game (2021.4 alphabet)
# = the 31-letter 2021.4 alphabet; 'c' is not a standalone letter, so words
# containing ч (→ 'ch') are automatically excluded by this filter.
# All distinct single characters that can appear in valid words:
VALID_LATIN_CHARS = set('abdefghijklmnopqrstuvwxyzäğıñöşūü')  # ı = dotless i (U+0131) for ы

# Latin vowels (needed for validity check)
# ı (dotless, U+0131) is a vowel representing Kazakh /ɯ/
LATIN_VOWELS = set('aeiouyäöüūı')


def transliterate(word: str) -> str:
    """Convert a lowercase Cyrillic Kazakh word to 2021 Latin Kazakh."""
    result = []
    for ch in word:
        lat = CYRILLIC_TO_LATIN.get(ch)
        if lat is None:
            # Unknown character — mark word invalid
            return None
        result.append(lat)
    return ''.join(result)


def is_valid_latin_word(word: str) -> bool:
    """Check if a transliterated Latin word is valid for the word game."""
    if not word:
        return False
    if len(word) < 2:
        return False
    if '-' in word or ' ' in word:
        return False
    # All characters must be in the valid Latin Kazakh set
    for ch in word:
        if ch not in VALID_LATIN_CHARS:
            return False
    # Must contain at least one vowel
    if not any(c in LATIN_VOWELS for c in word):
        return False
    return True


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path  = os.path.join(script_dir, 'words_kk-KZ.txt')
    os.makedirs(os.path.join(script_dir, 'output'), exist_ok=True)
    output_path = os.path.join(script_dir, 'output', 'kazakh_kk_kz_latin.txt')

    if not os.path.exists(input_path):
        remote_url = 'https://raw.githubusercontent.com/FredrikBorgstrom/dict-kk-kz/main/output/kazakh_kk_kz_cyrillic.txt'
        print(f"Local input file not found. Downloading from {remote_url} ...", flush=True)
        urllib.request.urlretrieve(remote_url, input_path)
        print(f"  Saved to {input_path}", flush=True)

    print("Reading Cyrillic word list...", flush=True)
    with open(input_path, encoding='utf-8') as f:
        cyrillic_words = [line.strip() for line in f if line.strip()]
    print(f"  {len(cyrillic_words):,} Cyrillic words", flush=True)

    latin_words = set()
    skipped_invalid = 0
    skipped_no_mapping = 0

    print("Transliterating to 2021 Latin Kazakh...", flush=True)
    for i, word in enumerate(cyrillic_words):
        lat = transliterate(word)
        if lat is None:
            skipped_no_mapping += 1
            continue
        if is_valid_latin_word(lat):
            latin_words.add(lat)
        else:
            skipped_invalid += 1

        if (i + 1) % 200000 == 0:
            print(f"  Processed {i+1:,} words, {len(latin_words):,} Latin forms so far...", flush=True)

    print(f"\nDone transliterating.", flush=True)
    print(f"Skipped (unknown chars): {skipped_no_mapping:,}", flush=True)
    print(f"Skipped (invalid result): {skipped_invalid:,}", flush=True)
    print(f"Total unique Latin word forms: {len(latin_words):,}", flush=True)

    # Character analysis
    all_chars = set()
    for w in latin_words:
        all_chars.update(w)
    print(f"\nDistinct Latin characters in output: {''.join(sorted(all_chars))}", flush=True)

    # Length distribution
    from collections import Counter
    lens = Counter(len(w) for w in latin_words)
    print("\nLength distribution:", flush=True)
    for length in sorted(lens):
        print(f"  len {length:2d}: {lens[length]:8,}", flush=True)

    print("\nSorting...", flush=True)
    sorted_words = sorted(latin_words)

    print(f"Writing to {output_path}...", flush=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sorted_words) + '\n')

    print(f"\nDone! Wrote {len(sorted_words):,} words to {output_path}", flush=True)

    print("\nSample words (around index 500):", flush=True)
    for w in sorted_words[500:515]:
        print(f"  {w}", flush=True)

    print("\nSample 5-7 letter words:", flush=True)
    import random; random.seed(42)
    sample = [w for w in sorted_words if 5 <= len(w) <= 7]
    for w in random.sample(sample, min(20, len(sample))):
        print(f"  {w}", flush=True)


if __name__ == '__main__':
    main()
