
import random
import time
import json
import os
from enum import Enum
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional


class Rarity(Enum):
    COMMON = "Обычный"
    RARE = "Редкий"
    EPIC = "Эпический"
    LEGENDARY = "Легендарный"
    MYTHIC = "Мифический"


class CharacterClass(Enum):
    BOBRITOBANDITO = "Бобрито Бандито"
    LAVACASATURNITA = "Сатурнита"
    TRALALELO = "Тралалело Тралала"
    BRBRPATAPIM = "Брр Брр Патапим"
    BONECAAMBALABU = "Бонека Амбалабу"


class Chapter(Enum):
    PATAPIM_FOREST = "Лес Патапима"
    TRALALELO_BEACH = "Пляж Тралалело Тралала"
    BITCH_HOUSES = "Домики Бонеки"
    CRIMINAL = "Бандитский мир Бобрито"


class Dice:
    @staticmethod
    def d16() -> int:
        return random.randint(1, 16)

    @staticmethod
    def d20() -> int:
        return random.randint(1, 20)

    @staticmethod
    def d10() -> int:
        return random.randint(1, 10)

    @staticmethod
    def d6() -> int:
        return random.randint(1, 6)


@dataclass
class Item:
    name: str
    rarity: Rarity
    power: int
    weight: float
    value: int
    description: str


@dataclass
class Weapon(Item):
    damage: int
    weapon_type: str
    required_strength: int = 0
    required_magic: int = 0
    upgrade_level: int = 0


@dataclass
class Armor(Item):
    defense: int
    armor_type: str


@dataclass
class Artifact(Item):
    magic_power: int
    special_ability: str
    required_intelligence: int = 0


@dataclass
class Obscurum:
    chapter: Chapter
    obtained: bool = False
    description: str = "Древний хрустальный куб с символами"


@dataclass
class Spell:
    name: str
    cost: int
    damage: int
    required_level: int
    description: str


@dataclass
class HealthPotion:
    name: str = "Посыпка с пяточек Патапима"
    healing: int = 50
    quantity: int = 3
    description: str = "Восстанавливает 50 единиц здоровья"


