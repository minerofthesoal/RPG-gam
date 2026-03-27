"""Turn-based combat system with action and card phases."""

import random
from game.settings import *
from game.cards import apply_card_effects, calculate_card_damage, get_random_card_reward


class CombatState:
    """Manages a single combat encounter."""

    def __init__(self, player, enemy):
        self.player = player
        self.enemy = enemy
        self.turn = 0
        self.player_actions = player.max_actions_per_turn
        self.phase = "player_turn"  # player_turn, card_select, enemy_turn, reward, ended
        self.messages = []
        self.block = 0
        self.selected_card_index = 0
        self.reward_cards = []
        self.reward_selected = 0
        self.fled = False
        self.victory = False
        self.xp_gained = 0
        self.gold_gained = 0
        self.loot = []
        self.combat_log = []

        # Start combat
        self.messages.append(f"A wild {enemy.name} appears!")
        if enemy.entity_type == "boss":
            self.messages.append("*** BOSS BATTLE ***")
        self._start_player_turn()

    def _start_player_turn(self):
        self.turn += 1
        self.phase = "player_turn"
        self.player_actions = self.player.max_actions_per_turn
        self.block = 0

        # Draw cards
        self.player.discard_hand()
        self.player.draw_cards()

        # Tick status effects
        msgs = self.player.tick_status_effects()
        self.messages.extend(msgs)

        if not self.player.is_alive():
            self.phase = "ended"
            self.messages.append("You have fallen...")
            return

        self.selected_card_index = 0
        self.messages.append(f"--- Turn {self.turn} ---")

    def handle_action(self, action):
        """Process player action. Returns True if combat continues."""
        if self.phase == "ended":
            return False

        if self.phase == "reward":
            return self._handle_reward(action)

        if self.phase != "player_turn":
            return True

        if action == "attack":
            return self._do_basic_attack()
        elif action == "defend":
            return self._do_defend()
        elif action == "card_left":
            self.selected_card_index = max(0, self.selected_card_index - 1)
        elif action == "card_right":
            self.selected_card_index = min(len(self.player.hand) - 1, self.selected_card_index + 1)
        elif action == "play_card":
            return self._play_selected_card()
        elif action == "use_item":
            return self._use_combat_item()
        elif action == "flee":
            return self._try_flee()
        elif action == "end_turn":
            return self._end_player_turn()

        return True

    def _do_basic_attack(self):
        if self.player_actions <= 0:
            self.messages.append("No actions left! End your turn.")
            return True

        damage = self.player.get_attack_power()
        actual = self.enemy.take_damage(damage)
        self.player.total_damage_dealt += actual
        self.messages.append(f"You attack for {actual} damage!")
        self.player_actions -= 1

        if not self.enemy.alive:
            return self._handle_victory()

        if self.player_actions <= 0:
            return self._end_player_turn()

        return True

    def _do_defend(self):
        if self.player_actions <= 0:
            self.messages.append("No actions left!")
            return True

        defense = self.player.get_defense()
        self.block += defense
        self.player.add_status(STATUS_SHIELD, 1, defense)
        self.messages.append(f"You brace yourself! +{defense} block.")
        self.player_actions -= 1

        if self.player_actions <= 0:
            return self._end_player_turn()

        return True

    def _play_selected_card(self):
        if self.player_actions <= 0:
            self.messages.append("No actions left!")
            return True

        if not self.player.hand:
            self.messages.append("No cards to play!")
            return True

        idx = min(self.selected_card_index, len(self.player.hand) - 1)
        card = self.player.hand[idx]

        cost = card.get("cost", 1)
        if cost > self.player_actions:
            self.messages.append(f"Need {cost} actions! Only have {self.player_actions}.")
            return True

        msgs, success = apply_card_effects(card, self.player, self.enemy)
        self.messages.extend(msgs)

        if success:
            self.player.hand.pop(idx)
            self.player.discard.append(card)
            self.player_actions -= cost

            if card.get("extra_actions"):
                self.player_actions += card["extra_actions"]
                self.messages.append(f"Gained {card['extra_actions']} extra action(s)!")

            if self.selected_card_index >= len(self.player.hand) and self.player.hand:
                self.selected_card_index = len(self.player.hand) - 1

        if not self.enemy.alive:
            return self._handle_victory()

        if self.player_actions <= 0:
            return self._end_player_turn()

        return True

    def _use_combat_item(self):
        potions = [i for i, item in enumerate(self.player.inventory)
                   if item.get("type") == "potion"]
        if not potions:
            self.messages.append("No usable items!")
            return True

        item = self.player.inventory[potions[0]]
        self.player.inventory.pop(potions[0])

        if item.get("subtype") == "heal":
            self.player.heal(item["value"])
            self.messages.append(f"Used {item['name']}! Healed {item['value']} HP.")
        elif item.get("subtype") == "mana":
            self.player.restore_mp(item["value"])
            self.messages.append(f"Used {item['name']}! Restored {item['value']} MP.")
        elif item.get("subtype") == "buff":
            status = item.get("status")
            if status:
                dur = item.get("duration", 5)
                pwr = item.get("power", 1)
                self.player.add_status(status, dur, pwr)
                self.messages.append(f"Used {item['name']}! Gained {status}!")
        elif item.get("subtype") == "cure":
            cures = item.get("cures")
            if cures:
                self.player.status_effects = [e for e in self.player.status_effects if e.name != cures]
                self.messages.append(f"Used {item['name']}! Cured {cures}!")

        return True

    def _try_flee(self):
        flee_chance = 0.3 + self.player.dexterity * 0.03 + self.player.luck * 0.02
        if self.enemy.entity_type == "boss":
            flee_chance *= 0.3

        if random.random() < flee_chance:
            self.messages.append("You fled successfully!")
            self.fled = True
            self.phase = "ended"
            return False
        else:
            self.messages.append("Failed to flee!")
            self.player_actions = 0
            return self._end_player_turn()

    def _end_player_turn(self):
        self.phase = "enemy_turn"
        self._do_enemy_turn()

        if not self.player.is_alive():
            self.phase = "ended"
            self.messages.append("You have been defeated...")
            return False

        self._start_player_turn()
        return True

    def _do_enemy_turn(self):
        if not self.enemy.alive:
            return

        msgs = self.enemy.tick_status_effects()
        self.messages.extend(msgs)

        if not self.enemy.alive:
            self._handle_victory()
            return

        if self.enemy.has_status(STATUS_STUN):
            self.messages.append(f"{self.enemy.name} is stunned and can't act!")
            return

        if self.enemy.has_status(STATUS_BLIND):
            if random.random() < 0.5:
                self.messages.append(f"{self.enemy.name} misses due to blindness!")
                return

        ability = self.enemy.choose_ability(self.player)
        if ability:
            self._do_enemy_ability(ability)
        else:
            damage = self.enemy.attack + random.randint(-2, 4)
            actual = self.player.take_damage(damage)
            self.messages.append(f"{self.enemy.name} attacks for {actual} damage!")

    def _do_enemy_ability(self, ability):
        self.messages.append(f"{self.enemy.name} uses {ability['name']}!")

        if ability.get("special") == "heal":
            heal_amt = abs(ability.get("damage", 20))
            self.enemy.heal(heal_amt)
            self.messages.append(f"{self.enemy.name} heals {heal_amt} HP!")
            return

        if ability.get("special") == "buff_def":
            self.enemy.defense += 3
            self.messages.append(f"{self.enemy.name}'s defense increased!")
            return

        damage = ability.get("damage", 0)
        if damage > 0:
            actual = self.player.take_damage(damage)
            self.messages.append(f"It deals {actual} damage!")

        if ability.get("status"):
            dur = ability.get("duration", 2)
            pwr = ability.get("power", 2)
            self.player.add_status(ability["status"], dur, pwr)
            self.messages.append(f"You are afflicted with {ability['status']}!")

    def _handle_victory(self):
        self.victory = True
        self.messages.append(f"Defeated {self.enemy.name}!")

        self.xp_gained = self.enemy.xp_reward
        self.gold_gained = self.enemy.gold_reward + random.randint(0, self.enemy.gold_reward // 2)

        self.player.monsters_killed += 1
        self.player.gold += self.gold_gained
        leveled = self.player.gain_xp(self.xp_gained)

        self.messages.append(f"Gained {self.xp_gained} XP and {self.gold_gained} gold!")
        if leveled:
            self.messages.append(f"*** LEVEL UP! Now level {self.player.level}! ***")

        # Card reward
        self.reward_cards = get_random_card_reward(self.player.char_class, self.turn)
        if self.reward_cards:
            self.phase = "reward"
            self.reward_selected = 0
            self.messages.append("Choose a card reward! (or press S to skip)")
        else:
            self.phase = "ended"

        return self.phase != "ended"

    def _handle_reward(self, action):
        if action == "card_left":
            self.reward_selected = max(0, self.reward_selected - 1)
        elif action == "card_right":
            self.reward_selected = min(len(self.reward_cards) - 1, self.reward_selected + 1)
        elif action == "play_card" or action == "confirm":
            card = self.reward_cards[self.reward_selected]
            self.player.deck.append(card)
            self.messages.append(f"Added {card['name']} to your deck!")
            self.phase = "ended"
            return False
        elif action == "skip":
            self.messages.append("Skipped card reward.")
            self.phase = "ended"
            return False
        return True

    def get_display_info(self):
        return {
            "turn": self.turn,
            "phase": self.phase,
            "player_actions": self.player_actions,
            "player_hp": self.player.hp,
            "player_max_hp": self.player.max_hp,
            "player_mp": self.player.mp,
            "player_max_mp": self.player.max_mp,
            "enemy_name": self.enemy.name,
            "enemy_hp": self.enemy.hp,
            "enemy_max_hp": self.enemy.max_hp,
            "hand": self.player.hand,
            "selected_card": self.selected_card_index,
            "messages": self.messages[-8:],
            "block": self.block,
            "player_status": [(e.name, e.duration) for e in self.player.status_effects],
            "enemy_status": [(e.name, e.duration) for e in self.enemy.status_effects],
            "reward_cards": self.reward_cards,
            "reward_selected": self.reward_selected,
        }
