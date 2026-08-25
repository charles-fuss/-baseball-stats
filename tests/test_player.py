import pytest

# you need to pass in fixtures as args to resolve them
def test_stats_resolve(init_player_data):
    assert not init_player_data['all_players_standard_batting'].empty
