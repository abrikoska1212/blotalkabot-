import random
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from character import (
    character_exists, load_character, save_character,
    create_new_character, random_character,
    add_xp, upgrade_skill, character_summary,
)
from memory import load_memory, add_message, update_summary, full_history
from ai_client import ai_response, ai_summary, ai_opening
from keyboards import (
    kb_language, kb_backgrounds, kb_confirm, kb_game, kb_main_menu, kb_back,
    kb_skill_branches, kb_branch_skills, kb_inventory, kb_item_actions, kb_clothing,
)
from skills_data import BACKGROUNDS, SKILL_TREE, CLOTHING_SLOTS, SKILL_MAP
from config import SUMMARY_EVERY

log = logging.getLogger(__name__)
router = Router()

MENU_BTNS_RU = {"📋 Меню", "📍 Где я?", "💰 Деньги", "❤️ Статус"}
MENU_BTNS_EN = {"📋 Menu", "📍 Where am I?", "💰 Money", "❤️ Status"}


# ═══════════════════════════════════════════════════════════════════════════════
# FSM States
# ═══════════════════════════════════════════════════════════════════════════════

class Create(StatesGroup):
    name     = State()
    age      = State()
    location = State()
    bg       = State()
    confirm  = State()

class Play(StatesGroup):
    game = State()

class WearCloth(StatesGroup):
    waiting = State()


# ═══════════════════════════════════════════════════════════════════════════════
# /start  /reset
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    uid = message.from_user.id
    await state.clear()

    if character_exists(uid):
        char = load_character(uid)
        lang = char.get("language", "ru")
        await state.set_state(Play.game)

        lvl_bar = bar(char["xp"], char["xp_to_next"], 10)
        if lang == "ru":
            text = (f"С возвращением, <b>{char['name']}</b>! 🎮\n"
                    f"Уровень {char['level']}  [{lvl_bar}]  {char['xp']}/{char['xp_to_next']} XP\n\n"
                    "Продолжаем с того места, где остановились...")
        else:
            text = (f"Welcome back, <b>{char['name']}</b>! 🎮\n"
                    f"Level {char['level']}  [{lvl_bar}]  {char['xp']}/{char['xp_to_next']} XP\n\n"
                    "Continuing where we left off...")
        await message.answer(text, parse_mode="HTML", reply_markup=kb_game(lang))
    else:
        await message.answer(
            "👋 <b>Real Life RPG</b>\n\nChoose your language / Выберите язык:",
            parse_mode="HTML",
            reply_markup=kb_language(),
        )


@router.message(Command("reset"))
async def cmd_reset(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🔄 Choose language / Выберите язык:",
        reply_markup=kb_language(),
    )


# ═══════════════════════════════════════════════════════════════════════════════
# Character creation
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data.startswith("lang_"))
async def cb_language(cb: CallbackQuery, state: FSMContext):
    lang = cb.data.split("_", 1)[1]
    await state.update_data(lang=lang)
    if lang == "ru":
        txt = "✍️ Введите <b>имя</b> вашего персонажа:"
    else:
        txt = "✍️ Enter your character's <b>name</b>:"
    await cb.message.edit_text(txt, parse_mode="HTML")
    await state.set_state(Create.name)
    await cb.answer()


@router.message(Create.name)
async def cr_name(message: Message, state: FSMContext):
    name = message.text.strip()
    data = await state.get_data()
    lang = data.get("lang", "ru")
    if not 2 <= len(name) <= 30:
        err = "Имя: 2–30 символов." if lang == "ru" else "Name: 2–30 characters."
        await message.answer(err); return
    await state.update_data(name=name)
    q = f"🎂 <b>{'Возраст' if lang == 'ru' else 'Age'}</b> (14–80):"
    await message.answer(q, parse_mode="HTML")
    await state.set_state(Create.age)


