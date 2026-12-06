# Builds a real song map for the 1857 "Latter Day Saints' Psalmody" (John
# Tullidge) by reading every page of the scan directly (no back-of-book
# index exists in this tunebook -- confirmed by checking its blank back
# matter). Each piece prints its own "No. X  TITLE" header at its start, so
# start/end scan indices were read off a set of title-strip contact sheets
# (make-contact-sheets.py) covering all 128 pages. All 38 numbered pieces
# in the book were found with no gaps.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# (number, title, start_idx)
entries = [
    (1, "Hail to the Brightness", 11),
    (2, "Come, O Thou King of Kings", 13),
    (3, "Let Judah Rejoice", 16),
    (4, "Awake! O Ye People", 19),
    (5, "I Long to Breathe the Mountain Air", 21),
    (6, "O, My Father", 23),
    (7, "We'll Sing the Songs of Zion", 27),
    (8, "Away with Our Fears", 30),
    (9, "Praise to the Man", 33),
    (10, "See, the Mighty Angel Flying", 40),
    (11, "Ye Children of Our God", 42),
    (12, "Before the Earth from Chaos Sprung", 43),
    (13, "Jesus, Mighty King in Zion", 45),
    (14, "When Shall We All Meet Again?", 46),
    (15, "An Angel from on High", 48),
    (16, "Hark! The Song of Jubilee", 51),
    (17, "Come, All Ye Sons of God", 53),
    (18, "Go, Ye Messengers of Glory", 57),
    (19, "Softly Beams", 60),
    (20, "Behold, the Mountain of the Lord", 62),
    (21, "The Morning Breaks", 64),
    (22, "Awake, and Sing the Song", 65),
    (23, "Adieu, My Dear Brethren, Adieu!", 67),
    (24, "Adieu to the City", 71),
    (25, "As the Dew, from Heaven Distilling", 73),
    (26, "Jesus, Once of Humble Birth", 75),
    (27, "Arise, My Soul, Arise", 77),
    (28, "Let Ev'ry Mortal Ear Attend", 80),
    (29, "Come, All Ye Sons of Zion", 81),
    (30, "Think Not, When You Gather to Zion", 85),
    (31, "All Hail the Glorious Day", 88),
    (32, "Let Zion in Her Beauty Rise", 91),
    (33, "In Jordan's Tide", 95),
    (34, "O Lord Our Father", 97),
    (35, "Wake, O Wake", 100),
    (36, "Hark! Listen to the Trumpeters", 102),
    (37, "Ye Elders of Israel", 106),
    (38, "How Beautiful upon the Mountains", 109),
]
BODY_END_IDX = 121  # last music page; 122+ is blank back matter

rows = []
for i, (num, title, start_idx) in enumerate(entries):
    end_idx = (entries[i + 1][2] - 1) if i + 1 < len(entries) else BODY_END_IDX
    rows.append((num, title, start_idx, end_idx))

out_path = os.path.join(HERE, 'song-maps', '005-latter-day-saints-psalmody-john-tullidge.txt')
with open(out_path, 'w', encoding='utf-8') as f:
    for num, title, start_idx, end_idx in rows:
        f.write(f"{num}|{title.replace('|', '/')}|—|{start_idx}|{end_idx}\n")

print(f'Wrote {len(rows)} songs to {out_path}')
for r in rows:
    print(r)
