# Flip 7 Simulator

A Python-based implementation of the card game **Flip 7**, designed to simulate gameplay, manage players, and enforce the game's rules. The project uses object-oriented programming to represent different card types, manage decks and discard piles, track player hands and scores, and handle game progression.

The long-term goal is to explore game strategy and decision-making through simulation, with potential opportunities to analyze optimal gameplay strategies.

### Simulations

From `src/`, vary one setting for a single player against a fixed baseline:

```
python simulator.py --strategy threshold --levels 15 20 25 30
python simulator.py --strategy cards --levels 3 4 5 6
```

Other strategies:

```
# level = score limit while holding a Second Chance (--stand-value otherwise)
python simulator.py --strategy second_chance --levels 28 35 45 999
# level = highest accepted chance of busting, in percent (counts cards)
python simulator.py --strategy bust_risk --levels 15 20 25 30 35
# no card counting: level = limit on the total of (value - 1) over your number cards
python simulator.py --strategy rough_risk --levels 14 17 20 23 26
```

Add `--report` to also save a chart and table to `report.html`.

Report Structure:
<iframe src="src/report.html" width="100%" height=500px style="border:none;"></iframe>

Run `python simulator.py --help` for all options. New strategies go in `strategy.py`.

### TO-DO
- []
