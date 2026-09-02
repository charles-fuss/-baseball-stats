import pytest


current_mix_dfs = ['advanced_batting', 'advanced_pitching', 'batting_postseason', 'pitching_postseason', 'standard_batting', 'standard_fielding', 'standard_pitching', 'value_batting', 'value_pitching']
current_pure_hit_dfs = ['advanced_batting', 'batting_postseason', 'standard_batting', 'standard_fielding', 'value_batting']

def test_stats_resolve(bbr):
    assert len(bbr('Jose Reyes')) > 0

def test_bbr_hit_resolve(bbr):
    assert list(bbr('Keith Hernandez').keys()) == current_pure_hit_dfs

def test_bbr_pitcher_resolve(bbr):
    assert list(bbr('Nolan Ryan').keys()) == current_mix_dfs

def test_bbr_mix_resolve(bbr):
    assert list(bbr('Shohei Ohtani').keys()) == current_mix_dfs
