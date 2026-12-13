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
        {"nama": "Basilisk Reptile", "hp": 450, "hp_max": 450, "attack": 35, "gold": 120, "sprite": "monster19.png"}
    ],
}

SOAL_PER_LEVEL = {
    1: [
        {"soal": "27 + 18 = ?", "jawaban": 45},
        {"soal": "73 - 29 = ?", "jawaban": 44},
        {"soal": "56 + 37 = ?", "jawaban": 93},
    ],
    2: [
        {"soal": "14 x 6 = ?", "jawaban": 84},
        {"soal": "125 - 48 = ?", "jawaban": 77},
        {"soal": "36 + 27 = ?", "jawaban": 63},
        {"soal": "18 x 7 = ?", "jawaban": 126},
    ],
    3: [
        {"soal": "144 : 12 = ?", "jawaban": 12},
        {"soal": "225 : 15 = ?", "jawaban": 15},
        {"soal": "48 x 7 = ?", "jawaban": 336},
        {"soal": "350 - 175 = ?", "jawaban": 175},
        {"soal": "128 + 96 = ?", "jawaban": 224},
    ],
    4: [
        {"soal": "7^2 = ?", "jawaban": 49},
        {"soal": "4^3 = ?", "jawaban": 64},
        {"soal": "2^6 = ?", "jawaban": 64},
        {"soal": "9^2 = ?", "jawaban": 81},
        {"soal": "3^4 = ?", "jawaban": 81},
        {"soal": "5^3 = ?", "jawaban": 125},
    ],
    5: [
        {
            "soal": "(144 : 12) + (3 ^ 3 x 2) - 10 = ?",
            "jawaban": 56,
        },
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