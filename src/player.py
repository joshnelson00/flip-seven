import card
import operator

class Player():
    def __init__(self, name: str):
        self.name = name
        self.number_cards: list[card.NumberCard] = []
        self.modifier_cards: list[card.ModifierCard] = []
        self.second_chances: list[card.ActionCard] = []
        self.card_values: set[int] = set()
        self.score = 0
        self.has_stood = False
        self.has_busted = False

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

    def reset_hand(self) -> list[card.Card]:
        cards_to_discard: list[card.Card] = []

        cards_to_discard.extend(self.number_cards)
        cards_to_discard.extend(self.modifier_cards)
        cards_to_discard.extend(self.action_cards)

        self.card_values = set()
        self.number_cards = []
        self.modifier_cards = []
        self.action_cards = []

        return cards_to_discard


    def has_second_chance(self) -> card.ActionCard | None:
        for idx, curr_card in enumerate(self.action_cards):
            if curr_card.get_action() == "second_chance":
                return self.action_cards.pop(idx)
        return None
    
    def add_second_chance(self, new_card: card.ActionCard):
        self.second_chances.append(new_card)

    def has_x2(self) -> bool:
        for card in self.modifier_cards:
            if card.get_operator() == operator.mul and card.get_value() == 2:
                self.modifier_cards.remove(card)
                return True
        return False

    def get_hand_value(self) -> int:
        score = sum(self.get_card_values())
        if self.has_x2():
            score *= 2
        score += sum(card.value for card in self.modifier_cards)
        return score

