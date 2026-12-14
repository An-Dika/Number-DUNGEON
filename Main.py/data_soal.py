import random

MAX_LEVEL = 5

NAMA_AREA_LEVEL = {
    1: "Area 1: Greenwood Forest",
    2: "Area 2: Whispering Woods",
    3: "Area 3: Ruined Citadel",
    4: "Area 4: Volcanic Pass",
    5: "Area 5: Boss Arena",
}

# Menyematkan monster1.png s.d. monster22.png ke dalam level masing-masing
MUSUH_PER_LEVEL = {
    1: [
        {"nama": "Horned Goblin", "hp": 80, "hp_max": 80, "attack": 12, "gold": 20, "sprite": "monster1.png"},
        {"nama": "Forest Slime", "hp": 70, "hp_max": 70, "attack": 10, "gold": 18, "sprite": "monster2.png"},
        {"nama": "Wild Boar", "hp": 95, "hp_max": 95, "attack": 14, "gold": 25, "sprite": "monster3.png"},
    ],
    2: [
        {"nama": "Venom Wolf", "hp": 120, "hp_max": 120, "attack": 16, "gold": 30, "sprite": "monster4.png"},
        {"nama": "Skeletal Knight", "hp": 140, "hp_max": 140, "attack": 18, "gold": 35, "sprite": "monster5.png"},
        {"nama": "Shadow Stalker", "hp": 130, "hp_max": 130, "attack": 17, "gold": 32, "sprite": "monster6.png"},
        {"nama": "Magma Wyvern", "hp": 150, "hp_max": 150, "attack": 20, "gold": 40, "sprite": "monster7.png"},
    ],
    3: [
        {"nama": "Dark Knight", "hp": 200, "hp_max": 200, "attack": 22, "gold": 45, "sprite": "monster8.png"},
        {"nama": "Venom Arachnid", "hp": 180, "hp_max": 180, "attack": 20, "gold": 42, "sprite": "monster9.png"},
        {"nama": "Stone Gargoyle", "hp": 220, "hp_max": 220, "attack": 24, "gold": 50, "sprite": "monster10.png"},
        {"nama": "Flame Imp", "hp": 190, "hp_max": 190, "attack": 21, "gold": 48, "sprite": "monster11.png"},
        {"nama": "Crypt Ghoul", "hp": 210, "hp_max": 210, "attack": 23, "gold": 52, "sprite": "monster12.png"},
    ],
    4: [
        {"nama": "Horned Minotaur", "hp": 280, "hp_max": 280, "attack": 26, "gold": 65, "sprite": "monster13.png"},
        {"nama": "Frost Elemental", "hp": 290, "hp_max": 290, "attack": 27, "gold": 68, "sprite": "monster14.png"},
        {"nama": "Three-Headed Chimera", "hp": 310, "hp_max": 310, "attack": 29, "gold": 75, "sprite": "monster15.png"},
        {"nama": "Cyclops Brute", "hp": 300, "hp_max": 300, "attack": 28, "gold": 72, "sprite": "monster16.png"},
        {"nama": "Manticore Beast", "hp": 320, "hp_max": 320, "attack": 30, "gold": 80, "sprite": "monster17.png"},
        {"nama": "Lich Sorcerer", "hp": 330, "hp_max": 330, "attack": 32, "gold": 85, "sprite": "monster18.png"},
    ],
    5: [
        {"nama": "Infernal Dragon Boss", "hp": 750, "hp_max": 750, "attack": 40, "gold": 300, "sprite": "monster19.png", "is_boss": True}
    ],
}

