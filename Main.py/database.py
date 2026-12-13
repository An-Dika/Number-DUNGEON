import csv
import hashlib
import os
from datetime import datetime

ACCOUNTS_FILE = "accounts.csv"
ACTIVITIES_FILE = "activities.csv"

ACCOUNTS_HEADERS = [
    "user_id", "username", "password_hash", "salt",
    "created_at", "level", "score", "hp", "updated_at"
]
ACTIVITIES_HEADERS = [
    "activity_id", "user_id", "username", "level", "score", "played_at"
]


# =========================
# INISIALISASI FILE CSV
# =========================
def init_db():
    """Membuat file CSV dengan header jika belum ada."""
    if not os.path.exists(ACCOUNTS_FILE):
        with open(ACCOUNTS_FILE, mode="w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(ACCOUNTS_HEADERS)

    if not os.path.exists(ACTIVITIES_FILE):
        with open(ACTIVITIES_FILE, mode="w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(ACTIVITIES_HEADERS)


def _read_accounts():
    init_db()
    with open(ACCOUNTS_FILE, mode="r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _write_accounts(rows):
    with open(ACCOUNTS_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ACCOUNTS_HEADERS)
        writer.writeheader()
        writer.writerows(rows)


def _read_activities():
    init_db()
    with open(ACTIVITIES_FILE, mode="r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# =========================
# HASH PASSWORD
# =========================
def _hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000
    ).hex()


# =========================
# SIGN UP
# =========================
def register_user(username, password):
    username = username.strip()

    if len(username) < 3:
        return False, "Username minimal 3 karakter"
    if len(username) > 20:
        return False, "Username maksimal 20 karakter"
    if len(password) < 6:
        return False, "Password minimal 6 karakter"

    accounts = _read_accounts()
    if any(acc["username"] == username for acc in accounts):
        return False, "Username sudah dipakai"

    new_id = max([int(acc["user_id"]) for acc in accounts], default=0) + 1
    salt = os.urandom(16).hex()
    password_hash = _hash_password(password, salt)
    now = datetime.now().isoformat(timespec="seconds")

    accounts.append({
        "user_id": new_id,
        "username": username,
        "password_hash": password_hash,
        "salt": salt,
        "created_at": now,
        "level": 1,
        "score": 0,
        "hp": 100,
        "updated_at": now,
    })
    _write_accounts(accounts)
    return True, "Akun berhasil dibuat"


# =========================
# SIGN IN
# =========================
def login_user(username, password):
    username = username.strip()
    accounts = _read_accounts()

    for acc in accounts:
        if acc["username"] == username:
            if _hash_password(password, acc["salt"]) != acc["password_hash"]:
                return False, "Password salah", None
            return True, "Login berhasil", int(acc["user_id"])

    return False, "Username tidak ditemukan", None


# =========================
# PROGRESS PEMAIN
# =========================
def get_progress(user_id):
    accounts = _read_accounts()
    for acc in accounts:
        if int(acc["user_id"]) == int(user_id):
            return {
                "level": int(acc["level"]),
                "score": int(acc["score"]),
                "hp": int(acc["hp"]),
            }
    return None


def save_progress(user_id, level, score, hp):
    now = datetime.now().isoformat(timespec="seconds")
    accounts = _read_accounts()
    for acc in accounts:
        if int(acc["user_id"]) == int(user_id):
            acc["level"] = int(level)
            acc["score"] = int(score)
            acc["hp"] = int(hp)
            acc["updated_at"] = now
            break
    _write_accounts(accounts)


# =========================
# RIWAYAT SKOR & LEADERBOARD
# =========================
def add_score(user_id, score, level):
    accounts = _read_accounts()
    username = next(
        (acc["username"] for acc in accounts if int(acc["user_id"]) == int(user_id)),
        "unknown"
    )
    activities = _read_activities()
    new_act_id = max([int(a["activity_id"]) for a in activities], default=0) + 1
    now = datetime.now().isoformat(timespec="seconds")

    with open(ACTIVITIES_FILE, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=ACTIVITIES_HEADERS)
        writer.writerow({
            "activity_id": new_act_id,
            "user_id": int(user_id),
            "username": username,
            "level": int(level),
            "score": int(score),
            "played_at": now,
        })


def get_leaderboard(limit=10):
    activities = _read_activities()
    best = {}

    for act in activities:
        uname = act["username"]
        sc = int(act["score"])
        lv = int(act["level"])
        if uname not in best:
            best[uname] = {"username": uname, "best_score": sc, "best_level": lv}
        else:
            best[uname]["best_score"] = max(best[uname]["best_score"], sc)
            best[uname]["best_level"] = max(best[uname]["best_level"], lv)

    sorted_lb = sorted(best.values(), key=lambda x: x["best_score"], reverse=True)
    return sorted_lb[:limit]


def reset_progress(user_id):
    save_progress(user_id, level=1, score=0, hp=100)


def selesaikan_permainan(user_id, score, level):
    add_score(user_id, score, level)
    reset_progress(user_id)