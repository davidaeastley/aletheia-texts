# Builds an approximate song map for the 1905 Primary Song Book from its own
# alphabetical "INDEX" (scan pages 9-10), which lists each song by its "No. X"
# (printed atop its own page) rather than a plain folio page number. Four
# anchor points were confirmed by directly viewing the scans:
#   song 1/2 -> scan idx 11  ("All Things Bright and Beautiful" / "As a Little Child")
#   song 30  -> scan idx 35  ("Loving Mother Kind and True")
#   song 91  -> scan idx 125 ("A Prayer")
#   song 93  -> scan idx 128 ("Sweet is the Work", last song in the book)
# Pages between anchors are interpolated linearly within each segment -- an
# approximation (a song occasionally runs 1 or 2 pages) good enough for
# browsing; a future pass could verify each boundary by eye.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ANCHORS = [(1, 11), (30, 35), (91, 125), (93, 128)]
BODY_END_IDX = 128


def idx_for_song(n):
    for i in range(len(ANCHORS) - 1):
        n0, idx0 = ANCHORS[i]
        n1, idx1 = ANCHORS[i + 1]
        if n0 <= n <= n1:
            if n1 == n0:
                return idx0
            frac = (n - n0) / (n1 - n0)
            return round(idx0 + frac * (idx1 - idx0))
    return BODY_END_IDX


entries = [
    ("All Things Bright and Beautiful", 1), ("As a Little Child", 2),
    ("Autumn", 3), ("Bless the Children", 4), ("Come Join With Me", 5),
    ("Good Night", 6), ("Our Children", 7), ("Home", 8),
    ("O, Jesus the Giver", 9), ("In the Chambers of the Mountains", 10),
    ("I'm Not too Young for God to See", 11), ("Jesus, Tender Shepherd", 12),
    ("Jesus Bids us Shine", 13), ("Jesus Blessed the Children", 14),
    ("Jesus, Unto Thee I Pray", 15), ("Jesus Thou Art Sweet and Mild", 16),
    ("Let the Little Children Come", 17), ("My Father, For Another Night", 18),
    ("Little Knees Should Lowly Bend", 19), ("Our Heavenly Father", 20),
    ("O, Father, Look Upon Us", 21), ("Our Loving Savior Dear", 22),
    ("O, My Father, Thou That Dwellest", 23), ("Loving Shepherd", 24),
    ("We'll Thank Our God", 25), ("Shine On", 26), ("Our Father in Heaven", 27),
    ("Who Shall Sing if not the Children?", 28),
    ("I Think When I Read That Sweet Story of Old", 29), ("Loving Mother", 30),
    ("My Mother Dear", 31), ("Cradle Hymn", 32), ("Jesus Once Was a Little Child", 33),
    ("Jolly Old Saint Nicholas", 34), ("This is Mother, Kind and Tender", 35),
    ("Children's Morning Song", 36), ("Christmas Cradle Song", 37),
    ("We Ever Pray for Thee", 38), ("Color Birds", 39), ("Who was the Prophet?", 40),
    ("Little New Year", 41), ("Because He Loves Me So", 42), ("Spring", 43),
    ("Summer", 44), ("Summer Time", 45), ("America", 46), ("Winter", 47),
    ("Hymn of Praise", 48), ("Brigham Young", 49), ("A Stranger Star O'er Bethlehem", 50),
    ("Hidden Treasures", 51), ("Red, White and Blue", 52),
    ("Star Spangled Banner, The", 53), ("Utah, We Love Thee", 54),
    ("Yankee Doodle", 55), ("Battle Hymn of the Republic", 56),
    ("Christmas Eve", 57), ("Hail Columbia", 58), ("Gather up the Sunbeams", 59),
    ("Recitation Song", 60), ("Primary March Song", 61), ("Life's True Joy", 62),
    ("Hand Exercise Song", 63), ("Song Dialogue for Boys", 64), ("One, Two, Three", 65),
    ("Welcome, Friends of Song", 66), ("Baby Bye, Here's a Fly", 67),
    ("Busy Bee, The", 68), ("Evening Train, The", 69), ("Trip It Lightly", 70),
    ("My Father Dear", 71), ("Hedge Rose, The", 72), ("Little Songs", 73),
    ("Decoration Day", 74), ("We'll all Stand up Together", 75),
    ("In Our Lovely Deseret", 76), ("Hearts and Homes", 77), ("Far Away", 78),
    ("I Thank Thee, Dear Father", 79), ("Little Lispers", 80),
    ("Let's be Kind to One Another", 81), ("Little Things", 82),
    ("Speak to me Kindly", 83), ("Lilies and Roses", 84), ("Suwanee River", 85),
    ("Rockabye Baby", 86), ("There is a Happy Land", 87), ("Welcome to All", 88),
    ("Dare to Do Right", 89), ("Be in Time", 90), ("A Prayer", 91),
    ("Our Work and Our Wealth", 92), ("Sweet is the Work Among Children", 93),
]

entries_sorted = sorted(range(len(entries)), key=lambda i: entries[i][1])
rows = []
for n, i in enumerate(entries_sorted):
    title, song_no = entries[i]
    start_idx = idx_for_song(song_no)
    if n + 1 < len(entries_sorted):
        next_no = entries[entries_sorted[n + 1]][1]
        end_idx = idx_for_song(next_no) - 1
        if end_idx < start_idx:
            end_idx = start_idx
    else:
        end_idx = BODY_END_IDX
    rows.append((song_no, title, start_idx, end_idx))

out_path = os.path.join(HERE, 'song-maps', '014-the-primary-song-book.txt')
with open(out_path, 'w', encoding='utf-8') as f:
    for song_no, title, start_idx, end_idx in rows:
        f.write(f"{song_no}|{title.replace('|', '/')}|—|{start_idx}|{end_idx}\n")

print(f'Wrote {len(rows)} songs to {out_path}')
for r in rows[:5]:
    print(r)
print('...')
for r in rows[-5:]:
    print(r)
