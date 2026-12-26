from collections import deque
import random
import card
import player
import operator

class Game:
    def __init__(self, num_players: int): 
        self.players = [player.Player(f"Player {i}") for i in range(1, num_players + 1)]
        self.deck: deque[card.Card] = deque()
        self.discard_pile: list[card.Card] = []
    
    TARGET_SCORE = 200

    def create_player(self, name: str) -> player.Player:
        new_player = player.Player(name)
        return new_player

    def reset_deck(self, discard_pile=[]) -> None:
        if discard_pile:
            new_deck = random.sample(self.discard_pile, k=len(self.discard_pile))
            self.deck = deque(new_deck)
            return
            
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

            if isinstance(curr_card, card.NumberCard):
                print(f"{i}. {curr_card.get_value()}")

            elif isinstance(curr_card, card.ModifierCard):
                print(f"{i}. {curr_card.get_operator().__name__} {curr_card.get_value()}")

            elif isinstance(curr_card, card.ActionCard):
                print(f"{i}. {curr_card.get_action()}")

    def draw_card(self) -> card.Card:
        if not self.deck:
            self.reset_deck()

        old_card = self.deck.pop()
        self.discard_pile.append(old_card)
        return old_card

    def get_player_ahead(self):
        player_ahead = None
        best = 0
        for player in self.players:
            if player.score > best:
                best = player.score
                player_ahead = player
        return player_ahead

    def play_game(self) -> player.Player:
        winner: player.Player | None = None
        largest_score = 0

        while not winner:
            all_players_done = True
            for curr_player in self.players:
                if curr_player.has_stood or curr_player.has_busted:
                    continue
                # Do we hit or stand with our current cards?
                if curr_player.get_hand_value() > 20: # Stand Condition
                    curr_player.has_stood = True

                else: # Hit Condition
                    new_card = self.draw_card()

                    if isinstance(new_card, card.NumberCard):
                        if new_card.value in curr_player.card_values:

                            second_chance = curr_player.has_second_chance()
                            if not second_chance:
                                curr_player.has_busted = True
                                continue
                            else:
                                self.discard_pile.append(second_chance)

                        else:
                            curr_player.add_number_card(new_card)
                    elif isinstance(new_card, card.ModifierCard):
                        curr_player.add_modifier_card(new_card)


                    elif isinstance(new_card, card.ActionCard):
                        curr_player.add_action_card(new_card)
                        # Add Second Chances
                        match new_card.get_action():
                            case "second_chance":
                                curr_player.action_cards.append(new_card)
                            
                            case "freeze":
                                # Play Freezes on Player Ahead
                                pass

                            case "flip_three":
                                # Play Flip 3s on some code that I will work with chat on producing to represent what I want.
                                pass

                    else:
                        print(f"{new_card} is not an accepted card type.")

                    all_players_done = False
            if all_players_done:
                # reset hands, but don't shuffle deck.
                for curr_player in self.players:
                    #1. Tally Score
                    score = 0
                    if curr_player.has_busted:
                        score = 0
                    else:
                        score = curr_player.get_hand_value()
                    curr_player.score += score

                    #2. Add cards to discard pile
                    self.discard_pile.extend(curr_player.reset_hand())

                    #3. Check for Winner
                    if any(player.score <= 200 for player in self.players):
                        winner = max(self.players, key=lambda player: player.score)
            
            if winner:
                print(f"Winner of Flip 7 is {winner.name}!")
                return winner
