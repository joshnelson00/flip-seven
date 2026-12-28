import game
import card


def main():
    new_game = game.Game()
    
    num_players = 4
    new_game.add_players(num_players)
    new_game.print_deck()

if __name__ == "__main__":
    main()