class Character:
    def __init__(self, name: str, char_class: CharacterClass):
        self.name = name
        self.char_class = char_class
        self.level = 1
        self.exp = 0
        self.max_exp = 100
        self.gold = 100

        self.health = 100
        self.max_health = 100
        self.intelligence = 10
        self.strength = 10
        self.endurance = 10
        self.magic = 10

        self.attribute_points = 0

        self.weapon: Optional[Weapon] = None
        self.armor: Optional[Armor] = None
        self.artifact: Optional[Artifact] = None
        self.inventory: List[Item] = []
        self.spells: List[Spell] = []

        self.obscurums: Dict[Chapter, Obscurum] = {
            chapter: Obscurum(chapter) for chapter in Chapter
        }

        self.health_potions = HealthPotion()
        self.max_weight = self.endurance * 5
        self.current_weight = 0

        self._set_initial_stats()

    def _set_initial_stats(self):
        base_stats = {
            CharacterClass.BOBRITOBANDITO: {
                "health": 130, "max_health": 130,
                "strength": 16, "endurance": 14,
                "magic": 6, "intelligence": 8
            },
            CharacterClass.LAVACASATURNITA: {
                "health": 85, "max_health": 85,
                "intelligence": 18, "magic": 16,
                "strength": 6, "endurance": 8
            },
            CharacterClass.TRALALELO: {
                "health": 95, "max_health": 95,
                "strength": 12, "endurance": 10,
                "magic": 10, "intelligence": 12
            },
            CharacterClass.BRBRPATAPIM: {
                "health": 115, "max_health": 115,
                "strength": 14, "endurance": 13,
                "magic": 12, "intelligence": 10
            },
            CharacterClass.BONECAAMBALABU: {
                "health": 100, "max_health": 100,
                "strength": 13, "endurance": 11,
                "magic": 9, "intelligence": 11
            }
        }

        stats = base_stats[self.char_class]
        for stat, value in stats.items():
            setattr(self, stat, value)

        starting_equipment = {
            CharacterClass.BOBRITOBANDITO: {
                "weapon": Weapon(
                    name="Бензопила Бобрито",
                    rarity=Rarity.COMMON,
                    power=4,
                    weight=15.0,
                    value=25,
                    description="Надежная бензопила для ближнего боя. Идеальна для бандитов.",
                    damage=12,
                    weapon_type="physical",
                    required_strength=14
                ),
                "armor": Armor(
                    name="Косуха с шипами",
                    rarity=Rarity.COMMON,
                    power=5,
                    weight=20.0,
                    value=30,
                    description="Кожаная куртка с металлическими шипами для защиты.",
                    defense=8,
                    armor_type="heavy"
                )
            },
            CharacterClass.LAVACASATURNITA: {
                "weapon": Weapon(
                    name="Кристалл Сатурна",
                    rarity=Rarity.COMMON,
                    power=5,
                    weight=4.0,
                    value=20,
                    description="Древний кристалл, усиливающий магические способности.",
                    damage=6,
                    weapon_type="staff",
                    required_magic=12
                ),
                "armor": Armor(
                    name="Плащ Лава Сатурниты",
                    rarity=Rarity.COMMON,
                    power=2,
                    weight=3.0,
                    value=15,
                    description="Легкий плащ с магическими рунами для защиты.",
                    defense=3,
                    armor_type="light"
                )
            },
            CharacterClass.TRALALELO: {
                "weapon": Weapon(
                    name="Парные маракасы",
                    rarity=Rarity.COMMON,
                    power=3,
                    weight=5.0,
                    value=18,
                    description="Быстрые и смертоносные маракасы для ритмичных атак.",
                    damage=8,
                    weapon_type="physical",
                    required_strength=10
                ),
                "armor": Armor(
                    name="Гавайская рубашка",
                    rarity=Rarity.COMMON,
                    power=3,
                    weight=8.0,
                    value=20,
                    description="Яркая рубашка, не сковывающая движения.",
                    defense=5,
                    armor_type="light"
                )
            },
            CharacterClass.BRBRPATAPIM: {
                "weapon": Weapon(
                    name="Ледяной посох Патапима",
                    rarity=Rarity.COMMON,
                    power=4,
                    weight=12.0,
                    value=22,
                    description="Ледяной посох, наносящий сокрушительные удары.",
                    damage=10,
                    weapon_type="physical",
                    required_strength=12
                ),
                "armor": Armor(
                    name="Шуба Патапима",
                    rarity=Rarity.COMMON,
                    power=4,
                    weight=15.0,
                    value=25,
                    description="Теплая шуба, балансирующая защиту и подвижность.",
                    defense=7,
                    armor_type="medium"
                )
            },
            CharacterClass.BONECAAMBALABU: {
                "weapon": Weapon(
                    name="Лук Бонеки",
                    rarity=Rarity.COMMON,
                    power=3,
                    weight=6.0,
                    value=20,
                    description="Точный лук для дистанционных атак.",
                    damage=9,
                    weapon_type="physical",
                    required_strength=11
                ),
                "armor": Armor(
                    name="Платье Амбалабу",
                    rarity=Rarity.COMMON,
                    power=3,
                    weight=10.0,
                    value=18,
                    description="Красивое платье для долгих путешествий.",
                    defense=5,
                    armor_type="medium"
                )
            }
        }

        equipment = starting_equipment[self.char_class]
        self.equip_weapon(equipment["weapon"])
        self.equip_armor(equipment["armor"])

        if self.char_class == CharacterClass.LAVACASATURNITA:
            self.spells.extend([
                Spell("Плевок Патапима", 5, 8, 1, "Базовое заклинание"),
                Spell("Гипноз Сатурна", 4, 6, 1, "Заморозка противника")
            ])
        elif self.char_class == CharacterClass.BRBRPATAPIM:
            self.spells.append(Spell("Божественное исцеление (ультрапосыпка от патапима)", 6, 0, 1, "Восстанавливает здоровье"))

    def has_all_obscurums(self) -> bool:
        return all(obscurum.obtained for obscurum in self.obscurums.values())

    def calculate_damage(self) -> int:
        base_damage = self.weapon.damage if self.weapon else 3
        strength_bonus = self.strength // 4

        rarity_multiplier = {
            Rarity.COMMON: 1.0,
            Rarity.RARE: 1.3,
            Rarity.EPIC: 1.6,
            Rarity.LEGENDARY: 2.0,
            Rarity.MYTHIC: 2.5
        }

        rarity_bonus = rarity_multiplier.get(self.weapon.rarity, 1.0) if self.weapon else 1.0
        upgrade_bonus = self.weapon.upgrade_level * 2 if self.weapon else 0

        return int((base_damage + strength_bonus + upgrade_bonus) * rarity_bonus)

    def calculate_defense(self) -> int:
        armor_defense = self.armor.defense if self.armor else 0

        rarity_multiplier = {
            Rarity.COMMON: 1.0,
            Rarity.RARE: 1.2,
            Rarity.EPIC: 1.4,
            Rarity.LEGENDARY: 1.7,
            Rarity.MYTHIC: 2.0
        }

        rarity_bonus = rarity_multiplier.get(self.armor.rarity, 1.0) if self.armor else 1.0
        endurance_bonus = self.endurance // 5

        return int((armor_defense + endurance_bonus) * rarity_bonus)

    def calculate_magic_power(self) -> int:
        artifact_bonus = self.artifact.magic_power if self.artifact else 0

        rarity_multiplier = {
            Rarity.COMMON: 1.0,
            Rarity.RARE: 1.4,
            Rarity.EPIC: 1.8,
            Rarity.LEGENDARY: 2.3,
            Rarity.MYTHIC: 3.0
        }

        rarity_bonus = rarity_multiplier.get(self.artifact.rarity, 1.0) if self.artifact else 1.0
        magic_bonus = self.magic // 3
        intelligence_bonus = self.intelligence // 4

        return int((artifact_bonus + magic_bonus + intelligence_bonus) * rarity_bonus)

    def get_current_weight(self) -> float:
        weight = 0
        if self.weapon:
            weight += self.weapon.weight
        if self.armor:
            weight += self.armor.weight
        if self.artifact:
            weight += self.artifact.weight
        for item in self.inventory:
            weight += item.weight
        return weight

    def can_equip(self, item: Item) -> bool:
        if isinstance(item, Weapon):
            if self.strength < item.required_strength:
                return False
            if self.magic < item.required_magic:
                return False
        elif isinstance(item, Artifact):
            if self.intelligence < item.required_intelligence:
                return False
        return self.get_current_weight() + item.weight <= self.max_weight

    def show_item_info(self, item: Item):
        print(f"\n=== {item.name} ===")
        print(f"Редкость: {item.rarity.value}")
        print(f"Описание: {item.description}")
        print(f"Вес: {item.weight}")
        print(f"Стоимость: {item.value} золота")

        if isinstance(item, Weapon):
            print(f"Тип: Оружие ({item.weapon_type})")
            print(f"Урон: {item.damage}")
            print(f"Уровень улучшения: {item.upgrade_level}")
            print(f"Требуемая сила: {item.required_strength}")
            print(f"Требуемая магия: {item.required_magic}")

            rarity_bonus = {
                Rarity.COMMON: "Без бонуса",
                Rarity.RARE: "+30% к урону",
                Rarity.EPIC: "+60% к урону",
                Rarity.LEGENDARY: "+100% к урону",
                Rarity.MYTHIC: "+150% к урону"
            }
            print(f"Бонус редкости: {rarity_bonus[item.rarity]}")

        elif isinstance(item, Armor):
            print(f"Тип: Броня ({item.armor_type})")
            print(f"Защита: {item.defense}")

            rarity_bonus = {
                Rarity.COMMON: "Без бонуса",
                Rarity.RARE: "+20% к защите",
                Rarity.EPIC: "+40% к защите",
                Rarity.LEGENDARY: "+70% к защите",
                Rarity.MYTHIC: "+100% к защите"
            }
            print(f"Бонус редкости: {rarity_bonus[item.rarity]}")

        elif isinstance(item, Artifact):
            print(f"Тип: Артефакт")
            print(f"Магическая сила: {item.magic_power}")
            print(f"Особое свойство: {item.special_ability}")
            print(f"Требуемый интеллект: {item.required_intelligence}")

            rarity_bonus = {
                Rarity.COMMON: "Без бонуса",
                Rarity.RARE: "+40% к магии",
                Rarity.EPIC: "+80% к магии",
                Rarity.LEGENDARY: "+130% к магии",
                Rarity.MYTHIC: "+200% к магии"
            }
            print(f"Бонус редкости: {rarity_bonus[item.rarity]}")

    def equip_weapon(self, weapon: Weapon):
        if self.can_equip(weapon):
            if self.weapon:
                self.inventory.append(self.weapon)
            self.weapon = weapon
            if weapon in self.inventory:
                self.inventory.remove(weapon)
            print(f"Экипировано оружие: {weapon.name}")
            self.show_item_info(weapon)
        else:
            print("Не удается экипировать оружие: недостаточно характеристик или перегруз!")

    def equip_armor(self, armor: Armor):
        if self.can_equip(armor):
            if self.armor:
                self.inventory.append(self.armor)
            self.armor = armor
            if armor in self.inventory:
                self.inventory.remove(armor)
            print(f"Экипирована броня: {armor.name}")
            self.show_item_info(armor)

    def equip_artifact(self, artifact: Artifact):
        if self.can_equip(artifact):
            if self.artifact:
                self.inventory.append(self.artifact)
            self.artifact = artifact
            if artifact in self.inventory:
                self.inventory.remove(artifact)
            print(f"Экипирован артефакт: {artifact.name}")
            self.show_item_info(artifact)

    def use_health_potion(self):
        if self.health_potions.quantity > 0:
            heal_amount = min(self.health_potions.healing, self.max_health - self.health)
            self.health += heal_amount
            self.health_potions.quantity -= 1
            print(f"💊 Использована посыпка с пяточек Патапима! Восстановлено {heal_amount} HP.")
            print(f"Осталось посыпки: {self.health_potions.quantity}")
            return True
        else:
            print("💊 У вас нет посыпки с пяточек Патапима!")
            return False

    def add_health_potion(self):
        self.health_potions.quantity += 1
        print(f"💊 Получена посыпка с пяточек Патапима! Теперь у вас {self.health_potions.quantity} штук.")

    def add_exp(self, exp: int):
        self.exp += exp
        print(f"Получено опыта: {exp}")

        while self.exp >= self.max_exp and self.level < 100:
            self.level_up()

    def level_up(self):
        self.level += 1
        self.exp -= self.max_exp
        self.max_exp = int(self.max_exp * 1.2)
        self.attribute_points += 1

        self.max_health += 5 + (self.endurance // 10)
        self.health = self.max_health

        print(f"\n🎉 УРОВЕНЬ ПОВЫШЕН! Теперь у вас {self.level} уровень!")
        print(f"Доступно очков прокачки: {self.attribute_points}")

    def improve_attribute(self, attribute: str):
        if self.attribute_points > 0:
            current_value = getattr(self, attribute)
            setattr(self, attribute, current_value + 1)
            self.attribute_points -= 1

            if attribute == "endurance":
                self.max_weight = self.endurance * 5
            elif attribute == "health":
                self.max_health += 5

            print(f"{attribute} улучшена до {getattr(self, attribute)}!")
        else:
            print("Нет очков прокачки!")

    def show_stats(self):
        print(f"\n=== ХАРАКТЕРИСТИКИ {self.name} ===")
        print(f"Класс: {self.char_class.value}")
        print(f"Уровень: {self.level} | EXP: {self.exp}/{self.max_exp}")
        print(f"Здоровье: {self.health}/{self.max_health}")
        print(f"ОК (Интеллект): {self.intelligence}")
        print(f"Сила: {self.strength}")
        print(f"Стойкость: {self.endurance}")
        print(f"Колдовство: {self.magic}")
        print(f"Очки прокачки: {self.attribute_points}")
        print(f"Золото: {self.gold}")
        print(f"Обскурумы: {sum(1 for o in self.obscurums.values() if o.obtained)}/4")
        print(f"💊 Посыпка с пяточек Патапима: {self.health_potions.quantity}")

        if self.weapon:
            print(f"\nОружие: {self.weapon.name} (Урон: {self.calculate_damage()})")
        if self.armor:
            print(f"Броня: {self.armor.name} (Защита: {self.calculate_defense()})")
        if self.artifact:
            print(f"Артефакт: {self.artifact.name} (Магия: {self.calculate_magic_power()})")


class Room:
    def __init__(self, room_type: str, difficulty: int):
        self.room_type = room_type
        self.difficulty = difficulty
        self.completed = False
        self.description = self._generate_description()

    def _generate_description(self) -> str:
        descriptions = {
            "enemy": ["Засада бобрито бандитов", "Сатурниты ждут вас",
                      "Тралалело танцуют угрожающе", "Патапимы нападают из леса"],
            "treasure": ["Сверкающая комната с сокровищами", "Забытый сундук с реликвиями",
                         "Сияющий артефакт в центре комнаты", "Сокровища потерянных путников"],
            "weapon_trader": ["Оружейник из мира Бобрито", "Кузнец зазеркалья",
                              "Торговец легендарным оружием", "Мастер клинков"],
            "spell_trader": ["Архимаг Сатурнита", "Хранитель древних знаний",
                             "Торговец запретными заклинаниями", "Магистр чар"],
            "empty": ["Тихая комната с треснувшими зеркалами", "Пустое помещение с шепотом эха",
                      "Заброшенная комната с мерцающим светом", "Безмолвный зал с искаженными отражениями"],
            "mini_boss": ["Логово хранителя уровня", "Комната зеркального титана",
                          "Зал искаженного защитника", "Тронный зал мини-босса"]
        }
        return random.choice(descriptions[self.room_type])


class Level:
    def __init__(self, level_num: int, chapter: Chapter):
        self.level_num = level_num
        self.chapter = chapter
        self.rooms: List[Room] = []
        self.current_room = 0
        self.completed = False
        self.mini_boss_defeated = False
        self._generate_rooms()

    def _generate_rooms(self):
        room_count = random.randint(5, 8)

        for i in range(room_count):
            room_type = random.choices(
                ["enemy", "treasure", "empty"],
                weights=[60, 20, 20]
            )[0]
            self.rooms.append(Room(room_type, self.level_num))

        if random.random() < 0.3:
            self.rooms.append(Room("weapon_trader", self.level_num))
        if random.random() < 0.3:
            self.rooms.append(Room("spell_trader", self.level_num))

        self.rooms.append(Room("mini_boss", self.level_num))

        mini_boss = self.rooms.pop()
        random.shuffle(self.rooms)
        self.rooms.append(mini_boss)

    def get_current_room(self) -> Room:
        return self.rooms[self.current_room]

    def move_to_next_room(self) -> bool:
        if self.current_room < len(self.rooms) - 1:
            self.current_room += 1
            return True
        else:
            self.completed = True
            return False


class Enemy:
    def __init__(self, name: str, health: int, damage: int, exp_reward: int, gold_reward: int):
        self.name = name
        self.health = health
        self.max_health = health
        self.damage = damage
        self.exp_reward = exp_reward
        self.gold_reward = gold_reward

    def take_damage(self, damage: int):
        self.health -= damage
        return self.health <= 0


class MiniBoss(Enemy):
    def __init__(self, name: str, health: int, damage: int, exp_reward: int, gold_reward: int, special_ability: str,
                 chapter: Chapter):
        super().__init__(name, health, damage, exp_reward, gold_reward)
        self.special_ability = special_ability
        self.chapter = chapter


class FinalBoss(Enemy):
    def __init__(self):
        super().__init__("Король Брейнрот", 500, 25, 1000, 500)
        self.phase = 1
        self.special_attacks = ["Удар бобрито", "Магия сатурниты", "Призыв тралалело"]


class Trader:
    def __init__(self, trader_type: str):
        self.trader_type = trader_type
        self.name = self._generate_name()
        self.inventory = self._generate_inventory()

    def _generate_name(self) -> str:
        names = {
            "weapon_trader": ["Громовержец", "Сталевар", "Клинкомант", "Оружейник"],
            "spell_trader": ["Архимаг", "Чародей", "Волшебник", "Магистр"]
        }
        return random.choice(names[self.trader_type])

    def _generate_inventory(self) -> List[Item]:
        if self.trader_type == "weapon_trader":
            return [
                Weapon(
                    name="Стальной меч",
                    rarity=Rarity.COMMON,
                    power=5,
                    weight=10.0,
                    value=50,
                    description="Надежный меч из качественной стали.",
                    damage=8,
                    weapon_type="physical",
                    required_strength=10
                ),
                Weapon(
                    name="Серебряный клинок",
                    rarity=Rarity.RARE,
                    power=8,
                    weight=8.0,
                    value=120,
                    description="Клинок из чистого серебра, эффективный против нежити.",
                    damage=12,
                    weapon_type="physical",
                    required_strength=12
                ),
                Weapon(
                    name="Посох магии",
                    rarity=Rarity.RARE,
                    power=10,
                    weight=6.0,
                    value=150,
                    description="Посох, усиливающий магические способности владельца.",
                    damage=10,
                    weapon_type="staff",
                    required_magic=15
                ),
                Armor(
                    name="Стальная кираса",
                    rarity=Rarity.COMMON,
                    power=8,
                    weight=15.0,
                    value=80,
                    description="Прочная стальная кираса для средней защиты.",
                    defense=10,
                    armor_type="medium"
                ),
            ]
        else:
            return [
                Artifact(
                    name="Амулет мудрости",
                    rarity=Rarity.COMMON,
                    power=5,
                    weight=1.0,
                    value=60,
                    description="Амулет, повышающий умственные способности.",
                    magic_power=8,
                    special_ability="+5 к интеллекту",
                    required_intelligence=8
                ),
                Artifact(
                    name="Кольцо силы",
                    rarity=Rarity.RARE,
                    power=8,
                    weight=0.5,
                    value=120,
                    description="Кольцо, усиливающее магическую мощь.",
                    magic_power=12,
                    special_ability="+10 к магии",
                    required_intelligence=12
                ),
                Weapon(
                    name="Магическая печать",
                    rarity=Rarity.RARE,
                    power=7,
                    weight=2.0,
                    value=100,
                    description="Печать для кастования простых заклинаний.",
                    damage=9,
                    weapon_type="magic_seal",
                    required_magic=10
                ),
            ]


class Game:
    def __init__(self):
        self.player: Optional[Character] = None
        self.current_chapter = Chapter.PATAPIM_FOREST
        self.current_level_num = 1
        self.current_level: Optional[Level] = None
        self.chapter_levels = {
            Chapter.PATAPIM_FOREST: 3,
            Chapter.TRALALELO_BEACH: 2,
            Chapter.BITCH_HOUSES: 2,
            Chapter.CRIMINAL: 2
        }
        self.game_over = False
        self.final_boss_defeated = False
        self.save_file = "brainrot_save.json"

        self.weapons = self._create_weapons()
        self.armors = self._create_armors()
        self.artifacts = self._create_artifacts()
        self.spells = self._create_spells()
        self.enemies = self._create_enemies()

    def _create_weapons(self) -> List[Weapon]:
        return [
            Weapon(
                name="Железный меч",
                rarity=Rarity.COMMON,
                power=5,
                weight=12.0,
                value=25,
                description="Простой железный меч для начинающих воинов.",
                damage=8,
                weapon_type="physical",
                required_strength=10
            ),
            Weapon(
                name="Стальной кинжал",
                rarity=Rarity.COMMON,
                power=4,
                weight=3.0,
                value=20,
                description="Легкий и быстрый кинжал для скрытных атак.",
                damage=6,
                weapon_type="physical",
                required_strength=8
            ),
            Weapon(
                name="Двуручный меч",
                rarity=Rarity.RARE,
                power=8,
                weight=20.0,
                value=50,
                description="Мощный двуручный меч для сокрушительных ударов.",
                damage=12,
                weapon_type="physical",
                required_strength=15
            ),
            Weapon(
                name="Катана отражений",
                rarity=Rarity.EPIC,
                power=12,
                weight=8.0,
                value=100,
                description="Легендарная катана, способная отражать заклинания.",
                damage=15,
                weapon_type="physical",
                required_strength=12
            ),
            Weapon(
                name="Молот разбитых зеркал",
                rarity=Rarity.LEGENDARY,
                power=18,
                weight=25.0,
                value=200,
                description="Древний молот, созданный из осколков магических зеркал.",
                damage=20,
                weapon_type="physical",
                required_strength=18
            ),

            Weapon(
                name="Печать новичка",
                rarity=Rarity.COMMON,
                power=3,
                weight=1.0,
                value=30,
                description="Базовая печать для начинающих магов.",
                damage=4,
                weapon_type="magic_seal",
                required_magic=5
            ),
            Weapon(
                name="Печать мудреца",
                rarity=Rarity.RARE,
                power=6,
                weight=2.0,
                value=60,
                description="Печать, хранящая знания древних магов.",
                damage=6,
                weapon_type="magic_seal",
                required_magic=10
            ),
            Weapon(
                name="Печать архимага",
                rarity=Rarity.LEGENDARY,
                power=12,
                weight=3.0,
                value=150,
                description="Мощнейшая печать, доступная только архимагам.",
                damage=10,
                weapon_type="magic_seal",
                required_magic=20
            ),

            Weapon(
                name="Посох новичка",
                rarity=Rarity.COMMON,
                power=4,
                weight=5.0,
                value=40,
                description="Простой посох для учеников магии.",
                damage=5,
                weapon_type="staff",
                required_magic=8
            ),
            Weapon(
                name="Посох элементов",
                rarity=Rarity.RARE,
                power=8,
                weight=7.0,
                value=80,
                description="Посох, контролирующий силы природы.",
                damage=8,
                weapon_type="staff",
                required_magic=15
            ),
            Weapon(
                name="Посох вечности",
                rarity=Rarity.LEGENDARY,
                power=15,
                weight=10.0,
                value=180,
                description="Древний посох, хранящий магию веков.",
                damage=12,
                weapon_type="staff",
                required_magic=25
            ),
        ]

    def _create_armors(self) -> List[Armor]:
        return [
            Armor(
                name="Кожаный доспех",
                rarity=Rarity.COMMON,
                power=3,
                weight=8.0,
                value=20,
                description="Легкий доспех из прочной кожи.",
                defense=5,
                armor_type="light"
            ),
            Armor(
                name="Кольчуга",
                rarity=Rarity.COMMON,
                power=6,
                weight=15.0,
                value=35,
                description="Гибкая кольчуга для средней защиты.",
                defense=8,
                armor_type="medium"
            ),
            Armor(
                name="Латный доспех",
                rarity=Rarity.RARE,
                power=12,
                weight=25.0,
                value=60,
                description="Тяжелый латный доспех максимальной защиты.",
                defense=15,
                armor_type="heavy"
            ),
            Armor(
                name="Доспех зеркального стража",
                rarity=Rarity.EPIC,
                power=18,
                weight=20.0,
                value=120,
                description="Доспех стражей зазеркалья с магическими свойствами.",
                defense=20,
                armor_type="medium"
            ),
            Armor(
                name="Броня короля отражений",
                rarity=Rarity.LEGENDARY,
                power=25,
                weight=30.0,
                value=250,
                description="Легендарная броня правителя зеркального мира.",
                defense=25,
                armor_type="heavy"
            ),
        ]

    def _create_artifacts(self) -> List[Artifact]:
        return [
            Artifact(
                name="Амулет здоровья",
                rarity=Rarity.COMMON,
                power=5,
                weight=1.0,
                value=30,
                description="Амулет, увеличивающий жизненную силу владельца.",
                magic_power=10,
                special_ability="+20 к максимальному здоровью",
                required_intelligence=5
            ),
            Artifact(
                name="Кольцо маны",
                rarity=Rarity.RARE,
                power=8,
                weight=0.5,
                value=50,
                description="Кольцо, расширяющее магические возможности.",
                magic_power=15,
                special_ability="+10 к ОК",
                required_intelligence=10
            ),
            Artifact(
                name="Око пророчества",
                rarity=Rarity.EPIC,
                power=12,
                weight=2.0,
                value=100,
                description="Мистический артефакт, дающий glimpses будущего.",
                magic_power=25,
                special_ability="Шанс предвидеть атаку",
                required_intelligence=15
            ),
            Artifact(
                name="Сердце феникса",
                rarity=Rarity.LEGENDARY,
                power=20,
                weight=3.0,
                value=200,
                description="Легендарный артефакт, способный воскрешать владельца.",
                magic_power=40,
                special_ability="Воскрешение после смерти",
                required_intelligence=20
            ),
            Artifact(
                name="Зеркало душ",
                rarity=Rarity.MYTHIC,
                power=30,
                weight=5.0,
                value=500,
                description="Древнейший артефакт, отражающий истинную природу магии.",
                magic_power=60,
                special_ability="Удваивает магическую силу",
                required_intelligence=25
            ),
        ]

    def _create_spells(self) -> List[Spell]:
        return [
            Spell("Огненный шар", 5, 8, 1, "Базовое огненное заклинание"),
            Spell("Ледяная стрела", 4, 6, 1, "Заморозка противника"),
            Spell("Удар молнии", 6, 10, 3, "Электрический разряд"),
            Spell("Зеркальный щит", 8, 0, 5, "Создает защитный барьер"),
            Spell("Призыв тени", 10, 12, 7, "Призывает помощника из теней"),
            Spell("Разрушение реальности", 20, 25, 15, "Мощное заклинание искажения"),
        ]

    def _create_enemies(self) -> Dict[str, Enemy]:
        return {
            "bobrito_bandit": Enemy("Бобрито Бандит", 30, 8, 15, 10),
            "saturnita_mage": Enemy("Маг Сатурнита", 25, 12, 20, 15),
            "tralalelo_dancer": Enemy("Танцор Тралалело", 50, 10, 25, 20),
            "patapim_warrior": Enemy("Воин Патапим", 35, 15, 30, 25),
        }

    def _create_mini_boss(self, level_num: int, chapter: Chapter) -> MiniBoss:
        bosses = [
            MiniBoss("Хранитель леса Патапима", 80, 15, 100, 50, "Отражение атаки", chapter),
            MiniBoss("Повелитель пляжа Тралалело", 70, 18, 120, 60, "Искажение пространства", chapter),
            MiniBoss("Королева домиков Бонеки", 90, 20, 150, 75, "Призыв помощников", chapter),
        ]
        boss = random.choice(bosses)
        boss.health += level_num * 10
        boss.damage += level_num // 2
        boss.exp_reward += level_num * 5
        boss.gold_reward += level_num * 3
        return boss

    def show_main_menu(self):
        while True:
            print("\n" + "=" * 50)
            print("           ****** BRAINROT REALMS ******")
            print("=" * 50)
            print("            Powered by DMK")
            print("\nГЛАВНОЕ МЕНЮ:")
            print("1. Новая игра")
            print("2. Продолжить игру")
            print("3. Выйти из игры")
            print("=" * 50)

            choice = input("Выберите вариант: ")

            if choice == "1":
                self._create_character()
                self._game_loop()
                break
            elif choice == "2":
                if self._load_game():
                    self._game_loop()
                    break
                else:
                    print("Сохранение не найдено! Начните новую игру.")
            elif choice == "3":
                print("До свидания!")
                exit()
            else:
                print("Неверный выбор! Попробуйте снова.")

    def _create_character(self):
        print("\n" + "=" * 50)
        print("           СОЗДАНИЕ ПЕРСОНАЖА")
        print("=" * 50)
        name = input("Введите имя вашего персонажа: ")

        print("\nВыберите класс персонажа:")
        classes = list(CharacterClass)
        for i, char_class in enumerate(classes, 1):
            print(f"{i}. {char_class.value}")

        print("\nОписание классов:")
        print("⚔️  Бобрито Бандито - высокая сила и здоровье, тяжелое оружие и броня")
        print("🔮 Сатурнита - могущественные заклинания, высокий интеллект и магия")
        print("🗡️  Тралалело Тралала - ловкость и скорость, скрытные атаки")
        print("🛡️  Брр Брр Патапим - сбалансированный боец с магией и защитой")
        print("🏹 Бонека Амбалабу - меткие атаки на расстоянии")

        while True:
            try:
                choice = int(input("\nВаш выбор (1-5): "))
                if 1 <= choice <= 5:
                    char_class = classes[choice - 1]
                    self.player = Character(name, char_class)

                    print(f"\n✅ Персонаж {name} создан!")
                    print(f"Класс: {char_class.value}")
                    self.player.show_stats()

                    print(f"\nНачальное снаряжение:")
                    print(f"Оружие: {self.player.weapon.name}")
                    print(f"Броня: {self.player.armor.name}")
                    if self.player.spells:
                        print("Заклинания:", ", ".join([spell.name for spell in self.player.spells]))
                    print(f"💊 Посыпка с пяточек Патапима: {self.player.health_potions.quantity}")

                    break
                else:
                    print("Пожалуйста, выберите число от 1 до 5")
            except ValueError:
                print("Пожалуйста, введите число!")

        self.current_level = Level(1, self.current_chapter)

    def _save_game(self):
        save_data = {
            "player": {
                "name": self.player.name,
                "char_class": self.player.char_class.value,
                "level": self.player.level,
                "exp": self.player.exp,
                "max_exp": self.player.max_exp,
                "gold": self.player.gold,
                "health": self.player.health,
                "max_health": self.player.max_health,
                "intelligence": self.player.intelligence,
                "strength": self.player.strength,
                "endurance": self.player.endurance,
                "magic": self.player.magic,
                "attribute_points": self.player.attribute_points,
                "inventory": [asdict(item) for item in self.player.inventory],
                "obscurums": {chap.value: obscurum.obtained for chap, obscurum in self.player.obscurums.items()},
                "health_potions": self.player.health_potions.quantity
            },
            "game_state": {
                "current_chapter": self.current_chapter.value,
                "current_level_num": self.current_level_num,
                "final_boss_defeated": self.final_boss_defeated
            }
        }

        with open(self.save_file, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=2)

        print("Игра сохранена!")

    def _load_game(self) -> bool:
        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)

            char_class = CharacterClass(save_data["player"]["char_class"])
            self.player = Character(save_data["player"]["name"], char_class)

            for attr in ["level", "exp", "max_exp", "gold", "health", "max_health",
                         "intelligence", "strength", "endurance", "magic", "attribute_points"]:
                setattr(self.player, attr, save_data["player"][attr])

            for chap_str, obtained in save_data["player"]["obscurums"].items():
                chapter = Chapter(chap_str)
                self.player.obscurums[chapter].obtained = obtained

            self.player.health_potions.quantity = save_data["player"]["health_potions"]

            self.current_chapter = Chapter(save_data["game_state"]["current_chapter"])
            self.current_level_num = save_data["game_state"]["current_level_num"]
            self.final_boss_defeated = save_data["game_state"]["final_boss_defeated"]

            self.current_level = Level(self.current_level_num, self.current_chapter)

            print("Игра загружена успешно!")
            return True

        except FileNotFoundError:
            return False
        except Exception as e:
            print(f"Ошибка загрузки: {e}")
            return False

    def _handle_player_death(self):
        print("\n💀 ВЫ ПАЛИ В БОЮ...")
        print("Но магия Обскурумов возвращает вас к жизни!")

        gold_loss = max(10, self.player.gold // 4)
        self.player.gold -= gold_loss
        print(f"Вы потеряли {gold_loss} золота из-за смерти.")

        self.player.health = self.player.max_health
        self.player.health_potions.quantity = max(1, self.player.health_potions.quantity)

        print(f"💚 Здоровье полностью восстановлено!")
        print(f"💊 Посыпка с пяточек Патапима: {self.player.health_potions.quantity}")

        self.current_level = Level(self.current_level_num, self.current_chapter)
        self._save_game()

    def _show_chapter_selection(self):
        while True:
            print("\n" + "=" * 50)
            print("           ПУТЕШЕСТВИЕ ЧЕРЕЗ BRAINROT МИРЫ")
            print("=" * 50)

            chapters = list(Chapter)
            for i, chapter in enumerate(chapters, 1):
                obscurum_status = "✅" if (chapter in self.player.obscurums and
                                          self.player.obscurums[chapter].obtained) else "❌"
                if chapter == Chapter.CRIMINAL:
                    access = "✅ Доступно" if self.player.has_all_obscurums() else "❌ Требуются Обскурумы"
                else:
                    access = "✅ Доступно"

                print(f"{i}. {chapter.value} {obscurum_status} {access}")

            print(f"\nСобрано Обскурумов: {sum(1 for o in self.player.obscurums.values() if o.obtained)}/4")
            print("0. Вернуться в игру")
            print("=" * 50)

            try:
                choice = int(input("Выберите главу для путешествия: "))
                if choice == 0:
                    return
                elif 1 <= choice <= len(chapters):
                    selected_chapter = chapters[choice - 1]

                    if selected_chapter == Chapter.CRIMINAL and not self.player.has_all_obscurums():
                        print("❌ Вам нужны все четыре Обскурума для открытия портала в Бандитский мир Бобрито!")
                        print("   Обскурумы - древние артефакты, позволяющие проходить сквозь зеркала.")
                        continue

                    self.current_chapter = selected_chapter
                    self.current_level_num = 1
                    self.current_level = Level(self.current_level_num, self.current_chapter)
                    print(f"\n🔮 Активируем Обскурумы... Перемещаемся в {selected_chapter.value}...")
                    break
                else:
                    print("Неверный выбор!")
            except ValueError:
                print("Пожалуйста, введите число!")

    def _show_player_menu(self):
        while True:
            print("\n" + "=" * 50)
            print("           МЕНЮ ИГРОКА")
            print("=" * 50)
            print(f"Персонаж: {self.player.name} ({self.player.char_class.value})")
            print(f"Уровень: {self.player.level} | Здоровье: {self.player.health}/{self.player.max_health}")
            print(f"ОК: {self.player.intelligence} | Сила: {self.player.strength}")
            print(f"Стойкость: {self.player.endurance} | Колдовство: {self.player.magic}")
            print(f"Золото: {self.player.gold} | EXP: {self.player.exp}/{self.player.max_exp}")
            print(f"Очки прокачки: {self.player.attribute_points}")
            print(f"Обскурумы: {sum(1 for o in self.player.obscurums.values() if o.obtained)}/4")
            print("\n1. Прокачать характеристику")
            print("2. Просмотреть инвентарь")
            print("3. Путешествие через brainrot миры")
            print("4. Показать характеристики")
            print("5. Сохранить игру")
            print("0. Вернуться в игру")
            print("=" * 50)

            choice = input("Выберите вариант: ")

            if choice == "1" and self.player.attribute_points > 0:
                self._level_up_menu()
            elif choice == "2":
                self._show_inventory()
            elif choice == "3":
                self._show_chapter_selection()
            elif choice == "4":
                self.player.show_stats()
            elif choice == "5":
                self._save_game()
            elif choice == "0":
                break
            else:
                print("Неверный выбор или нет очков прокачки!")

    def _level_up_menu(self):
        print("\nПРОКАЧКА ХАРАКТЕРИСТИК:")
        print(f"Доступно очков: {self.player.attribute_points}")
        print("1. Здоровье (+5 к максимуму)")
        print("2. Интеллект (ОК) - увеличивает магическую силу")
        print("3. Сила - увеличивает физический урон")
        print("4. Стойкость - увеличивает переносимый вес и защиту")
        print("5. Колдовство - увеличивает запас маны")
        print("0. Назад")

        choice = input("Выберите характеристику: ")
        attributes = {"1": "health", "2": "intelligence", "3": "strength", "4": "endurance", "5": "magic"}

        if choice in attributes:
            self.player.improve_attribute(attributes[choice])
        elif choice == "0":
            return
        else:
            print("Неверный выбор!")

    def _show_inventory(self):
        while True:
            print("\nИНВЕНТАРЬ:")
            if not self.player.inventory:
                print("Пусто")
                return

            for i, item in enumerate(self.player.inventory, 1):
                if isinstance(item, Weapon):
                    type_str = "Оружие"
                elif isinstance(item, Armor):
                    type_str = "Броня"
                else:
                    type_str = "Артефакт"
                print(f"{i}. {item.name} [{type_str}] ({item.rarity.value}) - {item.value} золота")

            print("\nДействия:")
            print("1. Экипировать предмет")
            print("2. Просмотреть информацию о предмете")
            print("0. Назад")

            try:
                choice = int(input("Выберите действие: "))
                if choice == 0:
                    return
                elif choice == 1:
                    self._equip_from_inventory()
                elif choice == 2:
                    self._view_item_info_from_inventory()
                else:
                    print("Неверный выбор!")
            except ValueError:
                print("Пожалуйста, введите число!")

    def _equip_from_inventory(self):
        try:
            choice = int(input("Выберите предмет для экипировки: "))
            if 1 <= choice <= len(self.player.inventory):
                item = self.player.inventory[choice - 1]
                if isinstance(item, Weapon):
                    self.player.equip_weapon(item)
                elif isinstance(item, Armor):
                    self.player.equip_armor(item)
                elif isinstance(item, Artifact):
                    self.player.equip_artifact(item)
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _view_item_info_from_inventory(self):
        try:
            choice = int(input("Выберите предмет для просмотра информации: "))
            if 1 <= choice <= len(self.player.inventory):
                item = self.player.inventory[choice - 1]
                self.player.show_item_info(item)
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _weapon_trader_room(self):
        trader = Trader("weapon_trader")
        print(f"\n🛒 ВСТРЕЧА С ТОРГОВЦЕМ: {trader.name} 🛒")

        while True:
            print("\nУслуги оружейника:")
            print("1. Купить оружие")
            print("2. Улучшить текущее оружие")
            print("3. Просмотреть информацию о предметах")
            print("0. Уйти")

            choice = input("Ваш выбор: ")

            if choice == "1":
                self._buy_weapon(trader)
            elif choice == "2":
                self._upgrade_weapon()
            elif choice == "3":
                self._show_items_info(trader)
            elif choice == "0":
                return
            else:
                print("Неверный выбор!")

    def _show_items_info(self, trader: Trader):
        print("\n📖 ИНФОРМАЦИЯ О ПРЕДМЕТАХ:")
        for i, item in enumerate(trader.inventory, 1):
            print(f"\n--- Предмет {i} ---")
            self.player.show_item_info(item)

    def _buy_weapon(self, trader: Trader):
        print("\nАссортимент оружия и брони:")
        for i, item in enumerate(trader.inventory, 1):
            print(f"{i}. {item.name} ({item.rarity.value}) - {item.value} золота")

        print("0. Назад")

        try:
            choice = int(input("Выберите предмет для покупки: "))
            if choice == 0:
                return
            elif 1 <= choice <= len(trader.inventory):
                item = trader.inventory[choice - 1]
                if self.player.gold >= item.value:
                    self.player.gold -= item.value
                    self.player.inventory.append(item)
                    print(f"Вы купили {item.name}!")
                    self.player.show_item_info(item)
                else:
                    print("Недостаточно золота!")
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _upgrade_weapon(self):
        if not self.player.weapon:
            print("У вас нет оружия для улучшения!")
            return

        current_weapon = self.player.weapon
        upgrade_cost = (current_weapon.upgrade_level + 1) * 50

        print(f"\nУлучшение оружия: {current_weapon.name}")
        print(f"Текущий уровень: {current_weapon.upgrade_level}")
        print(f"Текущий урон: {current_weapon.damage}")
        print(f"Следующий уровень улучшения: {upgrade_cost} золота")
        print(f"Новый урон: {current_weapon.damage + 2}")

        if self.player.gold >= upgrade_cost:
            confirm = input("Улучшить оружие? (да/нет): ").lower()
            if confirm == "да":
                self.player.gold -= upgrade_cost
                current_weapon.upgrade_level += 1
                current_weapon.damage += 2
                print(f"✅ Оружие улучшено до уровня {current_weapon.upgrade_level}!")
                print(f"Новый урон: {current_weapon.damage}")
            else:
                print("Улучшение отменено.")
        else:
            print("Недостаточно золота для улучшения!")

    def _spell_trader_room(self):
        trader = Trader("spell_trader")
        print(f"\n🔮 ВСТРЕЧА С ЧАРОДЕЕМ: {trader.name} 🔮")
        print("Ассортимент артефактов и магических предметов:")

        for i, item in enumerate(trader.inventory, 1):
            print(f"{i}. {item.name} ({item.rarity.value}) - {item.value} золота")

        print("0. Уйти")

        try:
            choice = int(input("Выберите предмет для покупки: "))
            if choice == 0:
                return
            elif 1 <= choice <= len(trader.inventory):
                item = trader.inventory[choice - 1]
                if self.player.gold >= item.value:
                    self.player.gold -= item.value
                    self.player.inventory.append(item)
                    print(f"Вы купили {item.name}!")
                    self.player.show_item_info(item)
                else:
                    print("Недостаточно золота!")
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _game_loop(self):
        while not self.game_over and not self.final_boss_defeated:
            if not self.current_level:
                self.current_level = Level(self.current_level_num, self.current_chapter)

            print(f"\n=== {self.current_chapter.value} - Уровень {self.current_level_num} ===")
            print(f"Комната {self.current_level.current_room + 1} из {len(self.current_level.rooms)}")

            print("\nДоступные действия:")
            print("1. Исследовать комнату")
            print("2. Меню игрока")
            print("3. Сохранить и выйти")

            choice = input("Ваш выбор: ")

            if choice == "1":
                self._handle_room()

                if self.current_level.completed:
                    if self.current_level_num < self.chapter_levels[self.current_chapter]:
                        self.current_level_num += 1
                        self.current_level = None
                        self._save_game()
                    else:
                        if self.current_chapter != Chapter.CRIMINAL:
                            self._chapter_complete()
                        else:
                            self._final_boss_battle()
            elif choice == "2":
                self._show_player_menu()
            elif choice == "3":
                self._save_game()
                print("Игра сохранена. Возвращайтесь скорее!")
                return
            else:
                print("Неверный выбор!")

        if self.final_boss_defeated:
            self._victory_ending()
        elif self.game_over:
            print("\n💀 ИГРА ОКОНЧЕНА 💀")

    def _handle_room(self):
        room = self.current_level.get_current_room()
        print(f"\n{room.description}")

        if room.room_type == "enemy":
            self._combat_encounter()
        elif room.room_type == "treasure":
            self._treasure_room()
        elif room.room_type == "weapon_trader":
            self._weapon_trader_room()
        elif room.room_type == "spell_trader":
            self._spell_trader_room()
        elif room.room_type == "empty":
            print("Вы отдыхаете и восстанавливаете силы...")
            self.player.health = min(self.player.health + 20, self.player.max_health)
            self.player.intelligence = min(self.player.intelligence + 10, self.player.magic * 2)
        elif room.room_type == "mini_boss":
            self._mini_boss_encounter()

        room.completed = True

        if not self.current_level.move_to_next_room():
            print("\n✅ Уровень пройден!")

    def _combat_encounter(self):
        enemy_name = random.choice(list(self.enemies.keys()))
        enemy = self.enemies[enemy_name]

        chapter_multiplier = list(Chapter).index(self.current_chapter) + 1
        enhanced_enemy = Enemy(
            enemy.name,
            enemy.health * chapter_multiplier,
            enemy.damage + chapter_multiplier * 2,
            enemy.exp_reward * chapter_multiplier,
            enemy.gold_reward * chapter_multiplier
        )

        print(f"\n⚔️ ВСТРЕЧА С ВРАГОМ: {enhanced_enemy.name} ⚔️")

        while enhanced_enemy.health > 0 and self.player.health > 0:
            print(f"\nВаше здоровье: {self.player.health}/{self.player.max_health}")
            print(f"💊 Посыпка: {self.player.health_potions.quantity}")
            print(f"Здоровье {enhanced_enemy.name}: {enhanced_enemy.health}/{enhanced_enemy.max_health}")

            print("\nВыберите действие:")
            print("1. Атаковать оружием")
            print("2. Использовать заклинание")
            print("3. Использовать предмет")
            print("4. Использовать посыпку с пяточек Патапима")
            print("5. Попытаться убежать")

            choice = input("Ваш выбор: ")

            if choice == "1":
                self._weapon_attack(enhanced_enemy)
            elif choice == "2":
                self._cast_spell(enhanced_enemy)
            elif choice == "3":
                self._use_item()
            elif choice == "4":
                if self.player.use_health_potion():
                    continue
            elif choice == "5":
                if self._attempt_escape():
                    print("Вы успешно сбежали!")
                    return
                else:
                    print("Не удалось сбежать!")
            else:
                print("Неверный выбор!")
                continue

            if enhanced_enemy.health > 0 and choice != "4":
                self._enemy_attack(enhanced_enemy)

        if self.player.health > 0:
            print(f"\n✅ {enhanced_enemy.name} побежден!")
            self.player.add_exp(enhanced_enemy.exp_reward)
            self.player.gold += enhanced_enemy.gold_reward
            print(f"Получено золота: {enhanced_enemy.gold_reward}")
        else:
            self._handle_player_death()

    def _weapon_attack(self, enemy: Enemy):
        roll = Dice.d16()
        print(f"Бросок кубика: {roll}")

        if roll <= 4:
            print("Критический промах! Вы теряете равновесие.")
        elif roll <= 8:
            print("Промах! Атака не достигла цели.")
        elif roll <= 12:
            damage = self.player.calculate_damage() // 2
            enemy.take_damage(damage)
            print(f"Попадание! Нанесено {damage} урона.")
        elif roll <= 15:
            damage = self.player.calculate_damage()
            enemy.take_damage(damage)
            print(f"Хороший удар! Нанесено {damage} урона.")
        else:
            damage = self.player.calculate_damage() * 2
            enemy.take_damage(damage)
            print(f"КРИТИЧЕСКИЙ УДАР! Нанесено {damage} урона!")

    def _cast_spell(self, enemy: Enemy):
        if not self.player.spells:
            print("У вас нет заклинаний!")
            return

        print("\nДоступные заклинания:")
        for i, spell in enumerate(self.player.spells, 1):
            print(f"{i}. {spell.name} (стоимость: {spell.cost} ОК)")

        try:
            choice = int(input("Выберите заклинание: ")) - 1
            if 0 <= choice < len(self.player.spells):
                spell = self.player.spells[choice]

                if self.player.intelligence >= spell.cost:
                    self.player.intelligence -= spell.cost

                    roll = Dice.d16()
                    print(f"Бросок кубика для заклинания: {roll}")

                    if roll <= 3:
                        print("Заклинание не сработало! Магия рассеялась.")
                    elif roll <= 10:
                        enemy.take_damage(spell.damage // 2)
                        print(f"Заклинание частично успешно! Нанесено {spell.damage // 2} урона.")
                    else:
                        enemy.take_damage(spell.damage)
                        print(f"Заклинание успешно! Нанесено {spell.damage} урона.")
                else:
                    print("Недостаточно ОК для этого заклинания!")
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _use_item(self):
        if not self.player.inventory:
            print("Инвентарь пуст!")
            return

        print("\nИнвентарь:")
        for i, item in enumerate(self.player.inventory, 1):
            print(f"{i}. {item.name} ({item.rarity.value})")

        try:
            choice = int(input("Выберите предмет: ")) - 1
            if 0 <= choice < len(self.player.inventory):
                item = self.player.inventory[choice]
                self._apply_item_effect(item)
                self.player.inventory.remove(item)
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _apply_item_effect(self, item: Item):
        roll = Dice.d16()
        print(f"Бросок кубика для предмета: {roll}")

        if isinstance(item, Weapon):
            if roll > 8:
                self.player.equip_weapon(item)
            else:
                print("Не удалось использовать оружие!")
        elif isinstance(item, Armor):
            if roll > 6:
                self.player.equip_armor(item)
            else:
                print("Не удалось надеть броню!")
        elif isinstance(item, Artifact):
            if roll > 10:
                self.player.equip_artifact(item)
            else:
                print("Артефакт не подчиняется вам!")

    def _attempt_escape(self) -> bool:
        roll = Dice.d16()
        return roll > 12

    def _enemy_attack(self, enemy: Enemy):
        roll = Dice.d16()

        if roll <= 4:
            print(f"{enemy.name} промахивается!")
        elif roll <= 12:
            damage = max(1, enemy.damage - self.player.calculate_defense() // 2)
            self.player.health -= damage
            print(f"{enemy.name} атакует! Вы получаете {damage} урона.")
        else:
            damage = max(1, enemy.damage * 2 - self.player.calculate_defense())
            self.player.health -= damage
            print(f"{enemy.name} наносит критический удар! Вы получаете {damage} урона!")

    def _treasure_room(self):
        print("\n💰 КОМНАТА С СОКРОВИЩАМИ 💰")
        roll = Dice.d16()

        if roll <= 8:
            gold = random.randint(20, 50)
            self.player.gold += gold
            print(f"Вы нашли {gold} золота!")
        elif roll <= 14:
            items = [item for item in self.weapons + self.armors + self.artifacts if
                     item.rarity in [Rarity.COMMON, Rarity.RARE]]
            treasure = random.choice(items)
            self.player.inventory.append(treasure)
            print(f"Вы нашли {treasure.name} ({treasure.rarity.value})!")
        else:
            rare_items = [item for item in self.weapons + self.armors + self.artifacts if item.rarity == Rarity.EPIC]
            if rare_items:
                treasure = random.choice(rare_items)
                self.player.inventory.append(treasure)
                print(f"ВЫ НАШЛИ ЭПИЧЕСКИЙ ПРЕДМЕТ: {treasure.name}!")

    def _mini_boss_encounter(self):
        mini_boss = self._create_mini_boss(self.current_level_num, self.current_chapter)
        print(f"\n🐉 МИНИ-БОСС: {mini_boss.name} 🐉")
        print(f"Способность: {mini_boss.special_ability}")

        while mini_boss.health > 0 and self.player.health > 0:
            print(f"\nВаше здоровье: {self.player.health}/{self.player.max_health}")
            print(f"💊 Посыпка: {self.player.health_potions.quantity}")
            print(f"Здоровье {mini_boss.name}: {mini_boss.health}/{mini_boss.max_health}")

            print("\nВыберите действие:")
            print("1. Атаковать оружием")
            print("2. Использовать заклинание")
            print("3. Использовать предмет")
            print("4. Использовать посыпку с пяточек Патапима")

            choice = input("Ваш выбор: ")

            if choice == "1":
                self._boss_weapon_attack(mini_boss)
            elif choice == "2":
                self._boss_spell_attack(mini_boss)
            elif choice == "3":
                self._use_item()
            elif choice == "4":
                if self.player.use_health_potion():
                    continue
            else:
                print("Неверный выбор!")
                continue

            if mini_boss.health > 0 and choice != "4":
                self._boss_attack(mini_boss)

        if self.player.health > 0:
            print(f"\n✅ {mini_boss.name} побежден!")
            self.player.add_exp(mini_boss.exp_reward)
            self.player.gold += mini_boss.gold_reward
            self.current_level.mini_boss_defeated = True

            if mini_boss.chapter in self.player.obscurums and not self.player.obscurums[mini_boss.chapter].obtained:
                self.player.obscurums[mini_boss.chapter].obtained = True
                print(f"🔮 ПОЛУЧЕН ОБСКУРУМ {mini_boss.chapter.value}!")
                print("   Древний хрустальный куб с символами позволяет проходить сквозь зеркала!")

            reward = random.choice([item for item in self.weapons + self.armors + self.artifacts if
                                    item.rarity in [Rarity.RARE, Rarity.EPIC]])
            self.player.inventory.append(reward)
            print(f"Получена награда: {reward.name} ({reward.rarity.value})")
        else:
            self._handle_player_death()

    def _boss_weapon_attack(self, boss: MiniBoss):
        roll = Dice.d16()
        print(f"Бросок кубика: {roll}")

        if roll <= 6:
            print("Босс парирует вашу атаку!")
        elif roll <= 10:
            damage = self.player.calculate_damage() // 3
            boss.take_damage(damage)
            print(f"Слабый удар! Нанесено {damage} урона.")
        elif roll <= 14:
            damage = self.player.calculate_damage() // 2
            boss.take_damage(damage)
            print(f"Попадание! Нанесено {damage} урона.")
        else:
            damage = self.player.calculate_damage()
            boss.take_damage(damage)
            print(f"Отличный удар! Нанесено {damage} урона.")

    def _boss_spell_attack(self, boss: MiniBoss):
        if not self.player.spells:
            print("У вас нет заклинаний!")
            return

        print("\nДоступные заклинания:")
        for i, spell in enumerate(self.player.spells, 1):
            print(f"{i}. {spell.name} (стоимость: {spell.cost} ОК)")

        try:
            choice = int(input("Выберите заклинание: ")) - 1
            if 0 <= choice < len(self.player.spells):
                spell = self.player.spells[choice]

                if self.player.intelligence >= spell.cost:
                    self.player.intelligence -= spell.cost

                    roll = Dice.d16()
                    print(f"Бросок кубика для заклинания: {roll}")

                    if roll <= 6:
                        print("Босс сопротивляется вашему заклинанию!")
                    elif roll <= 12:
                        boss.take_damage(spell.damage // 2)
                        print(f"Заклинание частично эффективно! Нанесено {spell.damage // 2} урона.")
                    else:
                        boss.take_damage(spell.damage)
                        print(f"Заклинание пробивает защиту! Нанесено {spell.damage} урона.")
                else:
                    print("Недостаточно ОК для этого заклинания!")
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _boss_attack(self, boss: MiniBoss):
        roll = Dice.d16()

        if roll <= 4:
            print(f"{boss.name} использует {boss.special_ability}!")
            special_damage = boss.damage + 5
            self.player.health -= special_damage
            print(f"Вы получаете {special_damage} урона от специальной атаки!")
        elif roll <= 12:
            damage = max(1, boss.damage - self.player.calculate_defense() // 3)
            self.player.health -= damage
            print(f"{boss.name} атакует! Вы получаете {damage} урона.")
        else:
            damage = max(1, boss.damage * 2 - self.player.calculate_defense() // 2)
            self.player.health -= damage
            print(f"{boss.name} наносит сокрушительный удар! Вы получаете {damage} урона!")

    def _chapter_complete(self):
        print(f"\n🎉 ГЛАВА {self.current_chapter.value} ПРОЙДЕНА! 🎉")

        chapter_rewards = {
            Chapter.PATAPIM_FOREST: 100,
            Chapter.TRALALELO_BEACH: 150,
            Chapter.BITCH_HOUSES: 200
        }

        reward_gold = chapter_rewards.get(self.current_chapter, 100)
        self.player.gold += reward_gold
        self.player.add_exp(reward_gold // 2)

        self.player.add_health_potion()

        print(f"Награда за главу: {reward_gold} золота, {reward_gold // 2} опыта и посыпка с пяточек Патапима!")

        self.player.health = self.player.max_health
        print("Здоровье полностью восстановлено!")

        if (self.current_chapter in self.player.obscurums and
                self.player.obscurums[self.current_chapter].obtained):
            print(f"🔮 Обскурум {self.current_chapter.value} активирован!")
            print("   Вы можете использовать его для путешествия через brainrot миры!")

        self._show_chapter_selection()

    def _final_boss_battle(self):
        print("\n🐉⚔️ ФИНАЛЬНАЯ БИТВА С КОРОЛЕМ БРЕЙНРОТ ⚔️🐉")
        print("Судьба brainrot миров в ваших руках!")
        print("Ваши Обскурумы сияют, открывая путь сквозь зеркала...")

        final_boss = FinalBoss()

        while final_boss.health > 0 and self.player.health > 0:
            print(f"\nФаза {final_boss.phase}")
            print(f"Ваше здоровье: {self.player.health}/{self.player.max_health}")
            print(f"💊 Посыпка: {self.player.health_potions.quantity}")
            print(f"Здоровье Короля Брейнрот: {final_boss.health}/{final_boss.max_health}")

            self._final_boss_turn(final_boss)

            if final_boss.health > 0:
                self._final_boss_attack(final_boss)

        if self.player.health > 0:
            self.final_boss_defeated = True
            self._victory_ending()
        else:
            self._handle_player_death()

    def _final_boss_turn(self, boss: FinalBoss):
        print("\nВаш ход:")
        print("1. Атаковать оружием")
        print("2. Использовать заклинание")
        print("3. Использовать предмет")
        print("4. Использовать посыпку с пяточек Патапима")

        choice = input("Ваш выбор: ")

        if choice == "1":
            self._final_boss_weapon_attack(boss)
        elif choice == "2":
            self._final_boss_spell_attack(boss)
        elif choice == "3":
            self._use_item()
        elif choice == "4":
            self.player.use_health_potion()
        else:
            print("Неверный выбор!")

    def _final_boss_weapon_attack(self, boss: FinalBoss):
        roll = Dice.d16()
        print(f"Бросок кубика: {roll}")

        if roll <= 8:
            print("Король Брейнрот отражает вашу атаку!")
        elif roll <= 14:
            damage = self.player.calculate_damage() // 2
            boss.take_damage(damage)
            print(f"Попадание! Нанесено {damage} урона.")
        else:
            damage = self.player.calculate_damage()
            boss.take_damage(damage)
            print(f"Отличный удар! Нанесено {damage} урона.")

            if boss.health < boss.max_health * 0.3 and boss.phase == 1:
                boss.phase = 2
                print("💢 Король Брейнрот впадает в ярость!")

    def _final_boss_spell_attack(self, boss: FinalBoss):
        if not self.player.spells:
            print("У вас нет заклинаний!")
            return

        print("\nДоступные заклинания:")
        for i, spell in enumerate(self.player.spells, 1):
            print(f"{i}. {spell.name} (стоимость: {spell.cost} ОК)")

        try:
            choice = int(input("Выберите заклинание: ")) - 1
            if 0 <= choice < len(self.player.spells):
                spell = self.player.spells[choice]

                if self.player.intelligence >= spell.cost:
                    self.player.intelligence -= spell.cost

                    roll = Dice.d16()
                    print(f"Бросок кубика для заклинания: {roll}")

                    if roll <= 8:
                        print("Король Брейнрот поглощает вашу магию!")
                    elif roll <= 14:
                        boss.take_damage(spell.damage // 2)
                        print(f"Заклинание частично эффективно! Нанесено {spell.damage // 2} урона.")
                    else:
                        boss.take_damage(spell.damage)
                        print(f"Заклинание пробивает защиту! Нанесено {spell.damage} урона.")
                else:
                    print("Недостаточно ОК для этого заклинания!")
            else:
                print("Неверный выбор!")
        except ValueError:
            print("Пожалуйста, введите число!")

    def _final_boss_attack(self, boss: FinalBoss):
        attack = random.choice(boss.special_attacks)
        print(f"\nКороль Брейнрот использует: {attack}!")

        roll = Dice.d16()

        if roll <= 6:
            print("Вам удается уклониться от атаки!")
        elif roll <= 12:
            damage = boss.damage + 5
            self.player.health -= damage
            print(f"Вы получаете {damage} урона!")
        else:
            damage = boss.damage * 2
            self.player.health -= damage
            print(f"КРИТИЧЕСКАЯ АТАКА! Вы получаете {damage} урона!")

    def _victory_ending(self):
        print("\n" + "=" * 60)
        print("🎉🎉🎉 ПОБЕДА! 🎉🎉🎉")
        print("=" * 60)
        print("Вы победили Короля Брейнрот и спасли brainrot миры!")
        print("Зазеркалье больше не представляет угрозы для вашего мира.")
        print(f"\nИтоговые характеристики:")
        print(f"Класс: {self.player.char_class.value}")
        print(f"Уровень: {self.player.level}")
        print(f"Золото: {self.player.gold}")
        print(f"Собрано Обскурумов: {sum(1 for o in self.player.obscurums.values() if o.obtained)}/4")
        print("\nСпасибо за игру!")
        print("Powered by DMK")
        print("=" * 60)


if __name__ == "__main__":
    game = Game()
    game.show_main_menu()