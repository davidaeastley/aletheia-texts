# Builds a real song map for the 1889 "Latter-day Saints' Psalmody" by
# reading every page of the scan directly (no back-of-book index gives
# page/scan numbers -- its "General Index of Tunes" only cross-references
# tune name to hymn number and to page numbers in OTHER hymnals). Each
# piece prints its own "No. X  TITLE" header, usually several per page in
# the short-meter section and one per page (or spanning several pages) in
# the longer-meter sections toward the end. Start indices were read off a
# set of full-page contact sheets (make-contact-sheets.py, CROP_FRAC=1.0)
# covering all 300 pages. All 330 numbered pieces were found with no gaps;
# the back matter (General Index of Tunes, Metrical Index, Index to First
# Lines) starts at scan idx 289.
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# (number, title, start_idx)
entries = [
    (1, "Animation", 11), (2, "Assurance", 12), (3, "Advent", 13),
    (4, "Adoration", 14), (5, "Appleton", 14), (6, "Albion", 15),
    (7, "Abram", 16), (8, "Alman", 16), (9, "Arion", 17), (10, "Aloha", 18),
    (11, "Antigua", 18), (12, "Alfred", 19), (13, "Bethlehem", 20),
    (14, "Brentford", 20), (15, "Bradford", 21), (16, "Beulah", 22),
    (17, "Bereavement", 22), (18, "Brigham", 23), (19, "Bryant", 24),
    (20, "Communion", 24), (21, "China", 25), (22, "Devotion", 26),
    (23, "Emery", 26), (24, "Eden", 27), (25, "Edwinston", 28),
    (26, "Eternity", 28), (27, "Faith", 29), (28, "Freedom", 30),
    (29, "Gethsemane", 30), (30, "Gabriel", 31), (31, "Harvest", 32),
    (32, "Heber", 32), (33, "Hudson", 33), (34, "Hyrum", 34),
    (35, "Harmony", 35), (36, "Hosannah", 36), (37, "Heavenly Home", 36),
    (38, "Israel", 37), (39, "Irene", 38), (40, "Immanuel", 38),
    (41, "Jacob", 39), (42, "Java", 40), (43, "Jonathan", 40),
    (44, "Jeanette", 41), (45, "Joseph", 42), (46, "Kindness", 42),
    (47, "Kimball", 43), (48, "Light Divine", 44), (49, "Lehi", 44),
    (50, "Lowell", 45), (51, "Meditation", 46), (52, "Memory", 46),
    (53, "Mother", 47), (54, "Melody", 48), (55, "Malachi", 48),
    (56, "Offering", 49), (57, "Old Hundred", 50), (58, "Peru", 50),
    (59, "Peter", 51), (60, "Parley", 52), (61, "Preparation", 52),
    (62, "Paris", 53), (63, "Quietude", 54), (64, "Restoration", 54),
    (65, "Reverence", 55), (66, "Redeemer", 56), (67, "Redemption", 56),
    (68, "Relief", 57), (69, "Reliance", 58), (70, "St. George", 58),
    (71, "Sacrament", 59), (72, "Salvation", 60), (73, "Sanctity", 60),
    (74, "St. John", 61), (75, "Solitude", 62), (76, "Samson", 62),
    (77, "Salutation", 63), (78, "Strength", 64), (79, "Stella", 64),
    (80, "Truth", 65), (81, "Taylor", 65), (82, "Vernon", 66),
    (83, "Wellsville", 67), (84, "Willard", 68), (85, "Windsor", 68),
    (86, "W. X. L. M.", 69), (87, "Zachariah", 70), (88, "Eucharist", 70),
    (89, "Carthage", 72), (90, "Comfort", 73), (91, "Inspiration", 74),
    (92, "Judah", 75), (93, "Jordan", 76), (94, "Praise", 77),
    (95, "Protection", 78), (96, "Providence", 79), (97, "Reflection", 80),
    (98, "Justice", 81), (99, "Alicia", 82), (100, "Arizona", 82),
    (101, "Atlantic", 83), (102, "Benediction", 84), (103, "Bedford", 84),
    (104, "Cecil", 85), (105, "Courage", 86), (106, "Cannon", 87),
    (107, "Cowper", 88), (108, "Chorister", 88), (109, "Charity", 89),
    (110, "Confirmation", 90), (111, "Calvary", 90), (112, "Contrition", 91),
    (113, "Creation", 92), (114, "Downham", 92), (115, "Dorcas", 93),
    (116, "Dedication", 94), (117, "Ebenezer", 94), (118, "Enoch", 95),
    (119, "Forgiveness", 96), (120, "Fortitude", 96), (121, "Friendship", 97),
    (122, "Festival", 98), (123, "Good Tidings", 98), (124, "Gratitude", 99),
    (125, "Harold", 100), (126, "Hannah", 101), (127, "Hope", 102),
    (128, "Horeb", 102), (129, "Home", 103), (130, "Hartford", 104),
    (131, "Incarnation", 104), (132, "Invocation", 105), (133, "Lavinia", 106),
    (134, "Mount Zion", 106), (135, "Memorium", 109), (136, "Mormon", 109),
    (137, "Maggie", 110), (138, "Mercy", 110), (139, "Norway", 111),
    (140, "New Year", 112), (141, "Nephi", 112), (142, "Obedience", 113),
    (143, "Oakley", 114), (144, "Pratt", 114), (145, "Prayer", 115),
    (146, "Promise", 116), (147, "Piety", 117), (148, "Patience", 118),
    (149, "Quebec", 118), (150, "Resurrection", 119), (151, "Russell", 120),
    (152, "Solomon", 120), (153, "St. Ann", 121), (154, "Sarah", 122),
    (155, "Trinity", 122), (156, "Thatcher", 123), (157, "Tribute", 124),
    (158, "Union", 124), (159, "Veneration", 125), (160, "Worship", 126),
    (161, "Zion's Hill", 126), (162, "Zina", 128), (163, "Adoption", 128),
    (164, "Blessing", 130), (165, "Eliza", 131), (166, "Farewell", 132),
    (167, "Lyon", 133), (168, "Majesty", 134), (169, "Missionary", 135),
    (170, "Old Trafford", 136), (171, "Selah", 137), (172, "Utopia", 138),
    (173, "Atonement", 139), (174, "Agnes", 139), (175, "Alpha", 140),
    (176, "Bishop", 140), (177, "Confidence", 141), (178, "Gardner", 142),
    (179, "Grace", 142), (180, "Peace", 143), (181, "Reunion", 144),
    (182, "Saturn", 145), (183, "St. Helens", 146), (184, "Unity", 146),
    (185, "Watts", 147), (186, "Martha", 148), (187, "Cumorah", 149),
    (188, "Celebration", 150), (189, "Covenant", 151), (190, "Compassion", 152),
    (191, "Divinity", 152), (192, "Deseret", 153), (193, "Felicity", 154),
    (194, "Greeting", 155), (195, "Gladness", 156), (196, "Rapture", 157),
    (197, "Sanford", 158), (198, "Triumph", 158), (199, "Warning", 159),
    (200, "Woodruff", 160), (201, "Acacia", 161), (202, "Azalia", 162),
    (203, "Benson", 163), (204, "Caleb", 163), (205, "Deliverance", 164),
    (206, "Eyra", 164), (207, "Flora", 165), (208, "Ada", 166),
    (209, "Ascription", 167), (210, "Burton", 168), (211, "Finsley", 169),
    (212, "Georgia", 169), (213, "Testimony", 170), (214, "Adora", 171),
    (215, "Bountiful", 172), (216, "David", 172), (217, "Gospel Light", 173),
    (218, "Humility", 174), (219, "Jed", 175), (220, "Laura", 175),
    (221, "Minstrel", 176), (222, "Rachel", 177), (223, "Raymond", 178),
    (224, "Springville", 178), (225, "Salem", 179), (226, "Serenity", 180),
    (227, "Standard", 180), (228, "Tamar", 182), (229, "Transport", 183),
    (230, "Watchman", 183), (231, "Zion", 184), (232, "Joyful Sound", 185),
    (233, "Revelation", 186), (234, "Splendor", 187), (235, "Adieu", 188),
    (236, "Gloaming", 189), (237, "Gospel", 190), (238, "Gathering", 191),
    (239, "Herald", 191), (240, "Invitation", 192), (241, "Petition", 192),
    (242, "Quincy", 193), (243, "Ruth", 194), (244, "Safety", 194),
    (245, "Edgeware", 195), (246, "Tancie", 196), (247, "Wooburn", 196),
    (248, "Amphion", 198), (249, "Adina", 199), (250, "Dimick", 200),
    (251, "Elijah", 201), (252, "Kolob", 202), (253, "Morgan", 203),
    (254, "Omega", 204), (255, "Supplication", 205), (256, "Sweet Rest", 206),
    (257, "Samoa", 207), (258, "Teasdale", 208), (259, "Victory", 209),
    (260, "Vesper", 210), (261, "America", 210), (262, "Wales", 211),
    (263, "Glory", 212), (264, "Manti", 213), (265, "New Hope", 214),
    (266, "Rest", 215), (267, "Wasatch", 216), (268, "Weber", 217),
    (269, "Ballo", 218), (270, "Eva", 219), (271, "Fowler", 221),
    (272, "Penrose", 222), (273, "Temple", 224), (274, "Assembly", 225),
    (275, "Elsinore", 227), (276, "Phelps", 229), (277, "Brightness", 230),
    (278, "Martyr", 231), (279, "Viva", 232), (280, "Wynona", 234),
    (281, "Babylon", 236), (282, "Fidelity", 237), (283, "Goshen", 238),
    (284, "Lyman", 238), (285, "Leone", 240), (286, "Sweet Home", 240),
    (287, "Sadness", 242), (288, "Zephyr", 242), (289, "Marion", 243),
    (290, "Wilford", 244), (291, "Yates", 244), (292, "Gray", 245),
    (293, "Vigilance", 246), (294, "Roxie", 246), (295, "Ure", 247),
    (296, "Bellienall", 248), (297, "Repose", 249), (298, "Kirtland", 250),
    (299, "Alpine", 250), (300, "Adam", 252), (301, "Caldwell", 252),
    (302, "Cheltenham", 254), (303, "Clayton", 255), (304, "Dawning", 256),
    (305, "Davenport", 258), (306, "Evan", 259), (307, "Erastus", 260),
    (308, "Ezra", 261), (309, "Far-West", 262), (310, "Glendale", 263),
    (311, "Grantsville", 264), (312, "Jaques", 265), (313, "Joshua", 266),
    (314, "Joseph the Seer", 267), (315, "Liberty", 270), (316, "Lucas", 271),
    (317, "Michael", 272), (318, "Naisbitt", 273), (319, "New Salem", 275),
    (320, "Palmer", 276), (321, "Paradise", 277), (322, "Fran", 278),
    (323, "Preston", 280), (324, "Patten", 281), (325, "Rally", 282),
    (326, "Salford New", 284), (327, "Winter Quarters", 285),
    (328, "Willes", 286), (329, "Lamentation", 287), (330, "Elliot", 288),
]
BODY_END_IDX = 288  # last music page; 289+ is the index back matter

rows = []
for i, (num, title, start_idx) in enumerate(entries):
    end_idx = (entries[i + 1][2] - 1) if i + 1 < len(entries) else BODY_END_IDX
    if end_idx < start_idx:
        end_idx = start_idx
    rows.append((num, title, start_idx, end_idx))

out_path = os.path.join(HERE, 'song-maps', '006-latter-day-saints-psalmody.txt')
with open(out_path, 'w', encoding='utf-8') as f:
    for num, title, start_idx, end_idx in rows:
        f.write(f"{num}|{title.replace('|', '/')}|—|{start_idx}|{end_idx}\n")

print(f'Wrote {len(rows)} songs to {out_path}')
for r in rows[:5]:
    print(r)
print('...')
for r in rows[-5:]:
    print(r)
