# Builds an approximate song map for the 1919 Relief Society Song Book from
# its own "Classified Index" (scan pages 168-171), which lists each song by
# the "No. X" printed at the top of its own page rather than by a plain
# folio page number. Because later "Special Music for Choirs" pieces run
# several pages each (unlike the single-page congregational hymns), the
# mapping from song number to scan page is not linear across the whole
# book. Four anchor points were confirmed by directly viewing the scans:
#   song 5  -> scan idx 10   ("Scatter Seeds of Kindness")
#   song 49 -> scan idx 50   ("Guide Us, O Thou Great Jehovah")
#   song 99 -> scan idx 96   ("Columbia, the Gem of the Ocean")
#   song 140 -> scan idx 150 ("Glory Forever")
# Song pages between anchors are interpolated linearly within each segment.
# This is an approximation (+/- a page or two in the choir-music segment)
# good enough for browsing; a future pass could verify each boundary by eye.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ANCHORS = [(1, 6), (5, 10), (49, 50), (99, 96), (140, 150)]  # (song_no, scan_idx)
BODY_END_IDX = 167  # index starts at scan idx 168


def idx_for_song(n):
    for i in range(len(ANCHORS) - 1):
        n0, idx0 = ANCHORS[i]
        n1, idx1 = ANCHORS[i + 1]
        if n0 <= n <= n1:
            if n1 == n0:
                return idx0
            frac = (n - n0) / (n1 - n0)
            return round(idx0 + frac * (idx1 - idx0))
    # beyond last anchor
    n0, idx0 = ANCHORS[-2]
    n1, idx1 = ANCHORS[-1]
    slope = (idx1 - idx0) / (n1 - n0)
    return round(idx1 + slope * (n - n1))


