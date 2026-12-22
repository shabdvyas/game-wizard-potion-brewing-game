"""Wizard Potion Brewing Game.

Combine ingredients with elemental affinities, control temperature
and stirring, and discover recipes - wrong mixes explode.
"""
import random
from dataclasses import dataclass, field

INGREDIENTS = {
    "moonpetal": {"element": "water", "power": 3, "cost": 8},
    "dragon_scale": {"element": "fire", "power": 6, "cost": 25},
    "phoenix_feather": {"element": "fire", "power": 5, "cost": 20},
    "frost_crystal": {"element": "ice", "power": 5, "cost": 18},
    "mandrake_root": {"element": "earth", "power": 4, "cost": 12},
    "star_dust": {"element": "arcane", "power": 7, "cost": 30},
    "frog_legs": {"element": "water", "power": 2, "cost": 4},
    "lightning_bug": {"element": "storm", "power": 4, "cost": 14},
    "shadow_essence": {"element": "shadow", "power": 6, "cost": 22},
    "sunflower_seed": {"element": "earth", "power": 2, "cost": 5},
}
RECIPES = {
    frozenset(["moonpetal", "frost_crystal"]): ("Potion of Clarity", 90),
    frozenset(["dragon_scale", "phoenix_feather"]): ("Elixir of Flames", 180),
    frozenset(["star_dust", "moonpetal", "lightning_bug"]): ("Stormlight Brew", 260),
    frozenset(["mandrake_root", "sunflower_seed"]): ("Growth Tonic", 70),
    frozenset(["shadow_essence", "frog_legs"]): ("Invisibility Draught", 150),
    frozenset(["star_dust", "dragon_scale", "frost_crystal"]): ("Elemental Harmony", 340),
}
OPPOSITES = {("fire", "ice"), ("ice", "fire"), ("shadow", "arcane"), ("arcane", "shadow")}


@dataclass
class Cauldron:
    ingredients: list = field(default_factory=list)
    temperature: int = 50
    stirs: int = 0

    def add(self, ingredient):
        if ingredient not in INGREDIENTS:
            return f"Unknown ingredient: {ingredient}"
        self.ingredients.append(ingredient)
        return f"Added {ingredient} ({INGREDIENTS[ingredient]['element']})"

    def heat(self, degrees):
        self.temperature = max(0, min(200, self.temperature + degrees))
        return f"Temperature now {self.temperature}C"

    def stir(self, times=1):
        self.stirs += times
        return f"Stirred {times}x (total {self.stirs})"


@dataclass
class Potion:
    name: str
    quality: str
    potency: int
    value: int
    exploded: bool = False


def instability(cauldron):
    elements = [INGREDIENTS[i]["element"] for i in cauldron.ingredients]
    score = 0
    for i, first in enumerate(elements):
        for second in elements[i + 1:]:
            if (first, second) in OPPOSITES:
                score += 30
    if cauldron.temperature > 140:
        score += (cauldron.temperature - 140)
    if cauldron.temperature < 30:
        score += 10
    score -= min(cauldron.stirs * 4, 24)
    return max(0, score)


def brew(cauldron, rng):
    if len(cauldron.ingredients) < 2:
        return Potion("Watery Soup", "failed", 0, 0)
    risk = instability(cauldron)
    if rng.randint(1, 100) <= risk:
        return Potion("BOOM", "exploded", 0, 0, exploded=True)
    key = frozenset(cauldron.ingredients)
    power = sum(INGREDIENTS[i]["power"] for i in cauldron.ingredients)
    ideal_stirs = len(cauldron.ingredients) * 2
    technique = 1.0 - min(abs(cauldron.stirs - ideal_stirs) * 0.06, 0.4)
    temp_factor = 1.0 if 70 <= cauldron.temperature <= 120 else 0.7
    potency = int(power * 10 * technique * temp_factor)
    if key in RECIPES:
        name, base_value = RECIPES[key]
        quality = "masterwork" if potency >= 120 else "fine" if potency >= 70 else "weak"
        value = int(base_value * (0.6 + potency / 200))
    else:
        name, quality = "Experimental Brew", "unknown"
        value = potency // 2
    return Potion(name, quality, potency, value)


def attempt_recipe(ingredients, temperature, stirs, rng):
    cauldron = Cauldron()
    for ingredient in ingredients:
        cauldron.add(ingredient)
    cauldron.temperature = temperature
    cauldron.stir(stirs)
    potion = brew(cauldron, rng)
    cost = sum(INGREDIENTS[i]["cost"] for i in ingredients)
    status = "EXPLODED" if potion.exploded else f"{potion.quality}, potency {potion.potency}"
    print(f"{' + '.join(ingredients)} @ {temperature}C, {stirs} stirs "
          f"-> {potion.name} ({status}), value {potion.value}g, cost {cost}g, "
          f"profit {potion.value - cost}g")
    return potion


if __name__ == "__main__":
    rng = random.Random(8)
    attempts = [
        (["moonpetal", "frost_crystal"], 90, 4),
        (["dragon_scale", "phoenix_feather"], 110, 4),
        (["star_dust", "moonpetal", "lightning_bug"], 95, 6),
        (["shadow_essence", "frog_legs"], 80, 4),
        (["star_dust", "dragon_scale", "frost_crystal"], 100, 6),
        (["dragon_scale", "frost_crystal"], 190, 0),   # reckless!
        (["mandrake_root", "sunflower_seed"], 75, 4),
        (["frog_legs", "lightning_bug"], 85, 4),       # experiment
    ]
    total_profit = 0
    for ingredients, temp, stirs in attempts:
        potion = attempt_recipe(ingredients, temp, stirs, rng)
        total_profit += potion.value - sum(INGREDIENTS[i]["cost"] for i in ingredients)
    print(f"\nTotal profit across {len(attempts)} brews: {total_profit} gold")
    print(f"Known recipes: {len(RECIPES)} | Ingredients: {len(INGREDIENTS)}")
