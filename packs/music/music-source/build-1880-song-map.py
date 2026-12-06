# Builds a real song map for the 1880 "Hymns and Songs" (Eliza R. Snow,
# Primary Associations) from its own printed index (scan pages 129-132,
# printed pages [125]-128), transcribed by hand from the scanned index.
# Printed page N corresponds to scan idx N+4 (confirmed: scan 9 = printed 5,
# scan 128 = printed 124).
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OFFSET = 4
BODY_END_IDX = 128  # last body page (printed 124); index starts at scan 129

# (title, printed page), in the index's own alphabetical order; sorted below.
entries = [
    ("We thank Thee, O God", 3), ("I'll serve the Lord", 4),
    ("A happy band of children", 5), ("Who shall sing if not the children", 6),
    ("In our lovely Deseret", 7), ("Dearest children", 8),
    ("I thank Thee, dear Father", 9), ("When Jesus dwelt on the shores of time", 9),
    ("Jesus, tender Shepherd, hear us", 10), ("I think when I read that sweet story", 11),
    ("Gather up the sunbeams", 12), ("Beautiful Zion, built above", 13),
    ("O come, children, come", 14), ("I love to attend the Primary", 15),
    ("Around the throne of God", 16), ("We want to see the Temple", 17),
    ("To-day while the sun shines", 18), ("Hearts and homes", 19),
    ("I'll be a little Mormon", 20), ("Lord, grant that we", 21),
    ("Come join with me to sing", 22), ("I'm not too young for God to see", 22),
    ("In the chambers of the mountains", 23), ("Great Shepherd of the sheep", 24),
    ("O Father, look upon us", 25), ("Trust the children", 26),
    ("Glory to Thee, my God", 27), ("Children, do you love each other", 28),
    ("Jesus, unto Thee I pray", 28), ("Our heavenly Father, we", 29),
    ("Lord, I would own thy", 30), ("Jesus, high in glory", 31),
    ("Children, obey your parents", 32), ("Father, now the day is past", 32),
    ("'Tis meeting day", 33), ("Little children, love the Savior", 34),
    ("Gladly meeting", 35), ("The day dawn is breaking", 36),
    ("Sing the sweet and touching story", 37), ("I sing th' almighty power of God", 38),
    ("All things bright and beautiful", 39), ("Dare to do right, dare to be true", 40),
    ("When many to the Savior's feet", 41), ("Praise to God, the great Creator", 42),
    ("Do what is right", 43), ("How sweet, how heavenly is the sight", 44),
    ("O my Father, Thou that dwellest", 45), ("How firm a foundation", 46),
    ("This earth was once a garden", 48), ("The spirit of God like a fire", 49),
    ("Am I a soldier of the cross?", 51), ("Behold the mountain of the Lord", 52),
    ("Now let us rejoice", 54), ("Children of the heavenly King", 55),
    ("Praise to the man who", 57), ("Come let us anew", 58),
    ("The Seer, the Seer", 59), ("There's not a tint that paints the rose", 61),
    ("Nay, speak no ill, a kindly word", 62), ("We'll bless our God", 63),
    ("Farewell all earthly honors", 64), ("To Thee, our heavenly Father", 66),
    ("O, ye mountains high", 67), ("Our God, our Father, and our Friend", 68),
    ("We will praise Thee, O God", 69), ("Lord dismiss us with thy blessing", 70),
    ("Joseph Smith's first prayer", 71), ("Your mission", 72),
    ("Gather them into the fold", 73), ("Our Father in heaven", 75),
    ("The Primary army", 75), ("Children's song", 76),
    ("Telling lies", 77), ("Love at home", 78),
    ("My father dear", 79), ("My mother dear", 81),
    ("Be true to yourself", 82), ("The busy bee", 83),
    ("Live for something", 84), ("To a grandchild", 85),
    ("Don't kill the birds", 86), ("To a star", 87),
    ("Helping papa and mamma", 88), ("Little footsteps", 90),
    ("Parting of friends", 91), ("Keep the heart tender", 92),
    ("Be kind", 93), ("Little feet", 93),
    ("Invitation to singing", 95), ("Good morning", 96),
    ("The world is not so bad", 97), ("Praying always", 98),
    ("Put me in my little bed", 101), ("Annie's sympathy", 102),
    ("Angel whisperings", 104), ("Little drops", 106),
    ("Our baby", 107), ("Little Betty", 108),
    ("The little people", 109), ("I'll never use tobacco", 110),
    ("Table rules for little folks", 111), ("Gold and tinsel", 112),
    ("A precious jewel", 113), ("Little Samuel", 114),
    ("Look at the stars", 115), ("Looking out for mother", 117),
    ("To Santa Claus", 118), ("The tool and the gem", 119),
    ("Beautiful star", 120), ("Youthful sonnet", 121),
    ("My own home", 122), ("The world's jubilee", 124),
]

entries_sorted = sorted(range(len(entries)), key=lambda i: entries[i][1])

rows = []
for n, i in enumerate(entries_sorted):
    title, page = entries[i]
    start_idx = page + OFFSET
    if n + 1 < len(entries_sorted):
        next_page = entries[entries_sorted[n + 1]][1]
        end_idx = next_page + OFFSET - 1
        if end_idx < start_idx:
            end_idx = start_idx
    else:
        end_idx = BODY_END_IDX
    rows.append((n + 1, title, start_idx, end_idx))

out_path = os.path.join(HERE, 'song-maps',
                         '013-childrens-primary-hymn-book-hymns-and-songs-for-the-primary-.txt')
with open(out_path, 'w', encoding='utf-8') as f:
    for number, title, start_idx, end_idx in rows:
        f.write(f"{number}|{title.replace('|', '/')}|—|{start_idx}|{end_idx}\n")

print(f'Wrote {len(rows)} songs to {out_path}')
for r in rows[:5]:
    print(r)
print('...')
for r in rows[-5:]:
    print(r)
