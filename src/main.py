from stats_api import PlayerStats
import math
# Goal: calculate confidence intervals 

def confidence_interval(
        p_hat,
        n,
        z = 1.96,
):
    se = math.sqrt(
        (p_hat * (1-p_hat)) / n
    )
    me = se*z
    return f'{p_hat} +/- {me}'


# print(confidence_interval(.3, 100))


player = PlayerStats(name='Carson Benge')
batting = player.get_player_bbr()['standard_batting']
season = batting[batting['Season'].astype(str) == '2026'].iloc[0]

carson_true_ba = confidence_interval(p_hat=float(season['BA']), n=int(season['AB']))
print(carson_true_ba)
breakpoint()