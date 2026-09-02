from io import StringIO
from datetime import datetime
import pandas as pd
import requests
import bs4
import urllib
import re

TRIPLE_SLASH = ['BA', 'OBP', 'SLG']

class PlayerStats():

    def __init__ (
        self, 
        name
    ):
        self.name = name
        self.ts = datetime.now()
        self.bbr = pd.DataFrame()
        self.savant = pd.DataFrame()

    def __repr__(self):
        return f"{self.ts} | {len(self.data)}"

    def get_player_bbr(
            self,
            default:bool=True
        ):
        player = requests.get(f'https://www.baseball-reference.com/search/search.fcgi?hint=&search={self.name}&pid=&idx=')
        soup = bs4.BeautifulSoup(player.text, 'html.parser')
        url = player.url  # single exact match redirects to the player page
        for item in soup.select('div.search-item-url'):
            url = 'https://www.baseball-reference.com' + item.get_text(strip=True)
            if default: break

        player_page = requests.get(url)
        if player_page.status_code != 200: raise ValueError(f"Got code {player_page.status_code} from BBREF")
        page = bs4.BeautifulSoup(player_page.text.replace('<!--', '').replace('-->', ''), 'html.parser')
        dfs = {d['id']: pd.read_html(StringIO(str(d)))[0] for d in page.select('div[id^="all_players"]') if d.table}
        return dict(sorted((k.replace('all_players_', ''), v) for k, v in dfs.items()))

    def get_player_savant(
            self,
            default:bool=True
    ):
        hits = requests.get('https://baseballsavant.mlb.com/player/search-all', params={'search': self.name}).json()
        if not hits: raise ValueError(f"No Baseball Savant player matching {self.name!r}")
        if not default and len(hits) > 1: raise ValueError(f"{len(hits)} matches: {[h['name'] for h in hits]}")
        player_page = requests.get(f"https://baseballsavant.mlb.com/savant-player/{hits[0]['id']}")
        if player_page.status_code != 200: raise ValueError(f"Got code {player_page.status_code} from Savant")
        page = bs4.BeautifulSoup(player_page.text, 'html.parser')
        dfs = {}
        for table in page.find_all('table'):
            section = table.find_parent(id=True)
            if section is None: continue
            key, n = section['id'], 1
            while key in dfs: n += 1; key = f"{section['id']}_{n}"
            dfs[key] = pd.read_html(StringIO(str(table)))[0]
        return dict(sorted(dfs.items()))
    
    def get_triple_slash (
            self,
            blend_all_years:bool = True,
            year:int = 2026
        ) -> pd.DataFrame:
        batting_df = self.get_player_bbr()['standard_batting']
        # bbref repeats the header mid-table and appends career / 162-game / per-team summary rows
        seasons = batting_df[batting_df['Season'].astype(str).str.fullmatch(r'\d{4}')].copy()
        seasons['Season'] = seasons['Season'].astype(int)
        try:
            all_years = seasons[TRIPLE_SLASH].astype(float)
        except ValueError as e:
            print(f"failed to convert triple slash to floats ({e})")
            return pd.DataFrame(columns=TRIPLE_SLASH)
        if blend_all_years:
            ab = seasons['AB'].astype(float)
            blended = all_years.mul(ab, axis=0).sum() / all_years.notna().mul(ab, axis=0).sum()
            return blended.to_frame().T
        return all_years[seasons['Season'] == year].reset_index(drop=True)

class TeamStats():

    TEAM_TABLES = ('players_standard_batting', 'players_standard_pitching', 'the40man',
                   'players_standard_fielding', 'players_value_batting', 'players_value_pitching')

    def __init__ (
        self,
        team,
        year
    ):
        self.team = team
        self.year = year
        self.ts = datetime.now()
        self.bbr = pd.DataFrame()
        self.savant = pd.DataFrame()

    def __repr__(self):
        return f"{self.ts} | {self.team} {self.year}"

    @staticmethod
    def get_team_bbr(
        team:str,
        year:int
    ):
        team_page = requests.get(f"https://www.baseball-reference.com/teams/{team}/{year}.shtml")
        if team_page.status_code != 200: raise ValueError(f"Got code {team_page.status_code} from BBREF")
        page = bs4.BeautifulSoup(team_page.text.replace('<!--', '').replace('-->', ''), 'html.parser')
        dfs = {t['id'].replace('players_', ''): pd.read_html(StringIO(str(t)))[0]
               for t in page.find_all('table', id=lambda i: i in TeamStats.TEAM_TABLES)}
        dfs['record'] = re.search(r'Record:\s*([\d-]+)', page.find(id='meta').get_text()).group(1)
        return dict(sorted(dfs.items()))

    @staticmethod
    def get_league_savant(
        year:int
    ):
        league_page = requests.get(f"https://baseballsavant.mlb.com/league?season={year}")
        if league_page.status_code != 200: raise ValueError(f"Got code {league_page.status_code} from Savant")
        page = bs4.BeautifulSoup(league_page.text, 'html.parser')
        dfs = {}
        for table in page.select('#statcastHitting table, #statcastPitching table'):
            key, n = table.find_parent(id=True)['id'], 1
            while key in dfs: n += 1; key = f"{table.find_parent(id=True)['id']}_{n}"
            dfs[key] = pd.read_html(StringIO(str(table)))[0]
        return dict(sorted(dfs.items()))
