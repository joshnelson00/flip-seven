from collections import deque
import random
import card
import player

class Game:
    def __init__(self): 
        self.players: list[player.Player] = []
        self.deck: deque[card.Card] = deque()
        self.discard_pile: list[card.Card] = []
    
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

                self.discard_pile.append(new_card)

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
                    eligible_players = [
                        p for p in self.players
                        if p != curr_player
                        and not p.has_stood
                        and not p.has_busted
                    ]

                    if eligible_players:
                        target = max(eligible_players, key=lambda p: p.score + p.get_hand_value())
                        target.has_stood = True
                    return

                case "flip_three":
                    target_player = self.choose_flip_three_target(curr_player)

                    for _ in range(3):
                        if target_player.has_busted or target_player.has_stood:
                            break

                        new_card = self.draw_card()
                        self.decide_play(new_card=new_card, curr_player=target_player)
                    return

        else:
            print(f"{new_card} is not an accepted card type.")

        return
    def play_game(self) -> player.Player:
        if len(self.players ) < 2:
            raise ValueError("Cannot start a game without 2 or more players.")

        winner: player.Player | None = None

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
                    curr_player.has_busted = False
                    curr_player.has_stood = False

                    self.discard_pile.extend(curr_player.reset_hand())

                if any(p.score >= self.TARGET_SCORE for p in self.players):
                    winner = max(self.players, key=lambda p: p.score)

        print(f"Winner of Flip 7 is {winner.name}!")
        return winner
