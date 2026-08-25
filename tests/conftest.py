import pytest
import pandas as pd
from bbref import Stats

class Player():
    def __init__(self):
        self.data = init_player_data()

@pytest.fixture
def init_player_data():
    return Stats().get_player_bbr("Barry Bonds")
