# Flip 7 Simulator

A Python-based implementation of the card game **Flip 7**, designed to simulate gameplay, manage players, and enforce the game's rules. The project uses object-oriented programming to represent different card types, manage decks and discard piles, track player hands and scores, and handle game progression.

The long-term goal is to explore game strategy and decision-making through simulation, with potential opportunities to analyze optimal gameplay strategies.

### TO-DO
- [x] Add "bust" logic for duplicate numerical cards
- [x] Add removing player's cards after each round back to discard pile
- [x] Add playing of action cards based on expected conditions (second chance, flip 3, freeze)
### Known Issues
#### Deck management

- [ ] `reset_deck()` has a problematic `discard_pile=[]` parameter
  - The `if` checks the parameter, but the body uses `self.discard_pile`.
  - If it's called without an argument, the recycling branch never runs.
  - It's also a mutable default argument, which is best avoided in Python.

- [ ] Discard pile is never cleared after recycling
  - Recycled cards end up in both the deck and the discard pile.
  - Duplicate cards can enter circulation.

- [ ] `random.shuffle()` is called directly on a `deque`
  - The review says this causes a runtime error (see my note below).

- [ ] Deck reset doesn't separate recycling from initial creation
  - Discard pile has cards: they should go back into the deck.
  - Deck and discard pile are both empty: a fresh deck is needed.
  - Currently a fresh deck can be created when recycling is appropriate.

#### Player state and rounds

- [ ] `has_stood` and `has_busted` are never reset (important)
  - They stay `True` after the round ends, so those players are skipped
    in every later round.
  - Eventually everyone is inactive and the game can't continue.

- [ ] `get_hand_value()` can modify the player's hand (important)
  - It calls `has_x2()`, which removes the multiplier card when checking for it.
  - Just checking a hand's value (e.g. to decide whether to stand) can
    use up the X2.

- [ ] `create_player()` doesn't add the player to the game
  - It creates and returns a player, but `self.players` never changes.
  - Decide whether it should add the player or only build one. If it only
    builds one, the name is misleading.

#### Action cards

- [ ] Freeze targets the lowest-scoring player
  - Players are sorted by ascending score and the first eligible one is frozen.
  - This is backwards if the goal is to freeze the leading opponent.
  - Also check whether players can freeze themselves when others are eligible.

- [ ] Flip Three keeps drawing after the target busts
  - The loop always draws three cards, even after a bust on card one or two.
  - Drawing another Flip Three can trigger it recursively. Decide how
    chained action cards should behave.

- [ ] Verify what `has_second_chance()` does
  - The calling code assumes it removes the card from the hand and returns it.
  - If it doesn't do both, the discard step won't work correctly.

#### Winner and scoring

- [ ] Ties aren't explicitly handled
  - The first tied player in the list silently wins.
  - Decide between multiple winners and a tiebreaker.

- [ ] Decide on the win condition
  - Does the first player to reach 200 win immediately, or does everyone
    finish the round before the highest score wins?
  - Check that when the threshold check runs matches your choice.

#### Cleanup

- [ ] `largest_score` is unused
  - It's initialized to 0 and never referenced.

- [ ] `operator` import in `game.py` appears unused
  - Confirm nothing else in the file needs it.

- [ ] `get_player_ahead()` is more complex than it needs to be
  - It manually loops to find the highest score.
  - Python has a simpler built-in way to do this.
