import game
import card
import player

class DecisionEngine():
    def __init__(self, new_game: game.Game, stand_value: int = 20):
        self.game = new_game
        self.stand_value = stand_value


    def make_play(self, new_card: card.Card, curr_player: player.Player):
        if isinstance(new_card, card.NumberCard):
            if new_card.value in curr_player.card_values:

                second_chance = curr_player.has_second_chance()

                self.game.discard_pile.append(new_card)

                if not second_chance:
                    curr_player.has_busted = True
                    return
                else:
                    self.game.discard_pile.append(second_chance)

            else:
                curr_player.add_number_card(new_card)
        elif isinstance(new_card, card.ModifierCard):
            curr_player.add_modifier_card(new_card)


        elif isinstance(new_card, card.ActionCard):
            # Add Second Chances
            match new_card.get_action():
                case "second_chance":
                    curr_player.add_second_chance(new_card)
                    return

                case "freeze":
                    eligible_players = [
                        p for p in self.game.players
                        if p != curr_player
                        and not p.has_stood
                        and not p.has_busted
                    ]

                    if eligible_players:
                        target = max(eligible_players, key=lambda p: p.score + p.get_hand_value())
                        target.has_stood = True
                    return

                case "flip_three":
                    target_player = self.choose_flip_three_target(curr_player)

                    for _ in range(3):
                        if target_player.has_busted or target_player.has_stood:
                            break

                        new_card = self.game.draw_card()
                        self.make_play(new_card=new_card, curr_player=target_player)
                    return

        else:
            print(f"{new_card} is not an accepted card type.")

        return

    def choose_flip_three_target(self, current_player: player.Player) -> player.Player:
        active_players = [
            p for p in self.game.players
            if not p.has_stood and not p.has_busted
        ]

        opponents = [p for p in active_players if p != current_player]

        # If you're nearly out of cards, draw three yourself.
        if len(current_player.number_cards) <= 1:
            return current_player

        # Otherwise, target the opponent with the highest score.
        if opponents:
            return max(opponents, key=lambda p: p.score)

        return current_player
