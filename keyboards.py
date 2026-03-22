from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
)
from skills_data import SKILL_TREE, BACKGROUNDS, CLOTHING_SLOTS


# ─── Creation flow ──────────────────────────────────────────────────────────

def kb_language() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🇷🇺 Русский",  callback_data="lang_ru"),
        InlineKeyboardButton(text="🇬🇧 English",  callback_data="lang_en"),
    ]])


def kb_backgrounds(lang: str) -> InlineKeyboardMarkup:
    rows = []
    for key, bg in BACKGROUNDS.items():
        name = bg["name"][lang]
        desc = bg["desc"][lang]
        rows.append([InlineKeyboardButton(
            text=f"{bg['icon']} {name} — {desc}",
            callback_data=f"bg_{key}",
        )])
    rnd = "🎲 Случайный" if lang == "ru" else "🎲 Random"
    rows.append([InlineKeyboardButton(text=rnd, callback_data="bg_random")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_confirm(lang: str) -> InlineKeyboardMarkup:
    yes = "✅ Начать" if lang == "ru" else "✅ Start"
    no  = "🔄 Заново" if lang == "ru" else "🔄 Restart"
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=yes, callback_data="char_confirm"),
        InlineKeyboardButton(text=no,  callback_data="char_restart"),
    ]])


# ─── Game keyboard (persistent bottom bar) ──────────────────────────────────

def kb_game(lang: str) -> ReplyKeyboardMarkup:
    if lang == "ru":
        rows = [
            [KeyboardButton(text="📋 Меню"),      KeyboardButton(text="📍 Где я?")],
            [KeyboardButton(text="💰 Деньги"),    KeyboardButton(text="❤️ Статус")],
        ]
    else:
        rows = [
            [KeyboardButton(text="📋 Menu"),       KeyboardButton(text="📍 Where am I?")],
            [KeyboardButton(text="💰 Money"),       KeyboardButton(text="❤️ Status")],
        ]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


# ─── Main menu ──────────────────────────────────────────────────────────────

def kb_main_menu(lang: str) -> InlineKeyboardMarkup:
    if lang == "ru":
        rows = [
            [InlineKeyboardButton(text="👤 Персонаж",  callback_data="menu_character"),
             InlineKeyboardButton(text="⚔️ Навыки",    callback_data="menu_skills")],
            [InlineKeyboardButton(text="🎒 Инвентарь", callback_data="menu_inventory"),
             InlineKeyboardButton(text="👗 Одежда",    callback_data="menu_clothing")],
            [InlineKeyboardButton(text="📖 История",   callback_data="menu_story"),
             InlineKeyboardButton(text="✖ Закрыть",    callback_data="menu_close")],
        ]
    else:
        rows = [
            [InlineKeyboardButton(text="👤 Character",  callback_data="menu_character"),
             InlineKeyboardButton(text="⚔️ Skills",     callback_data="menu_skills")],
            [InlineKeyboardButton(text="🎒 Inventory",  callback_data="menu_inventory"),
             InlineKeyboardButton(text="👗 Clothing",   callback_data="menu_clothing")],
            [InlineKeyboardButton(text="📖 Story",      callback_data="menu_story"),
             InlineKeyboardButton(text="✖ Close",       callback_data="menu_close")],
        ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_back(lang: str, target: str = "menu_back") -> InlineKeyboardMarkup:
    label = "◀ Назад" if lang == "ru" else "◀ Back"
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=label, callback_data=target),
    ]])


# ─── Skills ─────────────────────────────────────────────────────────────────

