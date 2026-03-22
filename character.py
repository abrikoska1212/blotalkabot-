import json
import os
import random
from datetime import datetime
from config import SAVES_DIR
from skills_data import SKILL_TREE, BACKGROUNDS, CLOTHING_SLOTS, SKILL_MAP


# ─── Paths ─────────────────────────────────────────────────────────────────

def save_dir(user_id: int) -> str:
    path = os.path.join(SAVES_DIR, str(user_id))
    os.makedirs(path, exist_ok=True)
    return path

def char_path(user_id: int) -> str:
    return os.path.join(save_dir(user_id), "character.json")

def character_exists(user_id: int) -> bool:
    return os.path.exists(char_path(user_id))


# ─── Load / Save ────────────────────────────────────────────────────────────

def load_character(user_id: int) -> dict:
    with open(char_path(user_id), "r", encoding="utf-8") as f:
        return json.load(f)

def save_character(user_id: int, char: dict):
    with open(char_path(user_id), "w", encoding="utf-8") as f:
        json.dump(char, f, ensure_ascii=False, indent=2)


# ─── Create ─────────────────────────────────────────────────────────────────

def create_new_character(name: str, age: int, background: str,
                         location: str, language: str = "ru") -> dict:
    bg = BACKGROUNDS[background]

    # init all skills at 0
    skills = {}
    for bv in SKILL_TREE.values():
        for sk, sv in bv["skills"].items():
            skills[sk] = 0
            for ssk in sv.get("sub_skills", {}):
                skills[ssk] = 0

    # apply background bonuses
    for skill, bonus in bg["bonuses"].items():
        if skill in skills:
            skills[skill] = bonus

    # starting inventory
    inventory = []
    for item_name in bg["starting_items"]:
        qty = 1
        if " x" in item_name:
            parts = item_name.rsplit(" x", 1)
            item_name = parts[0]
            try:
                qty = int(parts[1])
            except ValueError:
                pass
        inventory.append({
            "id": f"item_{random.randint(10000, 99999)}",
            "name": item_name,
            "type": "misc",
            "quantity": qty,
            "equipped": False,
            "description": "",
        })

    clothing = {slot: None for slot in CLOTHING_SLOTS}

    return {
        "name": name,
        "age": age,
        "background": background,
        "location": location,
        "language": language,
        "created_at": datetime.now().isoformat(),

        # progression
        "level": 1,
        "xp": 0,
        "xp_to_next": 100,
        "skill_points": 5,

        # vitals
        "health": 100,
        "max_health": 100,
        "energy": 100,
        "max_energy": 100,
        "mood": 70,
        "hunger": 80,

        # resources
        "money": bg["starting_money"],
        "reputation": 0,

        "skills": skills,
        "inventory": inventory,
        "clothing": clothing,

        # meta
        "message_count": 0,
        "total_xp": 0,
    }


def random_character(language: str = "ru") -> tuple:
    names_ru = ["Алексей", "Дмитрий", "Максим", "Иван", "Артём",
                "Мария", "Анна", "Екатерина", "Ольга", "Наталья",
                "Сергей", "Никита", "Андрей", "Кирилл", "Виктор"]
    names_en = ["Alex", "Mike", "Jake", "Sarah", "Emma",
                "Chris", "Ryan", "Kate", "Lisa", "Tom",
                "Jordan", "Casey", "Morgan", "Sam", "Drew"]
    cities_ru = ["Москва", "Санкт-Петербург", "Казань", "Екатеринбург",
                 "Новосибирск", "Краснодар", "Нижний Новгород"]
    cities_en = ["New York", "London", "Los Angeles", "Berlin",
                 "Toronto", "Sydney", "Chicago", "Madrid"]

    names = names_ru if language == "ru" else names_en
    cities = cities_ru if language == "ru" else cities_en
    return (
        random.choice(names),
        random.randint(18, 38),
        random.choice(list(BACKGROUNDS.keys())),
        random.choice(cities),
    )


# ─── Progression ────────────────────────────────────────────────────────────

