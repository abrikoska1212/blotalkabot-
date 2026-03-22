# ─────────────────────────────────────────────────────────────────────────────
# SKILL TREE  (4 branches → 3 main skills each → 2 sub-skills each)
# Main skills: max level 10, cost 1 SP each level
# Sub-skills: unlock when parent ≥ 3, max level 5, cost 1 SP each level
# ─────────────────────────────────────────────────────────────────────────────

SKILL_TREE = {
    "body": {
        "icon": "💪",
        "name": {"en": "Body", "ru": "Тело"},
        "skills": {
            "strength": {
                "icon": "🏋️", "name": {"en": "Strength", "ru": "Сила"},
                "desc": {"en": "Raw physical power", "ru": "Физическая сила"},
                "max_level": 10,
                "sub_skills": {
                    "heavy_lifting": {
                        "icon": "📦", "name": {"en": "Heavy Lifting", "ru": "Тяжёлые нагрузки"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "melee_combat": {
                        "icon": "👊", "name": {"en": "Melee Combat", "ru": "Рукопашный бой"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "agility": {
                "icon": "🏃", "name": {"en": "Agility", "ru": "Ловкость"},
                "desc": {"en": "Speed and fine motor skills", "ru": "Скорость и моторика"},
                "max_level": 10,
                "sub_skills": {
                    "parkour": {
                        "icon": "🧗", "name": {"en": "Parkour", "ru": "Паркур"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "sleight_of_hand": {
                        "icon": "🤌", "name": {"en": "Sleight of Hand", "ru": "Ловкость рук"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "endurance": {
                "icon": "❤️", "name": {"en": "Endurance", "ru": "Выносливость"},
                "desc": {"en": "Stamina and pain tolerance", "ru": "Стойкость и болевой порог"},
                "max_level": 10,
                "sub_skills": {
                    "marathon": {
                        "icon": "🏅", "name": {"en": "Marathon", "ru": "Марафон"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "iron_will": {
                        "icon": "🛡️", "name": {"en": "Iron Will", "ru": "Железная воля"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
        }
    },
    "mind": {
        "icon": "🧠",
        "name": {"en": "Mind", "ru": "Разум"},
        "skills": {
            "intelligence": {
                "icon": "💡", "name": {"en": "Intelligence", "ru": "Интеллект"},
                "desc": {"en": "Problem solving, tech, analysis", "ru": "Аналитика и технологии"},
                "max_level": 10,
                "sub_skills": {
                    "hacking": {
                        "icon": "💻", "name": {"en": "Hacking", "ru": "Хакинг"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "science": {
                        "icon": "🔬", "name": {"en": "Science", "ru": "Наука"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "perception": {
                "icon": "👁️", "name": {"en": "Perception", "ru": "Восприятие"},
                "desc": {"en": "Notice details, detect lies", "ru": "Замечать детали и ложь"},
                "max_level": 10,
                "sub_skills": {
                    "awareness": {
                        "icon": "🔍", "name": {"en": "Awareness", "ru": "Бдительность"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "empathy": {
                        "icon": "💭", "name": {"en": "Empathy", "ru": "Эмпатия"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "memory_skill": {
                "icon": "📚", "name": {"en": "Memory", "ru": "Память"},
                "desc": {"en": "Languages and knowledge", "ru": "Языки и запоминание"},
                "max_level": 10,
                "sub_skills": {
                    "languages": {
                        "icon": "🌐", "name": {"en": "Languages", "ru": "Языки"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "lore": {
                        "icon": "🎓", "name": {"en": "Lore", "ru": "Знания"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
        }
    },
    "social": {
        "icon": "💬",
        "name": {"en": "Social", "ru": "Общение"},
        "skills": {
            "charisma": {
                "icon": "✨", "name": {"en": "Charisma", "ru": "Харизма"},
                "desc": {"en": "Leadership and first impressions", "ru": "Лидерство и первое впечатление"},
                "max_level": 10,
                "sub_skills": {
                    "persuasion": {
                        "icon": "🗣️", "name": {"en": "Persuasion", "ru": "Убеждение"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "leadership": {
                        "icon": "👑", "name": {"en": "Leadership", "ru": "Лидерство"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "deception": {
                "icon": "🎭", "name": {"en": "Deception", "ru": "Обман"},
                "desc": {"en": "Lying and manipulation", "ru": "Ложь и манипуляции"},
                "max_level": 10,
                "sub_skills": {
                    "lying": {
                        "icon": "🤥", "name": {"en": "Lying", "ru": "Вранье"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "acting": {
                        "icon": "🎬", "name": {"en": "Acting", "ru": "Актёрство"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "networking": {
                "icon": "🤝", "name": {"en": "Networking", "ru": "Связи"},
                "desc": {"en": "Contacts and reputation", "ru": "Контакты и репутация"},
                "max_level": 10,
                "sub_skills": {
                    "streetwise": {
                        "icon": "🏙️", "name": {"en": "Streetwise", "ru": "Уличные связи"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "business_contacts": {
                        "icon": "💼", "name": {"en": "Business Contacts", "ru": "Деловые связи"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
        }
    },
    "practical": {
        "icon": "🔧",
        "name": {"en": "Practical", "ru": "Практика"},
        "skills": {
            "stealth": {
                "icon": "👤", "name": {"en": "Stealth", "ru": "Скрытность"},
                "desc": {"en": "Move unseen, tail people", "ru": "Двигаться незаметно, следить"},
                "max_level": 10,
                "sub_skills": {
                    "sneaking": {
                        "icon": "🐾", "name": {"en": "Sneaking", "ru": "Бесшумность"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "disguise": {
                        "icon": "🕵️", "name": {"en": "Disguise", "ru": "Маскировка"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "crafting": {
                "icon": "⚒️", "name": {"en": "Crafting", "ru": "Крафт"},
                "desc": {"en": "Build and repair things", "ru": "Создание и ремонт"},
                "max_level": 10,
                "sub_skills": {
                    "mechanics": {
                        "icon": "🔩", "name": {"en": "Mechanics", "ru": "Механика"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "cooking": {
                        "icon": "🍳", "name": {"en": "Cooking", "ru": "Кулинария"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
            "survival": {
                "icon": "🌿", "name": {"en": "Survival", "ru": "Выживание"},
                "desc": {"en": "First aid, navigation, resourcefulness", "ru": "Первая помощь, навигация"},
                "max_level": 10,
                "sub_skills": {
                    "first_aid": {
                        "icon": "🩺", "name": {"en": "First Aid", "ru": "Первая помощь"},
                        "unlock_parent": 3, "max_level": 5
                    },
                    "street_survival": {
                        "icon": "🏕️", "name": {"en": "Street Survival", "ru": "Уличное выживание"},
                        "unlock_parent": 3, "max_level": 5
                    },
                }
            },
        }
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# BACKGROUNDS
# ─────────────────────────────────────────────────────────────────────────────

BACKGROUNDS = {
    "student": {
        "icon": "📖",
        "name": {"en": "Student", "ru": "Студент"},
        "desc": {"en": "Smart but broke", "ru": "Умный, но без денег"},
        "bonuses": {"intelligence": 2, "memory_skill": 1},
        "starting_items": ["Student ID", "Backpack", "Laptop"],
        "starting_money": 200,
    },
    "worker": {
        "icon": "🔨",
        "name": {"en": "Worker", "ru": "Рабочий"},
        "desc": {"en": "Strong and reliable", "ru": "Сильный и надёжный"},
        "bonuses": {"strength": 2, "endurance": 1},
        "starting_items": ["Work Gloves", "Toolbox", "Thermos"],
        "starting_money": 500,
    },
    "criminal": {
        "icon": "🕶️",
        "name": {"en": "Criminal", "ru": "Преступник"},
        "desc": {"en": "Street smart, risky life", "ru": "Знает улицы, рискованная жизнь"},
        "bonuses": {"stealth": 2, "deception": 1},
        "starting_items": ["Burner Phone", "Pocket Knife", "Cash Stash"],
        "starting_money": 800,
    },
    "military": {
        "icon": "🎖️",
        "name": {"en": "Military", "ru": "Военный"},
        "desc": {"en": "Disciplined and tough", "ru": "Дисциплинированный и стойкий"},
        "bonuses": {"endurance": 2, "melee_combat": 1},
        "starting_items": ["Dog Tags", "First Aid Kit", "Combat Boots"],
        "starting_money": 600,
    },
    "businessman": {
        "icon": "💼",
        "name": {"en": "Businessman", "ru": "Бизнесмен"},
        "desc": {"en": "Rich in contacts, weak in muscle", "ru": "Богат связями, слаб физически"},
        "bonuses": {"charisma": 2, "networking": 1},
        "starting_items": ["Business Cards", "Expensive Suit", "Smartphone"],
        "starting_money": 1500,
    },
    "athlete": {
        "icon": "🏆",
        "name": {"en": "Athlete", "ru": "Спортсмен"},
        "desc": {"en": "Fast, fit, competitive", "ru": "Быстрый, спортивный, соревновательный"},
        "bonuses": {"agility": 2, "endurance": 1},
        "starting_items": ["Sports Bag", "Energy Bar x3", "Running Shoes"],
        "starting_money": 400,
    },
    "hacker": {
        "icon": "💻",
        "name": {"en": "Hacker", "ru": "Хакер"},
        "desc": {"en": "Digital wizard, weak in streets", "ru": "Цифровой гений, слаб на улице"},
        "bonuses": {"intelligence": 2, "hacking": 1},
        "starting_items": ["Laptop", "USB Drive x3", "Energy Drink x2"],
        "starting_money": 700,
    },
}

CLOTHING_SLOTS = {
    "head":      {"icon": "🎩", "name": {"en": "Head",      "ru": "Голова"}},
    "face":      {"icon": "🕶️", "name": {"en": "Face",      "ru": "Лицо"}},
    "body":      {"icon": "👕", "name": {"en": "Body",      "ru": "Тело"}},
    "hands":     {"icon": "🧤", "name": {"en": "Hands",     "ru": "Руки"}},
    "legs":      {"icon": "👖", "name": {"en": "Legs",      "ru": "Ноги"}},
    "feet":      {"icon": "👟", "name": {"en": "Feet",      "ru": "Обувь"}},
    "accessory": {"icon": "💍", "name": {"en": "Accessory", "ru": "Аксессуар"}},
    "bag":       {"icon": "🎒", "name": {"en": "Bag",       "ru": "Сумка"}},
}

# Flat map: skill_key → (branch_key, is_sub)
def build_skill_map():
    result = {}
    for bk, bv in SKILL_TREE.items():
        for sk, sv in bv["skills"].items():
            result[sk] = {"branch": bk, "is_sub": False, "data": sv, "parent": None}
            for ssk, ssv in sv.get("sub_skills", {}).items():
                result[ssk] = {"branch": bk, "is_sub": True, "data": ssv, "parent": sk}
    return result

SKILL_MAP = build_skill_map()
