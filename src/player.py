import card
import operator
import strategy

FLIP_SEVEN_COUNT = 7
FLIP_SEVEN_BONUS = 15

class Player():
    def __init__(self, name: str, play_strategy: strategy.Strategy | None = None):
        self.name = name
        self.strategy = play_strategy or strategy.ThresholdStrategy()
        self.number_cards: list[card.NumberCard] = []
        self.modifier_cards: list[card.ModifierCard] = []
        self.second_chances: list[card.ActionCard] = []
        # Freeze and Flip Three cards stay in front of their target until the round ends.
        self.action_cards: list[card.ActionCard] = []
        self.card_values: set[int] = set()
        self.score = 0
        self.has_stood = False
        self.has_busted = False
        self.busts = 0

    def get_cards(self) -> list[card.NumberCard]:
        return self.number_cards

    def get_card_values(self) -> set:
        return self.card_values

    def get_name(self) -> str:
        return self.name
    
    def add_number_card(self, card: card.NumberCard) -> None:
        self.card_values.add(card.get_value())
        self.number_cards.append(card)

    def add_modifier_card(self, card: card.ModifierCard) -> None:
        self.modifier_cards.append(card)
        
    def add_action_card(self, card: card.ActionCard) -> None:
        self.action_cards.append(card)

    def is_active(self) -> bool:
        return not self.has_stood and not self.has_busted

    def has_cards(self) -> bool:
        return bool(
            self.number_cards or self.modifier_cards
            or self.second_chances or self.action_cards
        )

    def has_flip_seven(self) -> bool:
        return len(self.card_values) >= FLIP_SEVEN_COUNT

    def reset_hand(self) -> list[card.Card]:
        cards_to_discard: list[card.Card] = []

        cards_to_discard.extend(self.number_cards)
        cards_to_discard.extend(self.modifier_cards)
        cards_to_discard.extend(self.second_chances)
        cards_to_discard.extend(self.action_cards)

        self.card_values = set()
        self.number_cards = []
        self.modifier_cards = []
        self.second_chances = []
        self.action_cards = []

        return cards_to_discard


    def has_second_chance(self) -> card.ActionCard | None:
        for idx, curr_card in enumerate(self.second_chances):
            if curr_card.get_action() == "second_chance":
                return self.second_chances.pop(idx)
        return None
    
    def add_second_chance(self, new_card: card.ActionCard):
        self.second_chances.append(new_card)

    def has_x2(self) -> bool:
        for card in self.modifier_cards:
            if card.get_operator() == operator.mul and card.get_value() == 2:
                return True
        return False

    def get_hand_value(self) -> int:
        score = sum(self.get_card_values())
        if self.has_x2():
            score *= 2
        score += sum(
            card.value for card in self.modifier_cards
            if card.get_operator() == operator.add
        )
        if self.has_flip_seven():
            score += FLIP_SEVEN_BONUS
        return score

