"""Monte Carlo experiments: vary one strategy setting for a single challenger.

Every other player uses the baseline threshold strategy.

Example: python simulator.py --strategy threshold --levels 15 20 25 30
"""
import argparse
import math
import pathlib
import random

import game
import player
import strategy

STRATEGIES = {
    "threshold": strategy.ThresholdStrategy,
    "cards": strategy.CardCountStrategy,
    "second_chance": strategy.SecondChanceStrategy,
    "bust_risk": strategy.BustRiskStrategy,
    "rough_risk": strategy.RoughRiskStrategy,
}


def play_one_game(
    challenger: strategy.Strategy,
    baseline: strategy.Strategy,
    num_players: int,
    challenger_seat: int,
    seed: int,
) -> tuple[bool, player.Player, int]:
    random.seed(seed)
    new_game = game.Game()

    for seat in range(num_players):
        seat_strategy = challenger if seat == challenger_seat else baseline
        new_game.players.append(player.Player(f"Player {seat + 1}", seat_strategy))

    winner = new_game.play_game(verbose=False)
    challenger_player = new_game.players[challenger_seat]

    return winner is challenger_player, challenger_player, new_game.rounds_played


def run_level(
    challenger: strategy.Strategy,
    baseline: strategy.Strategy,
    num_players: int,
    num_games: int,
    base_seed: int,
) -> dict[str, float]:
    wins = 0
    total_score = 0
    total_busts = 0
    total_rounds = 0

    for game_number in range(num_games):
        won, challenger_player, rounds = play_one_game(
            challenger,
            baseline,
            num_players,
            # Rotate seats so turn order does not favour any level.
            challenger_seat=game_number % num_players,
            # Each level reuses the same seeds, which reduces noise between levels.
            seed=base_seed + game_number,
        )
        wins += won
        total_score += challenger_player.score
        total_busts += challenger_player.busts
        total_rounds += rounds

    win_rate = wins / num_games

    return {
        "win_rate": win_rate,
        # 95% confidence interval half-width (normal approximation).
        "margin": 1.96 * math.sqrt(win_rate * (1 - win_rate) / num_games),
        "points_per_round": total_score / total_rounds,
        "bust_rate": total_busts / total_rounds,
        "rounds_per_game": total_rounds / num_games,
    }


def build_chart(results: list[tuple[int, dict[str, float]]], equal_share: float) -> str:
    """Draw win rate per level as an SVG bar chart with 95% confidence whiskers."""
    slot, bar, left, top, plot_height = 72, 24, 48, 24, 260
    width = left + slot * len(results) + 16
    base = top + plot_height

    highest = max(max(r["win_rate"] + r["margin"] for _, r in results), equal_share)
    # Round the axis up to the next 10% so the gridlines land on clean numbers.
    axis_max = min(math.floor(highest * 10) + 1, 10) / 10

    def y(value: float) -> float:
        return base - plot_height * min(value, axis_max) / axis_max

    parts = [f'<svg viewBox="0 0 {width} {base + 44}" width="{width}" role="img" '
             f'aria-label="Win rate by level">']

    for tick in range(round(axis_max * 10) + 1):
        value = tick / 10
        parts.append(f'<line class="grid" x1="{left}" x2="{width}" y1="{y(value)}" y2="{y(value)}"/>'
                     f'<text x="{left - 8}" y="{y(value) + 4}" text-anchor="end">{value:.0%}</text>')

    for index, (level, result) in enumerate(results):
        center = left + slot * index + slot / 2
        x = center - bar / 2
        rate, margin = result["win_rate"], result["margin"]
        height = base - y(rate)
        radius = min(4, height)
        high, low = y(rate + margin), y(max(rate - margin, 0))

        parts.append(
            f'<g class="mark"><title>Level {level}: {rate:.1%} +/- {margin:.1%}</title>'
            f'<rect x="{center - slot / 2}" y="{top}" width="{slot}" height="{plot_height}" fill="transparent"/>'
            f'<path class="bar" d="M{x},{base} v{radius - height} q0,{-radius} {radius},{-radius} '
            f'h{bar - 2 * radius} q{radius},0 {radius},{radius} v{height - radius} z"/>'
            f'<path class="whisker" d="M{center},{high} V{low} M{center - 5},{high} h10 M{center - 5},{low} h10"/>'
            f'<text class="value" x="{center}" y="{high - 6}" text-anchor="middle">{rate:.1%}</text>'
            f'<text x="{center}" y="{base + 18}" text-anchor="middle">{level}</text></g>'
        )

    parts.append(f'<line class="share" x1="{left}" x2="{width}" y1="{y(equal_share)}" y2="{y(equal_share)}"/>'
                 f'<text x="{left + (width - left) / 2}" y="{base + 38}" text-anchor="middle">Level</text></svg>')

    return "".join(parts)


