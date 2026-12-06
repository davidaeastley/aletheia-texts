# Builds an approximate song map for the 1927 "Latter-day Saint Hymns" from
# its own "Index of First Line and Title" (scan pages 438-441, printed ii-v),
# which lists each hymn by its "No. X" (printed atop its own page). Anchor
# points confirmed by directly viewing the scans:
#   song 25  -> scan idx 30  ("Inspirer of the Ancient Seers")
#   song 391 -> scan idx 405 ("A Saint! and is the Title Mine")
#   song 418 -> scan idx 436 ("Dark the Battle Clouds are Closing")
#   song 419 -> scan idx 437 ("Our God, We Raise to Thee", last hymn)
# Pages between anchors are interpolated linearly within each segment -- an
# approximation (a hymn occasionally runs more than one page with extra
# printed verses) good enough for browsing; a future pass could verify each
# boundary by eye. Hymns not found in the index (a handful of illegible or
# cut-off entries) are simply absent from the map.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ANCHORS = [(1, 6), (25, 30), (391, 405), (418, 436), (419, 437)]
BODY_END_IDX = 437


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
    ("Abide With Me! Fast Falls", 180), ("Adieu to the City Where Long", 183),
    ("Afflicted Saints, to Christ", 56), ("Again, Our Dear Redeeming", 374),
    ("Again We Meet Around", 9), ("All Hail the Glorious Day", 142),
    ("All Hail the New-Born Year!", 165), ("All You that Love Immanuel's", 299),
    ("All-Wise, Eternal, Loving One", 240), ("America", 262),
    ("An Angel Came Down", 66), ("An Angel From on High", 152),
    ("Another Day Has Fled", 5), ("Arrayed in Light", 403),
    ("Arise! Arise! With Joy Survey", 138), ("Arise, My Soul, Arise", 151),
    ("Arise, O Glorious Zion", 112), ("As Babe on Mother Breast", 292),
    ("As the Dew from Heaven", 111), ("Author of Faith, Eternal", 3),
    ("Awake! O Ye People", 398), ("Awake, Ye Saints of God", 4),
    ("Away With Our Fears!", 107),
    ("Beautiful Zion for Me", 394), ("Before All Lands in East", 205),
    ("Before Thee, Lord, I Bow My", 272), ("Before Jehovah's Glorious", 235),
    ("Behold the Great Redeemer", 38), ("Behold the Great Redeemer Die", 15),
    ("Behold! the Harvest Wide", 40), ("Behold the Lamb of God", 133),
    ("Behold the Mount of Olives", 35), ("Behold, the Mountain", 296),
    ("Behold Thy Sons and", 198), ("Be It My Only Wisdom Here", 341),
    ("Beloved Brethren, Sing His", 163), ("Best is Not Too Good for Me", 264),
    ("Beware a Fiend in Angel Form", 251), ("Blow Gently, Ye Wild Winds", 169),
    ("Bodies of Our Dead Are Laid", 233), ("Breaking Waves Dashed High", 382),
    ("Bring, Heavy Heart, Your", 369),
    ("Captain of Israel's Host", 76), ("Cease, Ye Fond Parents", 86),
    ("Children of Zion, Awake", 88), ("Christ is Born, the Joyful", 347),
    ("Come, All Ye Saints", 141), ("Come, All Ye Saints Who", 121),
    ("Come, All Ye Sons of God", 302), ("Come, All Ye Sons of Zion", 214),
    ("Come, Come, My Brother", 261), ("Come, Come, Ye Saints", 194),
    ("Come, Dearest Lord", 10), ("“Come, Follow Me.”", 24),
    ("Come, Go With Me, Beyond", 206), ("Come Hither, All Ye Weary", 73),
    ("Come, Holy Ghost, Our Hearts", 176), ("Come, Let Us Anew", 195),
    ("Come, Let Us Sing an Evening", 128), ("Come, Listen to a Prophet's", 58),
    ("Come, O Thou King of Kings", 158), ("Come, Saints of Latter Days", 208),
    ("Come Sing to the Lord", 326), ("Come, Thou Glorious Day", 275),
    ("Come to Me, Will Ye Come", 157), ("Come, We that Love the Lord", 250),
    ("Come, Ye Children of the Lord", 238), ("Come, Ye Disconsolate", 162),
    ("Creation Speaks With Awful", 228), ("Crown the Conquerors", 313),
    ("Daniel's Wisdom May I Know", 328), ("Dark is the Human Mind", 7),
    ("Dark the Battle Clouds are Closing", 418), ("Dark the Battle Clouds", 372),
    ("Day is Past and Gone, The", 219), ("Day of Redemption, So Near", 378),
    ("Day Star Has Dawned, The", 411), ("Death Gathers Up Thick", 245),
    ("Deseret, Deseret! 'Tis the", 189), ("Does the Journey Seem Long?", 144),
    ("Do We Not Know that Solemn", 83), ("Do What is Right", 185),
    ("Down by the River's Verdant", 21),
    ("Earth, With Her Ten", 283), ("Earth Was Shrouded Deep", 173),
    ("Earthly Happiness is", 101), ("Enthroned Upon the Verdure", 385),
    ("Ere Long the Veil Will Rend", 47), ("Except the Lord Conduct", 57),
    ("Father and First of Friends", 314), ("Father in Heaven, We Do", 380),
    ("Farewell, All Earthly", 294), ("Farewell, My Kind", 39),
    ("Farewell, Old England", 409), ("Farewell, Our Friends", 177),
    ("For the Strength of the Hills", 118), ("Freedom Waves Her Joyous", 416),
    ("From Greenland's Icy Mtns", 187),
    ("Gallant Ship is Under Weigh", 129), ("Gently Raise the Sacred", 116),
    ("Give Me a Home in the Heart", 276), ("Give Us Room That We May", 97),
    ("Glorious Gospel Light Has", 43), ("Glorious Plan Which God Has", 53),
    ("Glorious Things Are Sung", 145), ("Glorious Things of Thee Are", 383),
    ("“Glory be to God” the Angels", 241), ("Glory to God on High", 113),
    ("God is in His Holy Temple", 415), ("God Loved Us, So He Sent", 379),
    ("God Moves in a Mysterious", 50), ("God Moves in a Mysterious", 49),
    ("God of All Consolation Take", 45), ("God of My Fathers! Friend", 252),
    ("God, Our Father, Hear Us Pray", 412), ("Gospel Standard High", 332),
    ("Go, Ye Messengers of Glory", 48), ("Go, Ye Messengers of Heaven", 253),
    ("Great and Glorious Gospel", 330), ("Great God, Attend While Zion", 19),
    ("Great God, Indulge My", 256), ("Great God, to Thee My", 345),
    ("Great is the Lord; 'Tis Good", 27), ("Great Spirit, Listen", 77),
    ("Guide Us, O Thou Great", 184),
    ("Hail! Bright Millennial Day", 282), ("Hail, Cumorah! Silent Wonder", 319),
    ("Hail to the Brightness", 286), ("Hail to the Prophet Who", 327),
    ("Happy Day Has Rolled On", 13), ("Happy the Man Who Finds", 217),
    ("Happy the Souls Who First", 192), ("Hark! From Afar A Funeral", 220),
    ("Hark, Hark! Angelic", 278), ("Hark! How the Gospel Songs", 393),
    ("Hark! Listen to the Gentle", 80), ("Hark! Listen to the", 75),
    ("Hark! Ten Thousand Thousand", 360), ("Hark! the Song of Jubilee", 190),
    ("Hark! Ye Mortals. Hist!", 137), ("Have Faith, Ye Saints", 402),
    ("He Died! the Great Redeemer", 11), ("High On the Mountain Top", 131),
    ("Ho, Ho, for the Temple's", 139), ("Home, Sweet Home", 126),
    ("How are Thy Servants Blest", 242), ("How Beauteous Are Their", 222),
    ("How Dark and Gloomy Was", 14), ("How Firm a Foundation", 329),
    ("How Fleet the Precious", 72), ("How Great the Joy, That", 209),
    ("How Great the Wisdom", 32), ("How Long, O Lord, Most Holy", 361),
    ("How Often in Sweet", 410), ("How Pleased and Blest Was I", 89),
    ("How Pleasant 'Tis to See", 249), ("How Pleasant to Mingle", 244),
    ("How Sweet Communion is", 85), ("How Will the Saints Rejoice", 199),
    ("Hushed Was the Evening", 363),
    ("I Can See Thee, O My Saviour!", 277), ("I Have No Home, Where Shall", 270),
    ("I Have Read of a Beautiful", 92), ("I Know That My Redeemer", 290),
    ("I Long to Breathe the Mtn. Air", 31), ("I Long to Breathe the Mtn. Air", 310),
    ("I Need Thee Every Hour", 387), ("I Saw a Mighty Angel Fly", 211),
    ("I Trust Thee, Lord, Tho' Long", 146), ("I Wander Through the Stilly", 288),
    ("If You Could Hie to Kolob", 153), ("I'll Go Where You Want Me", 362),
    ("I'll Praise My Maker While", 42), ("I'm a Pilgrim, I'm a Stranger", 414),
    ("In Ancient Times a Man of God", 212), ("In Jordan's Tide the Prophet", 134),
    ("In the Sun, and Moon", 399), ("Inspirer of the Ancient Seers", 25),
    ("Israel. Awake from Thy Long", 109), ("Israel, Israel, God is Calling", 213),
    ("It is Not Death Though We", 147),
    ("Jehovah", 392), ("Jehovah, Lord of Heaven", 196),
    ("Jesus, Lover of My Soul", 247), ("Jesus, Mighty King in Zion", 115),
    ("Jesus of Nazareth, Saviour", 268), ("Jesus, Once of Humble Birth", 293),
    ("Joseph the Prophet, Martyred", 323), ("Joy to the World", 188),
    ("Judges, Who Rule the World", 44), ("Just Why I Suffer Loss", 356),
    ("Keep the Light that God Has", 271), ("Kind Words Are Sweet Tones", 70),
    ("Know This, That Every Soul", 37),
    ("Lean on My Ample Arm", 258), ("Let Each Man Learn to Know", 384),
    ("Let Earth's Inhabitants", 175), ("Let Judah Rejoice in This", 267),
    ("Let the Lower Lights Be", 99), ("Let Those Who Would Be", 309),
    ("Let Us Pray, Gladly Pray", 200), ("Let Us Sing of Our Salvation", 265),
    ("Let Us With A Gladsome Mind", 375), ("Let Zion in Her Beauty Rise", 149),
    ("Lift Up Your Heads, Ye", 17), ("Lift Up Your Praise in Parting", 279),
    ("Lo! On the Water's Brink We", 51), ("Lo! The Gentile Chain is", 67),
    ("Lo! The Mighty God Appearing", 62), ("Lord, Dismiss Us With Thy", 315),
    ("Lord Imparted from Above", 297), ("Lord, Let Thy Holy Spirit", 227),
    ("Lord My Pasture Shall", 60), ("Lord, Thou Hast Searched", 266),
    ("Lord, Thou Wilt Hear Me", 30), ("Lord, Thou Wilt Hear Me", 132),
    ("Lord, We Come Before Thee", 351),
    ("May Sweet Peace and Joy", 407), ("May the Holy Spirit's Fire", 349),
    ("May the Lord Go With Us", 303), ("May We, Who Know the Joyful", 120),
    ("'Mid Scenes of Confusion", 125), ("Midway of Life, In Meditative", 234),
    ("Morning Flowers Display", 216), ("Mortals, Awake! with Angels", 304),
    ("Most Holy Spirit, We Ask Thee", 320), ("Mourn Not for Those Who", 103),
    ("My God, the Spring of All My", 36), ("My Father in Heaven", 291),
    ("Nations Bow to Satan's Thrall", 389), ("Nearer, My God, to Thee", 365),
    ("Night is Wearing Fast Away", 168), ("Not Understood. We Move", 352),
    ("Now He's Gone, We'd Not", 397), ("“Now” is the Voice that", 166),
    ("Now Let Us Rejoice", 218), ("Now We'll Sing With One", 154),
    ("O Balmy Mountain Air!", 405), ("O Give Me Back My Prophet", 193),
    ("O God, Our Help in Ages Past", 41), ("O God, th' Eternal Father", 135),
    ("O Happy Home! O Blest Abode", 344), ("O Happy is the Man Who Hears", 353),
    ("O Jesus, the Giver", 215), ("O Lord of Hosts", 20),
    ("O Lord, Our Father, Let Thy", 336), ("O Lord, Our Sovereign King", 104),
    ("O Lord, Responsive to Thy", 371), ("O My Father, Thou that", 34),
    ("O Say, What is Truth?", 191), ("O Star Divine! When Dusk Lies", 406),
    ("O Stop and Tell Me, Red Man", 64), ("O Thou at Whose Almighty", 257),
    ("O Thou at Whose Supreme", 202), ("O Thou, Before the World", 305),
    ("O Wondrous Mercy! Wondrous", 308), ("O Would Thou From Bondage", 376),
    ("O Ye Mountains High", 338), ("O'er the Gloomy Hills", 301),
    ("Oh, Blest Was the Day When", 377), ("Oh, Hark! a Glorious Sound", 325),
    ("Oh, My Father", 395), ("Oh, Sheep of Israel, Pause", 311),
    ("Oh, Sing of Redemption from", 408), ("Oh, that My Soul in Joy", 388),
    ("Once More, My Soul", 170), ("Once More We Come Before", 373),
    ("On the Mountain's Top", 159), ("Onward, Christian Soldiers", 318),
    ("Our Father, in the Sacred", 130), ("Our Mountain Home So Dear", 225),
    ("Praise God from Whom All", 26), ("Praise to God, Immortal", 273),
    ("Praise to the Man", 167), ("Praise Ye the Lord!", 2),
    ("Praise Ye the Lord! 'Tis Good", 18), ("Prayer is the Soul's Sincere", 29),
    ("Poor Wayfaring Man of Grief", 23), ("Pure Testimony Poured", 114),
    ("Quiet, Solemn Hour, The", 381),
    ("Raise Your Voices to the Lord", 343), ("Redeemer of Israel", 231),
    ("Repent Ye Gentiles All", 364), ("Resting Now from Care", 201),
    ("Rest, Rest for the Weary", 65), ("Reverently and Meekly Now", 105),
    ("Rising Sun Has Chased", 55), ("Rock of Ages", 289),
    ("Sabbath Sun Serenely Falls", 263), ("Sacred the Place of Prayer", 386),
    ("Saint! and is the Title Mine", 391), ("Satan's Empire Long Has", 333),
    ("Saviour, Again to Thy Dear", 321), ("Saviour, Redeemer of My Soul", 229),
    ("School Thy Feelings, O My", 98), ("See! All Creation Joins", 161),
    ("See, the Mighty Angel Flying", 94), ("Seer, Joseph the Seer, The", 96),
    ("Shades of Night are Falling", 357), ("Shadows are Gathering", 370),
    ("Shall I, for Fear of Feeble", 79), ("Shall We Meet?", 281),
    ("Should You Feel Inclined", 366), ("Silver, Gold and Precious", 295),
    ("Sing the Sweet and Touching", 260), ("Sing to the Great Jehovah's", 16),
    ("Sing Ye of a Home Immortal", 68), ("Sister, Thou Wast Mild", 396),
    ("Softly Beams the Sacred", 87), ("Solid Rocks Were Rent", 331),
    ("Sons of Michael, He", 334), ("Speak Truth, O Oracle", 274),
    ("Spirit of Faith, Come Down", 136), ("Spirit of God Like a Fire, The", 127),
    ("Stars of Morning, Shout", 223), ("Star-Spangled Banner, The", 254),
    ("Stranger Star that Came", 335), ("Sun that Declines in the Far", 63),
    ("Sweet Friend of the Needy", 337), ("Sweet Hour of Prayer", 354),
    ("Sweet is the Hour When Thus", 306), ("Sweet is the Peace the Gospel", 61),
    ("Sweet is the Work, My God", 91), ("Sweetly May the Blessed", 172),
    ("Take Courage, Saints", 171), ("Tenderly Wipe the Bitter", 340),
    ("The Morning Breaks", 1), ("There Are Who Deem Earth's", 230),
    ("There is Now a Feast", 102), ("There is a Place in Utah", 95),
    ("They Have Passed Hence", 404), ("Think Gently of the Erring", 8),
    ("Think Not, When You Gather", 78), ("This Earth Was Once a Garden", 237),
    ("This House We Dedicate", 59), ("Thou Art Everywhere Before", 359),
    ("Thou Dost Not Weep Alone", 84), ("Though Deepening Trials", 33),
    ("Though in the Outward", 174), ("Though Nations Rise, and Men", 207),
    ("Though Now the Nations Sit", 355), ("Time is Far Spent, The", 69),
    ("Time is Nigh, the Happy Time", 186), ("To Father, Son and Holy", 400),
    ("To Grow for Him, Tho' Lowly", 236), ("To Him Who Made the World", 182),
    ("To Him Who Rules on High", 160), ("To the Regions of Rest", 232),
    ("To Thee, O God, We Do", 122), ("To Use the Gifts Thou Gavest", 243),
    ("Towers of Zion Soon Shall Rise", 221), ("Trials of the Present Day", 203),
    ("Truth Eternal, Truth Divine", 322), ("Truth has Come Forth", 316),
    ("Truth Reflects Upon Our", 110), ("'Twas on That Dark, That", 46),
    ("'Twas the Commission of Our", 246),
    ("Unveil Thy Bosom, Faithful", 140), ("Up! Arouse Thee, O Beautiful", 390),
    ("Up! Arouse Thee, O Beautiful", 413), ("Up, Awake, Ye Defenders", 82),
    ("Uphold the Right, though", 93),
    ("Voice of God is Heard Again", 342),
    ("Waked from My Bed", 81), ("Wake, O Wake the World", 117),
    ("Weep for the Early Dead", 119), ("Weep Not for Him That's", 178),
    ("Weep, Weep Not for Me, Zion", 348), ("Welcome, Best of All Good", 300),
    ("We'll Sing All Hail to Jesus'", 28), ("We'll Sing the Songs of Zion", 143),
    ("We Here Approach Thy", 54), ("We Lay Thee Softly Down", 100),
    ("We Thank Thee, Gracious", 280), ("We Thank Thee, O God, For a", 298),
    ("We're Not Ashamed to Own", 22), ("We're Proud of Utah", 324),
    ("What Glorious Scenes Mine", 6), ("What, Though the Gentiles", 255),
    ("What Was Witnessed in the", 52), ("What Voice Salutes", 226),
    ("When Christ Was Born", 346), ("When Dark and Drear", 210),
    ("When God's Own People Stand", 339), ("When Earth in Bondage Long", 224),
    ("When First the Glorious", 90), ("When Joseph Saw His", 204),
    ("When Restless On My Bed", 197), ("When Shall We All Meet", 179),
    ("When Sickness Clouds", 269), ("When Time Shall Be No More", 148),
    ("Where the Voice of Friendship", 239), ("While of These Emblems", 12),
    ("While of These Emblems", 367), ("Who Are These Arrayed", 248),
    ("Why Should I Falter—O", 312), ("Wintry Day, Descending", 368),
    ("With All the Power of Heart", 74), ("With Joy We Own Thy", 285),
    ("With One Accord, We'll Sing", 417), ("Wrinkled Brow of Time", 350),
    ("Ye Children of Our God", 156), ("Ye Chosen Twelve, to You", 317),
    ("Ye Elders of Israel", 307), ("Ye Gentile Nations, Cease", 108),
    ("Ye Ransomed of Our God", 123), ("Ye Simple Souls Who Stray", 155),
    ("Ye Sons of Men, A Feeble Race", 164), ("Ye Who Are Called to Labor", 358),
    ("Ye Wondering Nations, Now", 181), ("Yes, My Native Land, I Love", 106),
    ("Your Sweet Little Rosebud", 71),
    ("Zion Arise! the Dark Clouds", 259), ("Zion Prospers, All is Well", 124),
    ("Zion Stands With Hills", 387), ("Zion's Children Sing for Joy", 401),
    ("Our God, We Raise to Thee", 419),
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

out_path = os.path.join(HERE, 'song-maps', '008-latter-day-saint-hymns.txt')
with open(out_path, 'w', encoding='utf-8') as f:
    for song_no, title, start_idx, end_idx in rows:
        f.write(f"{song_no}|{title.replace('|', '/')}|—|{start_idx}|{end_idx}\n")

print(f'Wrote {len(rows)} songs to {out_path}')
for r in rows[:5]:
    print(r)
print('...')
for r in rows[-5:]:
    print(r)
