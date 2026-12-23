import game

def play_game():
    pass

def main():
    new_game = game.Game(4)
    new_game.create_deck()
    new_game.print_deck()

if __name__ == "__main__":
    main()
