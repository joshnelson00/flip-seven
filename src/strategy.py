from __future__ import annotations

from typing import TYPE_CHECKING

import card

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


class SecondChanceStrategy(Strategy):
    """Use a different score limit while holding a Second Chance."""

    def __init__(self, holding_value: int = 40, stand_value: int = 28):
        self.holding_value = holding_value
        self.stand_value = stand_value

    def should_stand(self, curr_player: player.Player, curr_game: game.Game) -> bool:
        limit = self.holding_value if curr_player.second_chances else self.stand_value
        return curr_player.get_hand_value() > limit


def bust_probability(curr_player: player.Player, curr_game: game.Game) -> float:
    """Chance that the next card busts the player, assuming they count every card seen."""
    if curr_player.second_chances:
        return 0.0

    # Only the contents are used, never the order. An empty deck is refilled from the discards.
    remaining = curr_game.deck or curr_game.discard_pile
    if not remaining:
        return 0.0

    duplicates = sum(
        isinstance(c, card.NumberCard) and c.value in curr_player.card_values
        for c in remaining
    )
    return duplicates / len(remaining)


class BustRiskStrategy(Strategy):
    def __init__(self, max_risk_percent: int = 30):
        self.max_risk = max_risk_percent / 100

    def should_stand(self, curr_player: player.Player, curr_game: game.Game) -> bool:
        return bust_probability(curr_player, curr_game) > self.max_risk


class RoughRiskStrategy(Strategy):
    """Bust risk that can be estimated at the table, without counting cards."""

    def __init__(self, max_duplicates: int = 20):
        self.max_duplicates = max_duplicates

    def should_stand(self, curr_player: player.Player, curr_game: game.Game) -> bool:
        if curr_player.second_chances:
            return False

        # A full deck holds as many copies of a value as its number, and one is in your hand.
        # Deliberately ignores the deck size: the full-deck count does not shrink with it.
        duplicates = sum(value - 1 for value in curr_player.card_values if value > 0)

        return duplicates > self.max_duplicates
