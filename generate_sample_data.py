"""
Sample Data Generator for Valorant Dashboard Demo
===============================================

This script generates realistic sample data for the Valorant dashboard
to demonstrate all features while the web scraping is being refined.

Author: Power BI Dashboard Project
Date: August 2025
"""

import pandas as pd
import random
import numpy as np
from datetime import datetime, timedelta
import json

class SampleDataGenerator:
    def __init__(self, data_folder="G:\\PowerBI-Project\\Data"):
        self.data_folder = data_folder
        
        # Sample team data
        self.teams = {
            'EMEA': ['FNATIC', 'Team Heretics', 'NAVI', 'FUT Esports', 'Team Vitality', 'KOI', 'BBL Esports'],
            'NA': ['Sentinels', 'NRG', 'Cloud9', 'Loud', 'Leviatán', 'Evil Geniuses', '100 Thieves'],
            'PAC': ['Paper Rex', 'DRX', 'Gen.G', 'T1', 'Talon Esports', 'Team Secret', 'Global Esports'],
            'CN': ['EDward Gaming', 'Bilibili Gaming', 'JDG', 'Trace Esports', 'FunPlus Phoenix', 'Tyloo', 'Nova Esports']
        }
        
        # Sample player names
        self.players = {
            'FNATIC': ['Derke', 'Chronicle', 'Leo', 'Boaster', 'Alfajer'],
            'Sentinels': ['TenZ', 'zekken', 'johnqt', 'Sacy', 'zellsis'],
            'Paper Rex': ['f0rsakeN', 'mindfreak', 'Jinggg', 'something', 'd4v41'],
            'EDward Gaming': ['Smoggy', 'nobody', 'KangKang', 'Chichoo', 'S1Mon']
        }
        
        # Valorant agents by role
        self.agents = {
            'Duelist': ['Jett', 'Reyna', 'Phoenix', 'Raze', 'Yoru', 'Neon'],
            'Initiator': ['Sova', 'Breach', 'Skye', 'KAY/O', 'Fade', 'Gekko'],
            'Controller': ['Brimstone', 'Omen', 'Viper', 'Astra', 'Harbor'],
            'Sentinel': ['Sage', 'Cypher', 'Killjoy', 'Chamber', 'Deadlock']
        }
        
        # Valorant maps
        self.maps = ['Bind', 'Haven', 'Split', 'Ascent', 'Icebox', 'Breeze', 'Fracture', 'Pearl', 'Lotus', 'Sunset']
        
        # Event types
        self.events = [
            {'name': 'VCT 2025 Stage 1', 'type': 'Stage 1', 'date_range': ('2025-02-01', '2025-04-15')},
            {'name': 'VCT 2025 Masters Madrid', 'type': 'Masters', 'date_range': ('2025-03-20', '2025-04-05')},
            {'name': 'VCT 2025 Stage 2', 'type': 'Stage 2', 'date_range': ('2025-05-01', '2025-07-15')},
            {'name': 'VCT 2025 Masters Toronto', 'type': 'Masters', 'date_range': ('2025-06-10', '2025-06-25')},
            {'name': 'VCT 2025 Champions', 'type': 'Champions', 'date_range': ('2025-08-10', '2025-08-25')}
        ]
    
    def generate_teams_data(self):
        """Generate sample teams data"""
        teams_data = []
        
        for region, team_list in self.teams.items():
            for team_name in team_list:
                # Generate realistic performance stats
                matches_played = random.randint(20, 40)
                wins = random.randint(int(matches_played * 0.3), int(matches_played * 0.8))
                losses = matches_played - wins
                win_rate = round((wins / matches_played) * 100, 2)
                
                maps_played = matches_played * random.randint(2, 3)
                maps_won = random.randint(int(maps_played * 0.4), int(maps_played * 0.7))
                maps_lost = maps_played - maps_won
                map_win_rate = round((maps_won / maps_played) * 100, 2)
                
                team_data = {
                    'TeamID': team_name.replace(' ', '_').upper(),
                    'TeamName': team_name,
                    'Region': region,
                    'Wins': wins,
                    'Losses': losses,
                    'WinRate': win_rate,
                    'MapsWon': maps_won,
                    'MapsLost': maps_lost,
                    'MapWinRate': map_win_rate,
                    'RoundsWon': maps_won * random.randint(10, 15),
                    'RoundsLost': maps_lost * random.randint(8, 13),
                    'TeamURL': f"https://www.vlr.gg/team/{random.randint(1000, 9999)}/{team_name.lower().replace(' ', '-')}",
                    'LastUpdated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                
                teams_data.append(team_data)
        
        # Save teams data
        teams_df = pd.DataFrame(teams_data)
        teams_df.to_csv(f"{self.data_folder}/teams.csv", index=False)
        print(f"Generated {len(teams_data)} teams")
        return teams_df
    
    def generate_players_data(self):
        """Generate sample players data"""
        players_data = []
        
        # Generate players for major teams
        major_teams = ['FNATIC', 'Sentinels', 'Paper Rex', 'EDward Gaming']
        
        for team_name in major_teams:
            if team_name in self.players:
                player_list = self.players[team_name]
                region = [r for r, teams in self.teams.items() if team_name in teams][0]
                
                for player_name in player_list:
                    # Generate realistic player stats
                    acs = round(random.uniform(180, 280), 1)
                    kda = round(random.uniform(0.8, 1.8), 2)
                    kast = round(random.uniform(65, 85), 1)
                    adr = round(random.uniform(120, 180), 1)
                    hsp = round(random.uniform(15, 35), 1)
                    
                    # Assign most played agent
                    role = random.choice(list(self.agents.keys()))
                    most_played_agent = random.choice(self.agents[role])
                    
                    player_data = {
                        'PlayerID': f"{team_name}_{player_name}".replace(' ', '_'),
                        'PlayerName': player_name,
                        'TeamName': team_name,
                        'Region': region,
                        'ACS': acs,
                        'KDA': kda,
                        'KAST': kast,
                        'ADR': adr,
                        'HSP': hsp,
                        'MostPlayedAgent': most_played_agent,
                        'Role': role,
                        'Matches': random.randint(15, 35),
                        'Rounds': random.randint(300, 800),
                        'Kills': random.randint(400, 1200),
                        'Deaths': random.randint(300, 900),
                        'Assists': random.randint(200, 600),
                        'FirstBloods': random.randint(20, 80),
                        'ClutchesWon': random.randint(5, 25),
                        'ClutchesPlayed': random.randint(10, 40),
                        'PlayerURL': f"https://www.vlr.gg/player/{random.randint(1000, 9999)}/{player_name.lower()}",
                        'LastUpdated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    
                    players_data.append(player_data)
        
        # Add more players from other teams
        for region, team_list in self.teams.items():
            for team_name in team_list:
                if team_name not in major_teams:
                    # Generate 3-5 players per team
                    for i in range(random.randint(3, 5)):
                        player_name = f"Player{i+1}"
                        acs = round(random.uniform(150, 250), 1)
                        kda = round(random.uniform(0.7, 1.5), 2)
                        kast = round(random.uniform(60, 80), 1)
                        
                        role = random.choice(list(self.agents.keys()))
                        most_played_agent = random.choice(self.agents[role])
                        
                        player_data = {
                            'PlayerID': f"{team_name}_{player_name}".replace(' ', '_'),
                            'PlayerName': player_name,
                            'TeamName': team_name,
                            'Region': region,
                            'ACS': acs,
                            'KDA': kda,
                            'KAST': kast,
                            'ADR': round(random.uniform(100, 160), 1),
                            'HSP': round(random.uniform(12, 30), 1),
                            'MostPlayedAgent': most_played_agent,
                            'Role': role,
                            'Matches': random.randint(10, 30),
                            'Rounds': random.randint(200, 600),
                            'Kills': random.randint(200, 800),
                            'Deaths': random.randint(200, 700),
                            'Assists': random.randint(100, 400),
                            'FirstBloods': random.randint(10, 50),
                            'ClutchesWon': random.randint(2, 15),
                            'ClutchesPlayed': random.randint(5, 25),
                            'PlayerURL': f"https://www.vlr.gg/player/{random.randint(1000, 9999)}/{player_name.lower()}",
                            'LastUpdated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        }
                        
                        players_data.append(player_data)
        
        # Save players data
        players_df = pd.DataFrame(players_data)
        players_df.to_csv(f"{self.data_folder}/players.csv", index=False)
        print(f"Generated {len(players_data)} players")
        return players_df
    
    def generate_matches_data(self):
        """Generate sample matches data"""
        matches_data = []
        
        # Generate matches for each event
        for event in self.events:
            start_date = datetime.strptime(event['date_range'][0], '%Y-%m-%d')
            end_date = datetime.strptime(event['date_range'][1], '%Y-%m-%d')
            
            # Generate 20-50 matches per event
            num_matches = random.randint(20, 50)
            
            for i in range(num_matches):
                # Random date within event range
                match_date = start_date + timedelta(
                    days=random.randint(0, (end_date - start_date).days)
                )
                
                # Select random teams from different regions (for international events)
                if event['type'] in ['Masters', 'Champions']:
                    # International events - teams from different regions
                    all_teams = [team for teams in self.teams.values() for team in teams]
                    team1, team2 = random.sample(all_teams, 2)
                else:
                    # Regional events - teams from same region
                    region = random.choice(list(self.teams.keys()))
                    team1, team2 = random.sample(self.teams[region], 2)
                
                # Generate match score (BO3 or BO5)
                max_score = random.choice([2, 3])  # BO3 or BO5
                team1_score = random.randint(0, max_score)
                team2_score = max_score if team1_score < max_score else random.randint(0, max_score-1)
                
                winner = team1 if team1_score > team2_score else team2
                
                match_data = {
                    'MatchID': f"{event['name'].replace(' ', '_')}_{i+1}",
                    'Team1': team1,
                    'Team2': team2,
                    'Team1Score': team1_score,
                    'Team2Score': team2_score,
                    'Winner': winner,
                    'EventName': event['name'],
                    'EventType': event['type'],
                    'MatchDate': match_date.strftime('%Y-%m-%d %H:%M:%S'),
                    'TotalMaps': team1_score + team2_score,
                    'MatchURL': f"https://www.vlr.gg/match/{random.randint(10000, 99999)}/{team1.lower().replace(' ', '-')}-vs-{team2.lower().replace(' ', '-')}"
                }
                
                matches_data.append(match_data)
        
        # Save matches data
        matches_df = pd.DataFrame(matches_data)
        matches_df.to_csv(f"{self.data_folder}/matches.csv", index=False)
        print(f"Generated {len(matches_data)} matches")
        return matches_df
    
    def generate_agent_meta(self):
        """Generate sample agent meta data"""
        agent_meta_data = []
        
        for role, agent_list in self.agents.items():
            for agent in agent_list:
                # Generate realistic pick rates based on current meta
                if agent in ['Jett', 'Sova', 'Omen', 'KAY/O']:
                    pick_rate = round(random.uniform(70, 90), 1)
                elif agent in ['Raze', 'Sage', 'Cypher', 'Skye']:
                    pick_rate = round(random.uniform(40, 70), 1)
                else:
                    pick_rate = round(random.uniform(10, 40), 1)
                
                win_rate = round(random.uniform(45, 60), 1)
                matches = random.randint(50, 200)
                
                agent_data = {
                    'Agent': agent,
                    'PickRate': pick_rate,
                    'WinRate': win_rate,
                    'Matches': matches,
                    'Role': role,
                    'ScrapedDate': datetime.now().strftime('%Y-%m-%d')
                }
                
                agent_meta_data.append(agent_data)
        
        # Save agent meta data
        agent_df = pd.DataFrame(agent_meta_data)
        agent_df.to_csv(f"{self.data_folder}/agent_meta.csv", index=False)
        print(f"Generated meta data for {len(agent_meta_data)} agents")
        return agent_df
    
    def generate_map_meta(self):
        """Generate sample map meta data"""
        map_meta_data = []
        
        for map_name in self.maps:
            # Generate realistic map statistics
            pick_rate = round(random.uniform(8, 25), 1)
            attacker_win_rate = round(random.uniform(45, 55), 1)
            defender_win_rate = round(100 - attacker_win_rate + random.uniform(-3, 3), 1)
            
            map_data = {
                'Map': map_name,
                'PickRate': pick_rate,
                'AttackerWinRate': attacker_win_rate,
                'DefenderWinRate': defender_win_rate,
                'ScrapedDate': datetime.now().strftime('%Y-%m-%d')
            }
            
            map_meta_data.append(map_data)
        
        # Save map meta data
        map_df = pd.DataFrame(map_meta_data)
        map_df.to_csv(f"{self.data_folder}/map_meta.csv", index=False)
        print(f"Generated meta data for {len(map_meta_data)} maps")
        return map_df
    
    def generate_events_data(self):
        """Generate sample events data"""
        events_data = []
        
        for i, event in enumerate(self.events):
            event_data = {
                'EventID': f"event_{i+1}",
                'EventName': event['name'],
                'EventType': event['type'],
                'EventDate': event['date_range'][0],
                'URL': f"https://www.vlr.gg/event/{random.randint(1000, 9999)}/{event['name'].lower().replace(' ', '-')}"
            }
            
            events_data.append(event_data)
        
        # Save events data
        events_df = pd.DataFrame(events_data)
        events_df.to_csv(f"{self.data_folder}/events.csv", index=False)
        print(f"Generated {len(events_data)} events")
        return events_df
    
    def generate_all_sample_data(self):
        """Generate all sample data"""
        print("Generating comprehensive sample data for Valorant Dashboard...")
        
        # Generate all data types
        teams_df = self.generate_teams_data()
        players_df = self.generate_players_data()
        matches_df = self.generate_matches_data()
        events_df = self.generate_events_data()
        agent_df = self.generate_agent_meta()
        map_df = self.generate_map_meta()
        
        # Create summary
        summary = {
            'GenerationDate': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'TeamsGenerated': len(teams_df),
            'PlayersGenerated': len(players_df),
            'MatchesGenerated': len(matches_df),
            'EventsGenerated': len(events_df),
            'AgentsTracked': len(agent_df),
            'MapsTracked': len(map_df),
            'DataFiles': [
                'teams.csv',
                'players.csv',
                'matches.csv',
                'events.csv',
                'agent_meta.csv',
                'map_meta.csv'
            ]
        }
        
        # Save summary
        with open(f"{self.data_folder}/sample_data_summary.json", 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nSample data generation complete!")
        print(f"Teams: {summary['TeamsGenerated']}")
        print(f"Players: {summary['PlayersGenerated']}")
        print(f"Matches: {summary['MatchesGenerated']}")
        print(f"Events: {summary['EventsGenerated']}")
        print(f"Agents: {summary['AgentsTracked']}")
        print(f"Maps: {summary['MapsTracked']}")
        
        return summary

def main():
    """Generate sample data"""
    generator = SampleDataGenerator()
    generator.generate_all_sample_data()

if __name__ == "__main__":
    main()
