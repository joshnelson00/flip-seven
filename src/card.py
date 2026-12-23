import operator

class Card:
    pass

class NumberCard(Card):
    def __init__(self, value: int):
        self.value = value

    def get_value(self):
        return self.value
    
    def get_card_type(self):
        return "number"
    
class ModifierCard(Card):
    score_operations = { 
        "multiply": operator.mul,
        "add": operator.add
    }
    def __init__(self, value: int, operation: str):
        self.value = value

        if operation not in self.score_operations:
            raise ValueError(f"Invalid operation: {operation}")

        self.operator = self.score_operations[operation]

    def get_card_type(self):
        return "modifier"

    def get_value(self):
        return self.value

    def get_operator(self):
        return self.operator

    def apply_modifier(self, score: int) -> int:
        return self.operator(score, self.value)

class ActionCard(Card):
    def __init__(self, action: str):
        self.action = action

    def get_action(self):
        return self.action

    def get_card_type(self):
        return "action"