SOAL_PER_LEVEL = {
    1: [
        {"soal": "27 + 18 = ?", "jawaban": 45},
        {"soal": "34 + 29 = ?", "jawaban": 63},
        {"soal": "48 + 25 = ?", "jawaban": 73},
        {"soal": "56 + 37 = ?", "jawaban": 93},
        {"soal": "42 + 39 = ?", "jawaban": 81},
        {"soal": "67 + 28 = ?", "jawaban": 95},
        {"soal": "19 + 36 = ?", "jawaban": 55},
        {"soal": "53 + 24 = ?", "jawaban": 77},
        {"soal": "38 + 46 = ?", "jawaban": 84},
        {"soal": "75 + 17 = ?", "jawaban": 92},
        {"soal": "26 + 43 = ?", "jawaban": 69},
        {"soal": "61 + 27 = ?", "jawaban": 88},
    ],
    2: [
        {"soal": "125 - 48 = ?", "jawaban": 77},
        {"soal": "94 - 37 = ?", "jawaban": 57},
        {"soal": "140 - 65 = ?", "jawaban": 75},
        {"soal": "112 - 46 = ?", "jawaban": 66},
        {"soal": "160 - 72 = ?", "jawaban": 88},
        {"soal": "135 - 59 = ?", "jawaban": 76},
        {"soal": "184 - 97 = ?", "jawaban": 87},
        {"soal": "205 - 112 = ?", "jawaban": 93},
        {"soal": "85 + 37 - 24 = ?", "jawaban": 98},
        {"soal": "150 - 63 + 18 = ?", "jawaban": 105},
        {"soal": "96 + 28 - 45 = ?", "jawaban": 79},
        {"soal": "130 - 44 + 26 = ?", "jawaban": 112},
    ],
    3: [
        {"soal": "14 x 6 = ?", "jawaban": 84},
        {"soal": "18 x 7 = ?", "jawaban": 126},
        {"soal": "24 x 5 = ?", "jawaban": 120},
        {"soal": "19 x 8 = ?", "jawaban": 152},
        {"soal": "27 x 4 = ?", "jawaban": 108},
        {"soal": "32 x 6 = ?", "jawaban": 192},
        {"soal": "15 x 9 = ?", "jawaban": 135},
        {"soal": "28 x 7 = ?", "jawaban": 196},
        {"soal": "(16 x 5) + 34 = ?", "jawaban": 114},
        {"soal": "(25 x 7) - 35 = ?", "jawaban": 140},
        {"soal": "(12 x 9) + 42 = ?", "jawaban": 150},
        {"soal": "(22 x 8) - 18 = ?", "jawaban": 158},
    ],
    4: [
        {"soal": "360 : 4 = ?", "jawaban": 90},
        {"soal": "420 : 6 = ?", "jawaban": 70},
        {"soal": "640 : 8 = ?", "jawaban": 80},
        {"soal": "675 : 5 = ?", "jawaban": 135},
        {"soal": "840 : 7 = ?", "jawaban": 120},
        {"soal": "765 : 5 = ?", "jawaban": 153},
        {"soal": "588 : 6 = ?", "jawaban": 98},
        {"soal": "(144 : 12) x 7 = ?", "jawaban": 84},
        {"soal": "(225 : 15) x 7 = ?", "jawaban": 105},
        {"soal": "(180 : 4) + 68 = ?", "jawaban": 113},
        {"soal": "(360 : 5) + 56 = ?", "jawaban": 128},
        {"soal": "(480 : 6) x 2 - 16 = ?", "jawaban": 144},
    ],
    5: [
        {"soal": "(144 : 12) + (4 ^ 3) - 8 = ?", "jawaban": 68},
        {"soal": "(5 ^ 2 x 4) - (18 : 3) + 12 = ?", "jawaban": 106},
        {"soal": "(8 ^ 2) + (15 x 2) - 14 = ?", "jawaban": 80},
        {"soal": "(6 ^ 2 x 3) - (84 : 7) = ?", "jawaban": 96},
        {"soal": "(5 ^ 3) - (16 x 3) + 18 = ?", "jawaban": 95},
        {"soal": "(2 ^ 6) + (96 : 8) x 3 = ?", "jawaban": 100},
        {"soal": "(18 x 7) - (7 ^ 2) + 25 = ?", "jawaban": 102},
        {"soal": "(3 ^ 4) + (135 : 9) x 2 = ?", "jawaban": 111},
        {"soal": "(12 ^ 2 : 6) + (9 x 8) - 11 = ?", "jawaban": 85},
        {"soal": "(7 ^ 2 x 2) - (108 : 9) + 28 = ?", "jawaban": 114},
        {"soal": "(4 ^ 3) + (11 x 4) - 18 = ?", "jawaban": 90},
        {"soal": "(9 ^ 2) + (160 : 8) x 2 - 9 = ?", "jawaban": 112},
    ],
}


def buat_antrean_soal(level):
    antrean = SOAL_PER_LEVEL[level].copy()
    random.shuffle(antrean)
    return antrean


def ambil_soal(level, antrean):
    if antrean:
        return antrean.pop(0)
    return None