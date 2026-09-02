import pytest

current_mix_dfs = ['advanced_batting', 'advanced_pitching', 'standard_batting', 'standard_fielding', 'standard_pitching', 'value_batting', 'value_pitching']
current_hit_dfs = ['advanced_batting', 'standard_batting', 'standard_fielding', 'value_batting']
current_pitch_dfs = ['advanced_pitching', 'standard_fielding', 'standard_pitching', 'value_pitching']
old_player_hit_dfs = ['advanced_batting', 'batting_postseason', 'standard_batting', 'standard_fielding', 'value_batting']
old_player_pitch_dfs = ['advanced_batting', 'advanced_pitching', 'batting_postseason', 'pitching_postseason', 'standard_batting', 'standard_fielding', 'standard_pitching', 'value_batting', 'value_pitching']

def test_savant_stats_resolve(savant):
    assert len(savant("Jose Reyes")) > 0

def test_savant_pitchers(savant):
    assert list(savant("Nolan McClean").keys()) == current_pitch_dfs

def test_savant_hiters(savant):
    assert list(savant("Carson Benge").keys()) == current_hit_dfs

def test_savant_boomers_resolve(savant):
    assert len(savant("Keith Hernandez")) > 0

def test_savant_boomers(savant):
    assert list(savant("Keith Hernandez").keys()) == old_player_hit_dfs
    assert list(savant("Nolan Ryan").keys()) == old_player_pitch_dfs
    assert list(savant("Sandy Koufax").keys()) == old_player_pitch_dfs

def test_no_playoffs(savant):
    assert list(savant("Felix Hernandez").keys()) == current_mix_dfs
