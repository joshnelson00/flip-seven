from collections import deque
import random
import card
import decision_engine
import player

class Game:
    def __init__(self): 
        self.players: list[player.Player] = []
        self.deck: deque[card.Card] = deque()
        self.discard_pile: list[card.Card] = []

        self.rebuild_deck()
    
    TARGET_SCORE = 200

    def add_players(self, num_players: int):
        for i in range(1, num_players + 1):
            self.players.append(player.Player(f"Player {i}"))
        return

    def rebuild_deck(self) -> None:
        if self.discard_pile:
            new_deck = random.sample(
                self.discard_pile,
                k=len(self.discard_pile)
            )
            self.deck = deque(new_deck)
            self.discard_pile.clear()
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

        cards = list(self.deck)
        random.shuffle(cards)
        self.deck = deque(cards)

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
            if not self.discard_pile:
                raise RuntimeError("No cards remaining.")

            self.rebuild_deck()

        return self.deck.pop()

    def get_player_ahead(self) -> player.Player | None:
        if not self.players:
            return None

        return max(self.players, key=lambda p: p.score)

    def play_game(self) -> player.Player:
        stand_value = 20
        decisions = decision_engine.DecisionEngine(self, stand_value=stand_value)

        if len(self.players ) < 2:
            raise ValueError("Cannot start a game without 2 or more players.")

        winner: player.Player | None = None

        while not winner:
            all_players_done = True
            for curr_player in self.players:
                if curr_player.has_stood or curr_player.has_busted:
                    continue
                # Do we hit or stand with our current cards?
                if curr_player.get_hand_value() > decisions.stand_value: # Stand Condition
                    curr_player.has_stood = True

                else: # Hit Condition
                    new_card = self.draw_card()
                    decisions.make_play(new_card=new_card, curr_player=curr_player)
                    all_players_done = False

            if all_players_done:
                for curr_player in self.players:
                    score = 0 if curr_player.has_busted else curr_player.get_hand_value()
                    curr_player.score += score
                    curr_player.has_busted = False
                    curr_player.has_stood = False

                    self.discard_pile.extend(curr_player.reset_hand())

                if any(p.score >= self.TARGET_SCORE for p in self.players):
                    winner = max(self.players, key=lambda p: p.score)

        print(f"Winner of Flip 7 is {winner.name}!")
        return winner
