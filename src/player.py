import card

class Player():
    def __init__(self, name: str):
        self.name = name
        self.cards = []
        self.card_values = set()

    def get_cards(self) -> list[card.NumberCard]:
        return self.cards

    def get_card_values(self) -> set:
        return self.card_values

    def get_name(self) -> str:
        return self.name
    
    def add_number_card(self, card: card.Card) -> None:
        self.card_values.add(card)
        self.cards.append(card)
