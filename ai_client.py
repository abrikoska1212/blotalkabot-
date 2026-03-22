import json
import re
from datetime import datetime
from groq import AsyncGroq
from config import GROQ_API_KEY, GROQ_MODEL

_client = AsyncGroq(api_key=GROQ_API_KEY)


# ─── System prompts ─────────────────────────────────────────────────────────

def _system_prompt(lang: str, char_summary: str) -> str:
    now = datetime.now().strftime("%A, %Y-%m-%d  %H:%M")

    base_ru = f"""Ты — нарратор и мастер игры в реалистичной текстовой RPG.
Действие происходит в реальном современном мире. Никакой магии, только жизнь.
Текущее время: {now}

ПЕРСОНАЖ:
{char_summary}

ПРАВИЛА:
• Пиши от второго лица («ты»), атмосферно, 2-4 абзаца
• Учитывай навыки при определении результатов (высокая харизма = лучшие социальные исходы и т.д.)
• Вводи живых NPC, случайные события, возможности и опасности
• Учитывай время суток, погоду и место действия
• Каждые 3-5 сообщений добавляй JSON-блок обновления состояния В КОНЦЕ ответа:
```json
{{"xp":10,"health":0,"energy":-5,"mood":5,"hunger":-10,"money":0,"new_items":[],"remove_items":[]}}
```
  (используй только нужные ключи; health/energy/mood/hunger — это ИЗМЕНЕНИЕ, не абсолютное значение)
• Не придумывай действия за игрока
• Язык: русский"""

    base_en = f"""You are the narrator and game master of a realistic life RPG.
The setting is the modern real world. No magic — only life.
Current time: {now}

CHARACTER:
{char_summary}

RULES:
• Write in second person ("you"), vivid and atmospheric, 2-4 paragraphs
• Consider skills when determining outcomes (high charisma = better social results, etc.)
• Introduce living NPCs, random events, opportunities and dangers
• Factor in time of day, weather and location
• Every 3-5 messages add a JSON state-update block AT THE END:
```json
{{"xp":10,"health":0,"energy":-5,"mood":5,"hunger":-10,"money":0,"new_items":[],"remove_items":[]}}
```
  (include only keys that change; health/energy/mood/hunger are DELTAS, not absolute values)
• Don't invent actions for the player
• Language: English"""

    return base_ru if lang == "ru" else base_en


def _summary_prompt(lang: str, full: str, char_summary: str) -> str:
    chunk = full[-4000:]
    if lang == "ru":
        return (
            f"Персонаж:\n{char_summary}\n\n"
            f"История (последние события):\n{chunk}\n\n"
            "Напиши краткое саммари этой RPG-истории (≤300 слов). "
            "Включи: ключевые события, важных NPC, текущие цели, значимые предметы/деньги. "
            "Только саммари, без лишнего."
        )
    return (
        f"Character:\n{char_summary}\n\n"
        f"Story (recent events):\n{chunk}\n\n"
        "Write a concise RPG story summary (≤300 words). "
        "Include: key events, important NPCs, current goals, significant items/money. "
        "Summary only."
    )


def _opening_prompt(char: dict) -> str:
    from skills_data import BACKGROUNDS
    lang = char.get("language", "ru")
    bg = BACKGROUNDS.get(char["background"], {})
    bg_name = bg.get("name", {}).get(lang, char["background"])
    now = datetime.now().strftime("%H:%M")
    cur = "₽" if lang == "ru" else "$"
    money = char["money"]

    if lang == "ru":
        return (
            f"Напиши атмосферное вступление (3-4 предложения) для новой RPG-игры.\n"
            f"Персонаж: {char['name']}, {char['age']} лет, {bg_name}, г. {char['location']}\n"
            f"Время: {now} | Деньги: {money}{cur}\n\n"
            "Опиши где персонаж находится прямо сейчас, погоду/атмосферу и намекни "
            "на первую возможность или проблему. Только текст, без JSON."
        )
    return (
        f"Write an atmospheric RPG opening (3-4 sentences).\n"
        f"Character: {char['name']}, age {char['age']}, {bg_name}, {char['location']}\n"
        f"Time: {now} | Money: {cur}{money}\n\n"
        "Describe where the character is right now, the atmosphere, and hint at "
        "a first opportunity or problem. Text only, no JSON."
    )


# ─── Helpers ────────────────────────────────────────────────────────────────

def _extract_state(text: str) -> tuple[str, dict]:
    """Pull out ```json ... ``` block, return (clean_text, updates)."""
    updates = {}
    match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            updates = json.loads(match.group(1))
        except Exception:
            pass
        text = text[: match.start()].strip()
    return text, updates


# ─── Public API ─────────────────────────────────────────────────────────────

async def ai_response(user_msg: str, memory: dict,
                      char_summary: str, lang: str) -> tuple[str, dict]:
    """Returns (narrative, state_updates_dict)."""
    system = _system_prompt(lang, char_summary)

    messages = []
    # inject memory as a priming exchange so the model has context
    ctx_parts = []
    if memory["summary"]:
        label = "📖 История до этого:" if lang == "ru" else "📖 Story so far:"
        ctx_parts.append(f"{label}\n{memory['summary']}")
    if memory["recent"]:
        label = "💬 Последние события:" if lang == "ru" else "💬 Recent events:"
        ctx_parts.append(f"{label}\n{memory['recent']}")

    if ctx_parts:
        messages.append({"role": "user", "content": "\n\n".join(ctx_parts)})
        ack = "Контекст принят, продолжаем." if lang == "ru" else "Context noted, continuing."
        messages.append({"role": "assistant", "content": ack})

    messages.append({"role": "user", "content": user_msg})

    resp = await _client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "system", "content": system}] + messages,
        max_tokens=700,
        temperature=0.85,
    )
    raw = resp.choices[0].message.content
    return _extract_state(raw)


async def ai_summary(full: str, char_summary: str, lang: str) -> str:
    prompt = _summary_prompt(lang, full, char_summary)
    resp = await _client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=450,
        temperature=0.3,
    )
    return resp.choices[0].message.content


async def ai_opening(char: dict) -> str:
    prompt = _opening_prompt(char)
    resp = await _client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=250,
        temperature=0.9,
    )
    return resp.choices[0].message.content
