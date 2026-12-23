from collections import deque
import card
import player

class Game:
    def __init__(self, num_players: int): 
        self.players = [player.Player(f"Player {i}") for i in range(1, num_players + 1)]
        self.deck = deque()

    def create_player(self, name: str) -> player.Player:
        new_player = player.Player(name)
        return new_player

    def create_deck(self) -> None:
        # add cards to self.deck via append
        pass

    def draw_card(self) -> card.Card:
        if not self.deck:
            self.create_deck()

        return self.deck.pop()

    def begin_game(self):
        pass