entries = [
    ("Lord, We Come Before Thee Now", 1), ("O God Our Help in Ages Past", 2),
    ("To Thee, O God", 3), ("Beneath This Sacred Roof", 4),
    ("Scatter Seeds of Kindness", 5), ("Hear Us Pray", 6),
    ("Sowing", 7), ("Come Listen to a Prophet's Voice", 8),
    ("Onward Christian Soldiers", 9), ("Catch The Sunshine", 10),
    ("Though Deep'ning Trials", 11), ("Lead Kindly Light", 12),
    ("Do What is Right", 13), ("Earth With Her Ten Thousand Flowers", 14),
    ("The Lord is My Light", 15), ("Redeemer of Israel", 16),
    ("O, Ye Mountains High", 17), ("Our God We Raise to Thee", 18),
    ("The Happy Day Has Rolled On", 19), ("Come Thou Glorious Day of Promise", 20),
    ("Zion Prospers, All is Well", 21), ("Come, Come Ye Saints", 22),
    ("Zion Stands With Hills", 23), ("Jerusalem, the Golden", 24),
    ("Love At Home", 25), ("Our Mountain Home So Dear", 26),
    ("Come, O Thou King of Kings", 27), ("Invocation", 28),
    ("Did You Think to Pray", 29), ("Joseph Smith's First Prayer", 30),
    ("God Be With You", 31), ("How Firm a Foundation", 32),
    ("Praise to the Man", 33), ("All Hail the Power", 34),
    ("Lord, We Ask Before We Part", 35), ("Prayer is the Soul's Sincere Desire", 36),
    ("Farewell All Earthly Honors", 37), ("The Spirit of God Like a Fire is Burning", 38),
    ("Nearer My God to Thee", 39), ("For the Strength of the Hills", 40),
    ("We Thank Thee, O God, for a Prophet", 41), ("Rock of Ages", 42),
    ("Doxology", 43), ("O Say What is Truth", 44),
    ("Now Let Us Rejoice", 45), ("Lord Dismiss Us With Thy Blessings", 46),
    ("Come Let Us Anew", 47), ("High on the Mountain Top", 48),
    ("Guide Us, O Thou Great Jehovah", 49), ("The Time is Far Spent", 50),
    ("Let Us All Press On", 51), ("Improve the Shining Moments", 52),
    ("Parting Hymn", 53), ("Shall We Meet Beyond the River", 54),
    ("What Was Witnessed in the Heavens", 55), ("Come Dearest Lord", 56),
    ("Abide With Me", 57), ("Jesus, Savior, Pilot Me", 58),
    ("Still, Still With Thee", 59), ("Nearer, Dear Savior, To Thee", 60),
    ("Jesus, Lover of My Soul", 61), ("The Morning Light", 62),
    ("“Come,” Said Jesus", 63), ("O Worship the King", 64),
    ("Hushed was the Evening Hymn", 65), ("The Rising Sun", 66),
    ("An Angel From on High", 67), ("Where the Voice of Friendship", 69),
    ("Who Are These Arrayed in White", 70), ("God Speed the Right", 71),
    ("I Know that My Redeemer Lives", 72), ("God Bless Our Mountain Home", 73),
    ("The Lord is My Shepherd", 74), ("Nay Speak No Ill", 75),
    ("Jesus, My Savior", 76), ("When First the Glorious Light of Truth", 77),
    ("O Happy Home, O Blessed Abode", 78), ("Now A Calm and Peaceful Sleep", 79),
    ("We Thank Thee Heavenly Father", 80), ("Rest for the Weary Soul", 81),
    ("Silent Night", 82), ("God Moves in a Mysterious Way", 83),
    ("Rock of My Refuge", 84), ("Take Courage Saints", 85),
    ("Hail to the Brightness", 86), ("Sister, Thou Wert Mild and Lovely", 87),
    ("To Thee, Our Heavenly Father", 88), ("Kind Words are Sweet Tones", 89),
    ("Hark! Listen to the Trumpeters", 90), ("O Thou Rock of Our Salvation", 91),
    ("Beautiful Words of Love", 92), ("O What Songs of the Heart", 93),
    ("Oh, Say Can You See", 94), ("Freedom Waves Her Joyous Pinions", 95),
    ("Land of the Free", 96), ("Marsaillaise Hymn", 97),
    ("America", 98), ("Columbia, the Gem of the Ocean", 99),
    ("Hail, Columbia", 100), ("Utah, We Love Thee", 101),
    ("Battle Hymn of the Republic", 102), ("Flag of the Free", 103),
    ("Our Mountain Home So Dear (Chorus)", 104), ("Beyond Today", 105),
    ("O Ye Tears", 106), ("Lullaby", 107),
    ("Mother", 110), ("School Thy Feelings", 111),
    ("Christmas Song", 112), ("Utah, We Love Thee (Chorus or Quartet)", 113),
    ("Home", 114), ("Lasting Joy", 115),
    ("Come Saints and Sing", 116), ("My Mother's Love", 117),
    ("Gentle Words", 118), ("Come Dearest Lord (Chorus)", 119),
    ("Oh, That My Soul", 120), ("Freedom and Love", 121),
    ("The Mother's Plea", 122), ("If It Could Be", 123),
    ("O Thou Who Lovest Innocence", 124), ("When Light Peeps O'er the Hill", 125),
    ("The Relief Society", 126), ("The New Freedom Song", 127),
    ("Our Savior King", 128), ("With Heavenly Inspiration", 129),
    ("We Serve to Love", 130), ("Sweet and Low", 131),
    ("The Gospel Message", 132), ("Lord, Thou Wilt Hear Me", 133),
    ("All Our Hearts", 134), ("Love's Old Sweet Song", 135),
    ("We Ever Pray For Thee", 136), ("Spring", 137),
    ("We Love Our Work", 138), ("Song to the Morning", 139),
    ("Glory Forever", 140),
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

out_path = os.path.join(HERE, 'song-maps', '033-relief-society-song-book.txt')
with open(out_path, 'w', encoding='utf-8') as f:
    for song_no, title, start_idx, end_idx in rows:
        f.write(f"{song_no}|{title.replace('|', '/')}|—|{start_idx}|{end_idx}\n")

print(f'Wrote {len(rows)} songs to {out_path}')
for r in rows[:5]:
    print(r)
print('...')
for r in rows[-5:]:
    print(r)