def kb_skill_branches(lang: str, sp: int) -> InlineKeyboardMarkup:
    rows = []
    for key, branch in SKILL_TREE.items():
        rows.append([InlineKeyboardButton(
            text=f"{branch['icon']} {branch['name'][lang]}",
            callback_data=f"sbranch_{key}",
        )])
    sp_label = f"💎 {sp} SP"
    back_label = "◀ Назад" if lang == "ru" else "◀ Back"
    rows.append([
        InlineKeyboardButton(text=sp_label,    callback_data="skills_sp_info"),
        InlineKeyboardButton(text=back_label,  callback_data="menu_back"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_branch_skills(branch_key: str, char: dict) -> InlineKeyboardMarkup:
    lang = char.get("language", "ru")
    branch = SKILL_TREE[branch_key]
    rows = []

    for sk, sv in branch["skills"].items():
        lvl = char["skills"].get(sk, 0)
        max_l = sv.get("max_level", 10)
        name  = sv["name"][lang]
        icon  = sv["icon"]
        can_up = lvl < max_l and char["skill_points"] > 0
        suffix = " ＋" if can_up else ""
        rows.append([InlineKeyboardButton(
            text=f"{icon} {name}  [{lvl}/{max_l}]{suffix}",
            callback_data=f"skillup_{sk}",
        )])

        # sub-skills if parent ≥ 3
        if lvl >= 3:
            for ssk, ssv in sv.get("sub_skills", {}).items():
                slvl  = char["skills"].get(ssk, 0)
                smax  = ssv.get("max_level", 5)
                sname = ssv["name"][lang]
                sicon = ssv["icon"]
                s_up  = slvl < smax and char["skill_points"] > 0
                s_suf = " ＋" if s_up else ""
                rows.append([InlineKeyboardButton(
                    text=f"  ↳ {sicon} {sname}  [{slvl}/{smax}]{s_suf}",
                    callback_data=f"skillup_{ssk}",
                )])

    back = "◀ Назад" if lang == "ru" else "◀ Back"
    rows.append([InlineKeyboardButton(text=back, callback_data="menu_skills")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ─── Inventory ──────────────────────────────────────────────────────────────

def kb_inventory(char: dict) -> InlineKeyboardMarkup:
    lang = char.get("language", "ru")
    rows = []
    inv = char.get("inventory", [])

    if not inv:
        empty = "[ пусто ]" if lang == "ru" else "[ empty ]"
        rows.append([InlineKeyboardButton(text=empty, callback_data="inv_noop")])
    else:
        for item in inv[:12]:
            eq = " ✓" if item.get("equipped") else ""
            rows.append([InlineKeyboardButton(
                text=f"{item['name']}  ×{item['quantity']}{eq}",
                callback_data=f"inv_{item['id']}",
            )])

    back = "◀ Назад" if lang == "ru" else "◀ Back"
    rows.append([InlineKeyboardButton(text=back, callback_data="menu_back")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def kb_item_actions(item: dict, lang: str) -> InlineKeyboardMarkup:
    rows = []
    if item.get("equipped"):
        label = "↩ Снять" if lang == "ru" else "↩ Unequip"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"item_unequip_{item['id']}")])
    else:
        label = "✓ Надеть" if lang == "ru" else "✓ Equip"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"item_equip_{item['id']}")])
    drop = "🗑 Выбросить" if lang == "ru" else "🗑 Drop"
    back = "◀ Назад" if lang == "ru" else "◀ Back"
    rows.append([InlineKeyboardButton(text=drop, callback_data=f"item_drop_{item['id']}")])
    rows.append([InlineKeyboardButton(text=back, callback_data="menu_inventory")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ─── Clothing ───────────────────────────────────────────────────────────────

def kb_clothing(char: dict) -> InlineKeyboardMarkup:
    lang = char.get("language", "ru")
    clothing = char.get("clothing", {})
    rows = []

    for slot, meta in CLOTHING_SLOTS.items():
        icon  = meta["icon"]
        label = meta["name"][lang]
        item  = clothing.get(slot) or "—"
        rows.append([InlineKeyboardButton(
            text=f"{icon} {label}: {item}",
            callback_data=f"cloth_{slot}",
        )])

    back = "◀ Назад" if lang == "ru" else "◀ Back"
    rows.append([InlineKeyboardButton(text=back, callback_data="menu_back")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
