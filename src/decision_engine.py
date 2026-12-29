from __future__ import annotations

import game
import card
import player

class DecisionEngine():
    def __init__(self, new_game: game.Game):
        self.game = new_game


    def make_play(
        self,
        new_card: card.Card,
        curr_player: player.Player,
        deferred: list[card.ActionCard] | None = None,
    ):
        if isinstance(new_card, card.NumberCard):
            if new_card.value in curr_player.card_values:

                second_chance = curr_player.has_second_chance()

                if not second_chance:
                    # The duplicate stays on the table, so a mid-round reshuffle cannot pick it up.
                    curr_player.add_number_card(new_card)
                    curr_player.has_busted = True
                    return
                else:
                    self.game.discard_pile.extend([new_card, second_chance])

            else:
                curr_player.add_number_card(new_card)

                if curr_player.has_flip_seven():
                    self.game.round_over = True
        elif isinstance(new_card, card.ModifierCard):
            curr_player.add_modifier_card(new_card)


        elif isinstance(new_card, card.ActionCard):
            if new_card.get_action() == "second_chance":
                self.receive_second_chance(new_card, curr_player)
            elif deferred is not None:
                # Drawn during a Flip Three: resolved once all three cards are out.
                deferred.append(new_card)
            else:
                self.play_action(new_card, curr_player)

        else:
            print(f"{new_card} is not an accepted card type.")

        return

    def receive_second_chance(self, new_card: card.ActionCard, curr_player: player.Player):
        if not curr_player.second_chances:
            curr_player.add_second_chance(new_card)
            return

        eligible_players = [
            p for p in self.game.players
            if p != curr_player and p.is_active() and not p.second_chances
        ]

        if eligible_players:
            # Give it to the opponent who is least of a threat.
            min(eligible_players, key=lambda p: p.score).add_second_chance(new_card)
        else:
            self.game.discard_pile.append(new_card)

    def play_action(self, action_card: card.ActionCard, curr_player: player.Player):
        if not any(p.is_active() for p in self.game.players):
            self.game.discard_pile.append(action_card)
            return

        match action_card.get_action():
            case "freeze":
                target_player = self.choose_freeze_target(curr_player)
                target_player.add_action_card(action_card)
                target_player.has_stood = True

            case "flip_three":
                target_player = self.choose_flip_three_target(curr_player)
                target_player.add_action_card(action_card)
                self.flip_three(target_player)

    def flip_three(self, target_player: player.Player):
        deferred: list[card.ActionCard] = []

        for _ in range(3):
            if self.game.round_over or not target_player.is_active():
                break

            self.make_play(self.game.draw_card(), target_player, deferred)

        for action_card in deferred:
            if self.game.round_over or target_player.has_busted:
                self.game.discard_pile.append(action_card)
            else:
                self.play_action(action_card, target_player)

    def choose_freeze_target(self, current_player: player.Player) -> player.Player:
        opponents = [
            p for p in self.game.players
            if p != current_player and p.is_active()
        ]

        # With no active opponents the rules force you to freeze yourself.
        if not opponents:
            return current_player

        return max(opponents, key=lambda p: p.score + p.get_hand_value())

    def choose_flip_three_target(self, current_player: player.Player) -> player.Player:
        opponents = [
            p for p in self.game.players
            if p != current_player and p.is_active()
        ]

        if not opponents:
            return current_player

        # If you're nearly out of cards, draw three yourself.
        if current_player.is_active() and len(current_player.number_cards) <= 1:
            return current_player

        # Otherwise, target the opponent with the highest score.
        return max(opponents, key=lambda p: p.score)
