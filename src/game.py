from collections import deque
import random
import card
import player

class Game:
    def __init__(self, num_players: int): 
        self.players = [player.Player(f"Player {i}") for i in range(1, num_players + 1)]
        self.deck = deque()
    
    TARGET_SCORE = 200

    def create_player(self, name: str) -> player.Player:
        new_player = player.Player(name)
        return new_player

    def create_deck(self) -> None:
        # Create Number Cards
        for i in range(0,13):
            if i == 0 or i == 1:
                new_card = card.NumberCard(i)
                self.deck.append(new_card)
            else:
                for _ in range(i):
                    new_card = card.NumberCard(i)
                    self.deck.append(new_card)

        # Create Modifier Cards: +2, +4, +6, +8,+10 & *2
        for num in range(2, 11, 2):
            new_card = card.ModifierCard(num, "add")
            self.deck.append(new_card)

        self.deck.append(card.ModifierCard(2, "multiply"))

        # Create Action Cards
        for action in ["freeze", "flip_three", "second_chance"]:
            for _ in range(3):
                new_card = card.ActionCard(action=action)
                self.deck.append(new_card)

        random.shuffle(self.deck)

    def print_deck(self):
            for i in range(1, len(self.deck) + 1):
                curr_card = self.deck[-i]
                match curr_card.get_card_type():
                    case "number":
                        print(f"{i}. {curr_card.get_value()}")

                    case "modifier":
                        print(f"{i}. {curr_card.operator.__name__} {curr_card.get_value()}")

                    case "action":
                        print(f"{i}. {curr_card.get_action()}")

    def draw_card(self) -> card.Card:
        if not self.deck:
            self.create_deck()

        return self.deck.pop()

    def play_game(self):
        player_won = False

        while not player_won:
            for player in self.players:
                # Do we hit or stand with our current cards?

                new_card = self.draw_card()

                if isinstance(new_card, card.NumberCard):
                    if new_card.value in player.card_values:
                        # 1. Check for 2nd Chances
                        # 2. Else: Busted
                        pass
                    else:
                        player.add_number_card(new_card)
                elif isinstance(new_card, card.ModifierCard):
                    player.add_modifier_card(new_card)


                elif isinstance(new_card, card.ActionCard):
                    player.add_action_card(new_card)

                else:
                    print(f"{new_card} is not an accepted card type.")

            

