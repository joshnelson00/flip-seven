from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Type-only imports: player imports this module, so importing it here would be circular.
    import game
    import player


class Strategy:
    def should_stand(self, curr_player: player.Player, curr_game: game.Game) -> bool:
        raise NotImplementedError


class ThresholdStrategy(Strategy):
    def __init__(self, stand_value: int = 20):
        self.stand_value = stand_value

    def should_stand(self, curr_player: player.Player, curr_game: game.Game) -> bool:
        return curr_player.get_hand_value() > self.stand_value


class CardCountStrategy(Strategy):
    def __init__(self, max_cards: int = 4):
        self.max_cards = max_cards

    def should_stand(self, curr_player: player.Player, curr_game: game.Game) -> bool:
        return len(curr_player.number_cards) >= self.max_cards
