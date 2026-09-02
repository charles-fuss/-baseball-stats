import pytest
import pandas as pd
from stats_api import PlayerStats

# factory fixture
@pytest.fixture(scope='session')
def bbr():
    def query(name:str):
        return PlayerStats().get_player_bbr(name)
    return query



@pytest.fixture(scope='session')
def savant():
    def query(name:str):
            return PlayerStats().get_player_bbr(name)
    return query
