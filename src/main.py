import game
import card


def main():
    num_players = 4
    new_game = game.Game(num_players)
    new_game.reset_deck()
    new_game.print_deck()
    card1 = card.ModifierCard(5, "add")
    print(type(card1))

if __name__ == "__main__":
    main()