@router.message(Create.age)
async def cr_age(message: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    try:
        age = int(message.text.strip())
        assert 14 <= age <= 80
    except Exception:
        err = "Введите число от 14 до 80." if lang == "ru" else "Enter a number 14–80."
        await message.answer(err); return
    await state.update_data(age=age)
    q = f"🏙️ <b>{'Город' if lang == 'ru' else 'City'}</b>:"
    await message.answer(q, parse_mode="HTML")
    await state.set_state(Create.location)


@router.message(Create.location)
async def cr_location(message: Message, state: FSMContext):
    loc = message.text.strip()
    data = await state.get_data()
    lang = data.get("lang", "ru")
    if len(loc) < 2:
        await message.answer("?" ); return
    await state.update_data(location=loc)
    q = ("🎭 Выберите <b>предысторию</b>:" if lang == "ru"
         else "🎭 Choose your <b>background</b>:")
    await message.answer(q, parse_mode="HTML", reply_markup=kb_backgrounds(lang))
    await state.set_state(Create.bg)


@router.callback_query(Create.bg, F.data.startswith("bg_"))
async def cr_background(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    key  = cb.data[3:]

    if key == "random":
        rname, rage, rkey, rloc = random_character(lang)
        await state.update_data(name=rname, age=rage, location=rloc, background=rkey)
    else:
        await state.update_data(background=key)

    data = await state.get_data()
    bg   = BACKGROUNDS[data["background"]]
    bname = bg["name"][lang]
    bdesc = bg["desc"][lang]
    bonuses = " | ".join(f"+{v} {k}" for k, v in bg["bonuses"].items())
    items   = ", ".join(bg["starting_items"])
    cur     = "₽" if lang == "ru" else "$"

    if lang == "ru":
        txt = (f"<b>Ваш персонаж:</b>\n\n"
               f"👤 {data['name']}, {data['age']} лет\n"
               f"🏙️ {data['location']}\n"
               f"{bg['icon']} {bname} — {bdesc}\n\n"
               f"📊 {bonuses}\n"
               f"🎒 {items}\n"
               f"💰 {data['money'] if 'money' in data else bg['starting_money']}{cur}\n\n"
               "Всё верно?")
    else:
        txt = (f"<b>Your Character:</b>\n\n"
               f"👤 {data['name']}, age {data['age']}\n"
               f"🏙️ {data['location']}\n"
               f"{bg['icon']} {bname} — {bdesc}\n\n"
               f"📊 {bonuses}\n"
               f"🎒 {items}\n"
               f"💰 {cur}{bg['starting_money']}\n\n"
               "Everything correct?")

    await cb.message.edit_text(txt, parse_mode="HTML", reply_markup=kb_confirm(lang))
    await state.set_state(Create.confirm)
    await cb.answer()


@router.callback_query(Create.confirm, F.data == "char_confirm")
async def cr_confirm(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    uid  = cb.from_user.id

    wait = "⏳ Создаю персонажа..." if lang == "ru" else "⏳ Creating character..."
    await cb.message.edit_text(wait)

    char = create_new_character(
        name=data["name"], age=data["age"],
        background=data["background"], location=data["location"],
        language=lang,
    )
    save_character(uid, char)

    opening = await ai_opening(char)
    add_message(uid, "NARRATOR", opening)

    intro = (f"🎮 <b>{char['name']}</b> начинает свою историю...\n\n"
             if lang == "ru" else
             f"🎮 <b>{char['name']}</b> begins their story...\n\n")
    hint  = ("💡 Напиши своё действие — например: <i>иду в магазин</i>"
             if lang == "ru" else
             "💡 Type your action — e.g. <i>go to the store</i>")

    await cb.message.answer(intro + opening, parse_mode="HTML", reply_markup=kb_game(lang))
    await cb.message.answer(hint, parse_mode="HTML")
    await state.set_state(Play.game)
    await cb.answer()


@router.callback_query(Create.confirm, F.data == "char_restart")
async def cr_restart(cb: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "ru")
    txt  = "✍️ Введите <b>имя</b>:" if lang == "ru" else "✍️ Enter your <b>name</b>:"
    await cb.message.edit_text(txt, parse_mode="HTML")
    await state.set_state(Create.name)
    await cb.answer()


# ═══════════════════════════════════════════════════════════════════════════════
# Main game loop
# ═══════════════════════════════════════════════════════════════════════════════

@router.message(Play.game)
async def game_loop(message: Message, state: FSMContext):
    uid  = message.from_user.id
    text = message.text or ""

    if not character_exists(uid):
        await cmd_start(message, state); return

    char = load_character(uid)
    lang = char.get("language", "ru")

    # ── quick-access buttons ──────────────────────────────
    if text in ("📋 Меню", "📋 Menu"):
        lbl = "📋 <b>Меню</b>" if lang == "ru" else "📋 <b>Menu</b>"
        await message.answer(lbl, parse_mode="HTML", reply_markup=kb_main_menu(lang)); return

    if text in ("📍 Где я?", "📍 Where am I?"):
        if lang == "ru":
            await message.answer(f"📍 <b>Местоположение:</b> {char['location']}", parse_mode="HTML")
        else:
            await message.answer(f"📍 <b>Location:</b> {char['location']}", parse_mode="HTML")
        return

    if text in ("💰 Деньги", "💰 Money"):
        cur = "₽" if lang == "ru" else "$"
        lbl = "Деньги" if lang == "ru" else "Money"
        await message.answer(f"💰 <b>{lbl}:</b> {char['money']}{cur}", parse_mode="HTML"); return

    if text in ("❤️ Статус", "❤️ Status"):
        await send_status(message, char); return

    # ── actual gameplay ───────────────────────────────────
    await message.bot.send_chat_action(message.chat.id, "typing")

    add_message(uid, "PLAYER", text)
    char["message_count"] += 1

    mem  = load_memory(uid)
    csum = character_summary(char)

    try:
        narrative, updates = await ai_response(text, mem, csum, lang)
    except Exception as e:
        log.error(f"AI error: {e}")
        err = "Связь прервалась, попробуй снова." if lang == "ru" else "Connection lost, try again."
        await message.answer(err); return

    add_message(uid, "NARRATOR", narrative)

    # apply state updates
    lvl_msgs = []
    if updates:
        if updates.get("xp", 0) > 0:
            lvl_msgs = add_xp(char, updates["xp"])

        for key in ("health", "energy", "mood", "hunger"):
            delta = updates.get(key, 0)
            if delta:
                cap = char.get(f"max_{key}", 100) if key in ("health", "energy") else 100
                char[key] = max(0, min(cap, char.get(key, 100) + delta))

        if updates.get("money", 0):
            char["money"] = max(0, char["money"] + updates["money"])

        for item_name in updates.get("new_items", []):
            char["inventory"].append({
                "id": f"item_{random.randint(10000, 99999)}",
                "name": item_name, "type": "misc",
                "quantity": 1, "equipped": False, "description": "",
            })

        for item_name in updates.get("remove_items", []):
            char["inventory"] = [i for i in char["inventory"] if i["name"] != item_name]

    # auto-summary every N player messages
    if char["message_count"] % SUMMARY_EVERY == 0:
        try:
            hist = full_history(uid)
            new_sum = await ai_summary(hist, character_summary(char), lang)
            update_summary(uid, new_sum)
        except Exception as e:
            log.warning(f"Summary error: {e}")

    save_character(uid, char)

    await message.answer(narrative)

    for lm in lvl_msgs:
        icon = "🎉"
        lvl_txt = (f"{icon} <b>Уровень повышен!</b> → {char['level']}\n+3 очка навыков"
                   if lang == "ru" else
                   f"{icon} <b>Level Up!</b> → {char['level']}\n+3 skill points")
        await message.answer(lvl_txt, parse_mode="HTML")

    if updates.get("xp", 0) > 0:
        await message.answer(f"<i>+{updates['xp']} XP</i>", parse_mode="HTML")


# ═══════════════════════════════════════════════════════════════════════════════
# Menu callbacks
# ═══════════════════════════════════════════════════════════════════════════════

@router.callback_query(F.data == "menu_character")
async def cb_character(cb: CallbackQuery):
    uid  = cb.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")
    bg   = BACKGROUNDS.get(char["background"], {})
    bname = bg.get("name", {}).get(lang, char["background"])
    cur   = "₽" if lang == "ru" else "$"

    xp_b  = bar(char["xp"], char["xp_to_next"])
    hp_b  = bar(char["health"], char["max_health"])
    en_b  = bar(char["energy"], char["max_energy"])

    if lang == "ru":
        txt = (f"👤 <b>{char['name']}</b>\n"
               f"{char['age']} лет · {bname} · {char['location']}\n\n"
               f"⭐ Уровень {char['level']}\n"
               f"[{xp_b}] {char['xp']}/{char['xp_to_next']} XP\n\n"
               f"❤️ HP      [{hp_b}] {char['health']}/{char['max_health']}\n"
               f"⚡ Энергия [{en_b}] {char['energy']}/{char['max_energy']}\n"
               f"😊 Настроение  {char['mood']}/100\n"
               f"🍽️ Голод       {char['hunger']}/100\n\n"
               f"💰 {char['money']}{cur}\n"
               f"💎 Очки навыков: {char['skill_points']}\n"
               f"🔢 Сообщений: {char['message_count']}")
    else:
        txt = (f"👤 <b>{char['name']}</b>\n"
               f"Age {char['age']} · {bname} · {char['location']}\n\n"
               f"⭐ Level {char['level']}\n"
               f"[{xp_b}] {char['xp']}/{char['xp_to_next']} XP\n\n"
               f"❤️ HP     [{hp_b}] {char['health']}/{char['max_health']}\n"
               f"⚡ Energy [{en_b}] {char['energy']}/{char['max_energy']}\n"
               f"😊 Mood    {char['mood']}/100\n"
               f"🍽️ Hunger  {char['hunger']}/100\n\n"
               f"💰 {cur}{char['money']}\n"
               f"💎 Skill Points: {char['skill_points']}\n"
               f"🔢 Messages: {char['message_count']}")

    await cb.message.edit_text(txt, parse_mode="HTML", reply_markup=kb_main_menu(lang))
    await cb.answer()


@router.callback_query(F.data == "menu_skills")
async def cb_skills(cb: CallbackQuery):
    uid  = cb.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")
    sp   = char["skill_points"]

    if lang == "ru":
        txt = f"⚔️ <b>Навыки</b>\n💎 Очки навыков: {sp}\n\nВыберите ветку:"
    else:
        txt = f"⚔️ <b>Skills</b>\n💎 Skill Points: {sp}\n\nChoose a branch:"

    await cb.message.edit_text(txt, parse_mode="HTML",
                               reply_markup=kb_skill_branches(lang, sp))
    await cb.answer()


@router.callback_query(F.data.startswith("sbranch_"))
async def cb_branch(cb: CallbackQuery):
    uid    = cb.from_user.id
    char   = load_character(uid)
    lang   = char.get("language", "ru")
    bkey   = cb.data[8:]
    branch = SKILL_TREE[bkey]
    bname  = branch["name"][lang]

    if lang == "ru":
        txt = f"{branch['icon']} <b>{bname}</b>\n💎 {char['skill_points']} SP\n\nТап на навык для прокачки:"
    else:
        txt = f"{branch['icon']} <b>{bname}</b>\n💎 {char['skill_points']} SP\n\nTap skill to upgrade:"

    await cb.message.edit_text(txt, parse_mode="HTML",
                               reply_markup=kb_branch_skills(bkey, char))
    await cb.answer()


@router.callback_query(F.data.startswith("skillup_"))
async def cb_skillup(cb: CallbackQuery):
    uid   = cb.from_user.id
    char  = load_character(uid)
    lang  = char.get("language", "ru")
    skey  = cb.data[8:]

    ok, msg = upgrade_skill(char, skey)
    await cb.answer(msg, show_alert=not ok)

    if ok:
        save_character(uid, char)
        # refresh branch view
        entry = SKILL_MAP.get(skey)
        if entry:
            bkey   = entry["branch"]
            branch = SKILL_TREE[bkey]
            bname  = branch["name"][lang]
            if lang == "ru":
                txt = f"{branch['icon']} <b>{bname}</b>\n💎 {char['skill_points']} SP\n\nТап на навык для прокачки:"
            else:
                txt = f"{branch['icon']} <b>{bname}</b>\n💎 {char['skill_points']} SP\n\nTap skill to upgrade:"
            await cb.message.edit_text(txt, parse_mode="HTML",
                                       reply_markup=kb_branch_skills(bkey, char))


@router.callback_query(F.data == "menu_inventory")
async def cb_inventory(cb: CallbackQuery):
    uid  = cb.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")
    count = len(char.get("inventory", []))

    if lang == "ru":
        txt = f"🎒 <b>Инвентарь</b> — {count} предм."
    else:
        txt = f"🎒 <b>Inventory</b> — {count} items"

    await cb.message.edit_text(txt, parse_mode="HTML", reply_markup=kb_inventory(char))
    await cb.answer()


@router.callback_query(F.data.startswith("inv_") & ~F.data.startswith("inv_noop"))
async def cb_item_detail(cb: CallbackQuery):
    uid    = cb.from_user.id
    char   = load_character(uid)
    lang   = char.get("language", "ru")
    item_id = cb.data[4:]

    item = next((i for i in char["inventory"] if i["id"] == item_id), None)
    if not item:
        await cb.answer("?"); return

    eq_status = ("✓ " + ("надет" if lang == "ru" else "equipped")) if item.get("equipped") else ""
    if lang == "ru":
        txt = (f"<b>{item['name']}</b>\n"
               f"Тип: {item['type']}  ×{item['quantity']}  {eq_status}\n"
               f"{item.get('description') or ''}")
    else:
        txt = (f"<b>{item['name']}</b>\n"
               f"Type: {item['type']}  ×{item['quantity']}  {eq_status}\n"
               f"{item.get('description') or ''}")

    await cb.message.edit_text(txt.strip(), parse_mode="HTML",
                               reply_markup=kb_item_actions(item, lang))
    await cb.answer()


@router.callback_query(F.data.startswith("item_equip_"))
async def cb_equip(cb: CallbackQuery):
    uid     = cb.from_user.id
    char    = load_character(uid)
    item_id = cb.data[11:]
    for item in char["inventory"]:
        if item["id"] == item_id:
            item["equipped"] = True
    save_character(uid, char)
    await cb.answer("✓")
    await cb_inventory_refresh(cb, char)


@router.callback_query(F.data.startswith("item_unequip_"))
async def cb_unequip(cb: CallbackQuery):
    uid     = cb.from_user.id
    char    = load_character(uid)
    item_id = cb.data[13:]
    for item in char["inventory"]:
        if item["id"] == item_id:
            item["equipped"] = False
    save_character(uid, char)
    await cb.answer("↩")
    await cb_inventory_refresh(cb, char)


@router.callback_query(F.data.startswith("item_drop_"))
async def cb_drop(cb: CallbackQuery):
    uid     = cb.from_user.id
    char    = load_character(uid)
    lang    = char.get("language", "ru")
    item_id = cb.data[10:]
    char["inventory"] = [i for i in char["inventory"] if i["id"] != item_id]
    save_character(uid, char)
    dropped = "Выброшено." if lang == "ru" else "Dropped."
    await cb.answer(dropped)
    await cb_inventory_refresh(cb, char)


async def cb_inventory_refresh(cb: CallbackQuery, char: dict):
    lang  = char.get("language", "ru")
    count = len(char.get("inventory", []))
    txt   = (f"🎒 <b>Инвентарь</b> — {count} предм." if lang == "ru"
             else f"🎒 <b>Inventory</b> — {count} items")
    await cb.message.edit_text(txt, parse_mode="HTML", reply_markup=kb_inventory(char))


@router.callback_query(F.data == "menu_clothing")
async def cb_clothing(cb: CallbackQuery):
    uid  = cb.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")

    txt = "👗 <b>Одежда</b>" if lang == "ru" else "👗 <b>Clothing</b>"
    await cb.message.edit_text(txt, parse_mode="HTML", reply_markup=kb_clothing(char))
    await cb.answer()


@router.callback_query(F.data.startswith("cloth_"))
async def cb_cloth_slot(cb: CallbackQuery, state: FSMContext):
    uid   = cb.from_user.id
    char  = load_character(uid)
    lang  = char.get("language", "ru")
    slot  = cb.data[6:]
    meta  = CLOTHING_SLOTS.get(slot, {})
    sname = meta.get("name", {}).get(lang, slot)

    await state.update_data(cloth_slot=slot)
    await state.set_state(WearCloth.waiting)

    cur = char.get("clothing", {}).get(slot) or ("нет" if lang == "ru" else "none")
    if lang == "ru":
        txt = (f"👗 <b>{sname}</b>\n"
               f"Сейчас: {cur}\n\n"
               "Напишите что надеть (или «-» чтобы снять):")
    else:
        txt = (f"👗 <b>{sname}</b>\n"
               f"Current: {cur}\n\n"
               "Type what to wear (or «-» to remove):")

    await cb.message.edit_text(txt, parse_mode="HTML",
                               reply_markup=kb_back(lang, "menu_clothing"))
    await cb.answer()


@router.message(WearCloth.waiting)
async def cloth_input(message: Message, state: FSMContext):
    uid  = message.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")
    data = await state.get_data()
    slot = data.get("cloth_slot")

    value = message.text.strip()
    if value == "-":
        char["clothing"][slot] = None
    else:
        char["clothing"][slot] = value

    save_character(uid, char)
    await state.set_state(Play.game)

    ok = "✅ Готово." if lang == "ru" else "✅ Done."
    await message.answer(ok, reply_markup=kb_game(lang))


@router.callback_query(F.data == "menu_story")
async def cb_story(cb: CallbackQuery):
    uid  = cb.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")
    mem  = load_memory(uid)

    summary = mem.get("summary") or ("История только начинается..." if lang == "ru"
                                     else "The story is just beginning...")
    lbl = "📖 <b>Твоя история:</b>" if lang == "ru" else "📖 <b>Your Story:</b>"
    txt = f"{lbl}\n\n{summary[:1200]}"

    await cb.message.edit_text(txt, parse_mode="HTML", reply_markup=kb_back(lang))
    await cb.answer()


@router.callback_query(F.data == "menu_back")
async def cb_menu_back(cb: CallbackQuery):
    uid  = cb.from_user.id
    char = load_character(uid)
    lang = char.get("language", "ru")
    lbl  = "📋 <b>Меню</b>" if lang == "ru" else "📋 <b>Menu</b>"
    await cb.message.edit_text(lbl, parse_mode="HTML", reply_markup=kb_main_menu(lang))
    await cb.answer()


@router.callback_query(F.data == "menu_close")
async def cb_close(cb: CallbackQuery):
    await cb.message.delete()
    await cb.answer()


@router.callback_query(F.data.in_({"inv_noop", "skills_sp_info"}))
async def cb_noop(cb: CallbackQuery):
    await cb.answer()


# ═══════════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════════

def bar(value: int, maximum: int, width: int = 8) -> str:
    if maximum <= 0: return "░" * width
    filled = round(width * value / maximum)
    filled = max(0, min(width, filled))
    return "█" * filled + "░" * (width - filled)


async def send_status(message: Message, char: dict):
    lang = char.get("language", "ru")
    hp_b = bar(char["health"], char["max_health"])
    en_b = bar(char["energy"], char["max_energy"])
    mo_b = bar(char["mood"], 100)
    hu_b = bar(char["hunger"], 100)

    if lang == "ru":
        txt = (f"❤️ <b>Статус</b>\n\n"
               f"HP      [{hp_b}] {char['health']}/{char['max_health']}\n"
               f"Энергия [{en_b}] {char['energy']}/{char['max_energy']}\n"
               f"Настрой [{mo_b}] {char['mood']}/100\n"
               f"Голод   [{hu_b}] {char['hunger']}/100")
    else:
        txt = (f"❤️ <b>Status</b>\n\n"
               f"HP     [{hp_b}] {char['health']}/{char['max_health']}\n"
               f"Energy [{en_b}] {char['energy']}/{char['max_energy']}\n"
               f"Mood   [{mo_b}] {char['mood']}/100\n"
               f"Hunger [{hu_b}] {char['hunger']}/100")

    await message.answer(txt, parse_mode="HTML")