def add_xp(char: dict, amount: int) -> list[str]:
    """Apply XP, handle level-ups. Returns list of level-up messages."""
    char["xp"] += amount
    char["total_xp"] = char.get("total_xp", 0) + amount
    messages = []

    while char["xp"] >= char["xp_to_next"]:
        char["xp"] -= char["xp_to_next"]
        char["level"] += 1
        char["skill_points"] += 3
        char["xp_to_next"] = int(char["xp_to_next"] * 1.4)
        char["max_health"] = min(200, char["max_health"] + 5)
        char["health"] = min(char["health"] + 20, char["max_health"])
        messages.append(
            f"Level Up! → {char['level']}\n+3 skill points"
        )

    return messages


def upgrade_skill(char: dict, skill_key: str) -> tuple[bool, str]:
    lang = char.get("language", "ru")

    if char["skill_points"] <= 0:
        return False, ("Недостаточно очков навыков!" if lang == "ru"
                       else "Not enough skill points!")

    entry = SKILL_MAP.get(skill_key)
    if not entry:
        return False, "Unknown skill"

    skill_data = entry["data"]

    # sub-skill: check parent level
    if entry["is_sub"]:
        parent_key = entry["parent"]
        parent_level = char["skills"].get(parent_key, 0)
        required = skill_data.get("unlock_parent", 3)
        if parent_level < required:
            parent_data = SKILL_MAP[parent_key]["data"]
            parent_name = parent_data["name"][lang]
            msg = (f"Нужен уровень {required} в «{parent_name}»!" if lang == "ru"
                   else f"Need level {required} in «{parent_name}»!")
            return False, msg

    max_level = skill_data.get("max_level", 10)
    current = char["skills"].get(skill_key, 0)

    if current >= max_level:
        return False, ("Максимальный уровень!" if lang == "ru" else "Already maxed!")

    char["skills"][skill_key] = current + 1
    char["skill_points"] -= 1
    skill_name = skill_data["name"][lang]
    return True, f"✅ {skill_name}: {current} → {current + 1}"


# ─── Summary for AI context ─────────────────────────────────────────────────

def character_summary(char: dict) -> str:
    lang = char.get("language", "ru")
    bg = BACKGROUNDS.get(char["background"], {})
    bg_name = bg.get("name", {}).get(lang, char["background"])

    # top non-zero skills
    skill_names = {}
    for bv in SKILL_TREE.values():
        for sk, sv in bv["skills"].items():
            skill_names[sk] = sv["name"][lang]
            for ssk, ssv in sv.get("sub_skills", {}).items():
                skill_names[ssk] = ssv["name"][lang]

    top = sorted(
        [(k, v) for k, v in char["skills"].items() if v > 0],
        key=lambda x: x[1], reverse=True
    )[:8]
    skills_str = ", ".join(f"{skill_names.get(k, k)} {v}" for k, v in top) or "—"

    inv = [i["name"] for i in char.get("inventory", [])[:6]]
    inv_str = ", ".join(inv) or "—"

    worn = [f"{s}: {item}" for s, item in char.get("clothing", {}).items() if item]
    worn_str = ", ".join(worn) or "—"

    cur = "₽" if lang == "ru" else "$"

    if lang == "ru":
        return (
            f"Персонаж: {char['name']}, {char['age']} лет, {bg_name}, г. {char['location']}\n"
            f"Уровень {char['level']} | HP {char['health']}/{char['max_health']} | "
            f"Энергия {char['energy']}/{char['max_energy']} | "
            f"Настроение {char['mood']}/100 | Голод {char['hunger']}/100\n"
            f"Деньги: {char['money']}{cur}\n"
            f"Навыки: {skills_str}\n"
            f"Инвентарь: {inv_str}\n"
            f"Одежда: {worn_str}"
        )
    else:
        return (
            f"Character: {char['name']}, age {char['age']}, {bg_name}, {char['location']}\n"
            f"Level {char['level']} | HP {char['health']}/{char['max_health']} | "
            f"Energy {char['energy']}/{char['max_energy']} | "
            f"Mood {char['mood']}/100 | Hunger {char['hunger']}/100\n"
            f"Money: {cur}{char['money']}\n"
            f"Skills: {skills_str}\n"
            f"Inventory: {inv_str}\n"
            f"Clothing: {worn_str}"
        )
