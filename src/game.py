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

        return self.deck.pop()

    def get_player_ahead(self):
        player_ahead = None
        best = 0
        for player in self.players:
            if player.score > best:
                best = player.score
                player_ahead = player
        return player_ahead

    def choose_flip_three_target(self, current_player: player.Player) -> player.Player:
        active_players = [
            p for p in self.players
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

    def decide_play(self, new_card: card.Card, curr_player: player.Player):
        if isinstance(new_card, card.NumberCard):
            if new_card.value in curr_player.card_values:

                second_chance = curr_player.has_second_chance()
                if not second_chance:
                    curr_player.has_busted = True
                    return
                else:
                    self.discard_pile.append(second_chance)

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
                    sorted_players = sorted(self.players, key = lambda player: player.score)
                    for p in sorted_players:
                        if not p.has_stood:
                            p.has_stood = True
                            break

                    return
                case "flip_three":
                    target_player = self.choose_flip_three_target(curr_player)

                    for _ in range(3):
                        new_card = self.draw_card()
                        self.decide_play(new_card=new_card, curr_player=target_player)
                    return

        else:
            print(f"{new_card} is not an accepted card type.")

        return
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
                    self.decide_play(new_card=new_card, curr_player=curr_player)
                    all_players_done = False

            if all_players_done:
                for curr_player in self.players:
                    score = 0 if curr_player.has_busted else curr_player.get_hand_value()
                    curr_player.score += score

                    self.discard_pile.extend(curr_player.reset_hand())

                if any(p.score >= self.TARGET_SCORE for p in self.players):
                    winner = max(self.players, key=lambda p: p.score)

            if winner:
                print(f"Winner of Flip 7 is {winner.name}!")
                return winner
