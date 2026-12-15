import random
from data_soal import MUSUH_PER_LEVEL, NAMA_AREA_LEVEL, MAX_LEVEL

TARGET_KILL_LEVEL = {
    1: 3,
    2: 4,
    3: 5,
    4: 6,
    5: 1,
}


def buat_antrean_musuh(level):
    antrean = [monster.copy() for monster in MUSUH_PER_LEVEL[level]]
    random.shuffle(antrean)
    return antrean


def ambil_musuh(level, antrean=None):
    if antrean:
        return antrean.pop(0)
    daftar_monster = MUSUH_PER_LEVEL[level]
    return random.choice(daftar_monster).copy()


def proses_serang(player, musuh, jawaban_user, kunci_jawaban):
    player.setdefault("kill_level", 0)
    player.setdefault("menang", False)
    logs = []
    is_boss = bool(musuh.get("is_boss"))

    if jawaban_user == kunci_jawaban:
        dmg_player = kunci_jawaban
        musuh["hp"] -= dmg_player
        logs.append(f"✅ Benar! Jawaban = {kunci_jawaban}")
        logs.append(f">> Kamu menyerang {musuh['nama']} sebesar {dmg_player} DMG!")
    else:
        logs.append(f"❌ Salah! Jawaban yang benar = {kunci_jawaban}. Meleset!")
        if is_boss:
            logs.append(f"🔥 {musuh['nama']} murka dan menyerang balik lebih keras!")

    if musuh["hp"] <= 0:
        musuh["hp"] = 0
        player["gold"] += musuh["gold"]
        player["kill"] += 1
        player["kill_level"] += 1
        logs.append(f"🎉 {musuh['nama']} kalah! +{musuh['gold']} Gold.")

        target_level = TARGET_KILL_LEVEL.get(player["level"], 1)

        if player["kill_level"] >= target_level:
            if player["level"] < MAX_LEVEL:
                player["level"] += 1
                player["kill_level"] = 0
                player["hp_max"] += 25
                player["hp"] = min(player["hp_max"], player["hp"] + 30)
                logs.append(
                    f"⭐ NAIK KE {NAMA_AREA_LEVEL[player['level']]}! (+25 Max HP, +30 HP)"
                )
            else:
                player["menang"] = True
                logs.append("🏆 SELAMAT! Boss Terakhir kalah, game tamat!")
                return "tamat", logs

        return "menang", logs

    serangan_mentah = musuh["attack"] + random.randint(-2, 2)
    if is_boss and jawaban_user != kunci_jawaban:
        serangan_mentah = int(round(serangan_mentah * 1.5))
    dmg_musuh = max(1, serangan_mentah - player["defense"])
    player["hp"] -= dmg_musuh
    logs.append(f"<< {musuh['nama']} balas menyerang {dmg_musuh} DMG!")

    if player["hp"] <= 0:
        player["hp"] = 0
        logs.append("💀 HP habis... GAME OVER!")
        return "kalah", logs

    return "lanjut", logs


def pakai_potion(player):
    if player.get("menang"):
        return False, "Permainan sudah tamat!"
    if player["hp"] <= 0:
        return False, "Kamu sudah gugur!"
    if player["hp"] >= player["hp_max"]:
        return False, "HP kamu sudah penuh!"
    if player["potion"] <= 0:
        return False, "Stok Potion habis! Beli di toko dulu."

    player["potion"] -= 1
    player["hp"] = min(player["hp_max"], player["hp"] + 50)
    return True, f"🧪 Pakai Potion (+50 HP). HP: {player['hp']}/{player['hp_max']}"


def beli_potion(player):
    if player["gold"] >= 30:
        player["gold"] -= 30
        player["potion"] += 1
        return True, "🛒 Beli 1 Potion (-30 Gold)."
    return False, "Gold kurang! Butuh 30 Gold untuk Potion."


def upgrade_armor(player):
    if player["gold"] >= 35:
        player["gold"] -= 35
        player["defense"] += 3
        return True, f"🛡️ Upgrade Armor! DEF jadi {player['defense']}."
    return False, "Gold kurang! Butuh 35 Gold untuk Armor."