def describe_levels(args: argparse.Namespace) -> str:
    if args.strategy == "threshold":
        return "Level: stay above this many points."
    if args.strategy == "cards":
        return "Level: stay at this many number cards."
    if args.strategy == "bust_risk":
        return "Level: highest accepted chance of busting, in percent."
    if args.strategy == "rough_risk":
        return "Level: stay when your number cards, each minus 1, total more than this."

    return (f"Level: stay above this many points while holding a Second Chance, "
            f"otherwise above {args.stand_value}.")


def write_report(
    path: str,
    results: list[tuple[int, dict[str, float]]],
    args: argparse.Namespace,
) -> None:
    """Save the results as a standalone HTML page holding a chart and a table."""
    equal_share = 1 / args.players
    rows = "".join(
        f"<tr><td>{level}</td><td>{r['win_rate']:.1%}</td><td>{r['margin']:.1%}</td>"
        f"<td>{r['points_per_round']:.2f}</td><td>{r['bust_rate']:.1%}</td>"
        f"<td>{r['rounds_per_game']:.2f}</td></tr>"
        for level, r in results
    )

    page = f"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<title>Flip 7 simulation: {args.strategy}</title>
<style>
  :root {{ color-scheme: light dark; --surface: #fcfcfb; --ink: #0b0b0b; --muted: #52514e;
           --line: #e4e3df; --series: #2a78d6; }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --surface: #1a1a19; --ink: #ffffff; --muted: #c3c2b7; --line: #383835; --series: #3987e5; }}
  }}
  body {{ background: var(--surface); color: var(--ink); font: 14px system-ui, sans-serif; margin: 32px; }}
  p {{ color: var(--muted); }}
  .scroll {{ overflow-x: auto; }}
  svg text {{ fill: var(--muted); font-size: 12px; }}
  svg text.value {{ fill: var(--ink); }}
  .grid {{ stroke: var(--line); }}
  .bar {{ fill: var(--series); }}
  .mark:hover .bar {{ opacity: 0.8; }}
  .whisker {{ stroke: var(--ink); fill: none; }}
  .share {{ stroke: var(--muted); stroke-dasharray: 4 4; }}
  table {{ border-collapse: collapse; margin-top: 24px; font-variant-numeric: tabular-nums; }}
  th, td {{ border-bottom: 1px solid var(--line); padding: 6px 12px; text-align: right; }}
</style>
<h1>Win rate by level: {args.strategy} strategy</h1>
<p>{args.players} players, {args.games} games per level, seed {args.seed}. Opponents stay above
{args.baseline} points. {describe_levels(args)} Dashed line: an equal-strength player ({equal_share:.1%}).
Whiskers: 95% confidence interval.</p>
<div class="scroll">{build_chart(results, equal_share)}</div>
<table>
<tr><th>Level</th><th>Win rate</th><th>+/-</th><th>Points/round</th><th>Bust rate</th><th>Rounds/game</th></tr>
{rows}
</table>
</html>
"""
    pathlib.Path(path).write_text(page, encoding="utf-8")


def build_challenger(args: argparse.Namespace, level: int) -> strategy.Strategy:
    if args.strategy == "second_chance":
        return strategy.SecondChanceStrategy(level, args.stand_value)

    return STRATEGIES[args.strategy](level)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Flip 7 Monte Carlo simulator")
    parser.add_argument("--strategy", choices=STRATEGIES, default="threshold",
                        help="challenger strategy")
    parser.add_argument("--levels", type=int, nargs="+", default=[10, 15, 20, 25, 30, 35],
                        help="values of the challenger's setting to test")
    parser.add_argument("--baseline", type=int, default=20,
                        help="threshold used by all other players")
    parser.add_argument("--stand-value", type=int, default=28,
                        help="second_chance only: threshold used without a Second Chance")
    parser.add_argument("--players", type=int, default=4)
    parser.add_argument("--games", type=int, default=10000, help="games per level")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--report", nargs="?", const="report.html",
                        help="also save a chart and table as HTML (default name: report.html)")
    args = parser.parse_args()

    if args.players < 2:
        parser.error("--players must be at least 2")
    if args.games < 1:
        parser.error("--games must be at least 1")

    return args


def main():
    args = parse_args()
    baseline = strategy.ThresholdStrategy(args.baseline)

    print(f"strategy={args.strategy} baseline={args.baseline} "
          f"players={args.players} games={args.games} seed={args.seed}")
    print(f"An equal-strength player wins {1 / args.players:.1%} of games.\n")
    print(f"{'level':>5}  {'win rate':>8}  {'+/-':>5}  {'pts/round':>9}  "
          f"{'bust rate':>9}  {'rounds':>6}")

    results = []

    for level in args.levels:
        result = run_level(
            build_challenger(args, level),
            baseline,
            args.players,
            args.games,
            args.seed,
        )
        results.append((level, result))
        print(f"{level:>5}  {result['win_rate']:>8.1%}  {result['margin']:>5.1%}  "
              f"{result['points_per_round']:>9.2f}  {result['bust_rate']:>9.1%}  "
              f"{result['rounds_per_game']:>6.2f}")

    if args.report:
        write_report(args.report, results, args)
        print(f"\nReport saved to {args.report}")


if __name__ == "__main__":
    main()
