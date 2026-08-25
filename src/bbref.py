from io import StringIO
from datetime import datetime
import pandas as pd
import requests
import bs4
import urllib

class Stats():

    def __init__ (
        self, 
    ):
        self.ts = datetime.now()
        self.data = pd.DataFrame()

    def __repr__(self):
        return f"{self.ts} | {len(self.data)}"

    @staticmethod
    def get_player_bbr(
            player:str,
            default:bool=True
        ):
        player = requests.get(f'https://www.baseball-reference.com/search/search.fcgi?hint=&search={player}&pid=&idx=')
        soup = bs4.BeautifulSoup(player.text, 'html.parser')
        url = player.url  # single exact match redirects to the player page
        for item in soup.select('div.search-item-url'):
            url = 'https://www.baseball-reference.com' + item.get_text(strip=True)
            if default: break

        player_page = requests.get(url)
        if player_page.status_code != 200: raise ValueError(f"Got code {player_page.status_code} from BBREF")
        page = bs4.BeautifulSoup(player_page.text.replace('<!--', '').replace('-->', ''), 'html.parser')
        dfs = {d['id']: pd.read_html(StringIO(str(d)))[0] for d in page.select('div[id^="all_players"]') if d.table}
        return {k.replace('all_players_', ''): v for k, v in dfs.items()}
    @staticmethod
    def get_player_savant(
            player:str,
            default:bool=True
    ):
        hits = requests.get('https://baseballsavant.mlb.com/player/search-all', params={'search': player}).json()
        if not hits: raise ValueError(f"No Baseball Savant player matching {player!r}")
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
        return dfs
