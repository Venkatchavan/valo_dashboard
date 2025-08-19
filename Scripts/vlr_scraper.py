"""
VLR.gg Valorant Esports Data Scraper
====================================

This script scrapes comprehensive Valorant esports data from VLR.gg including:
- Team statistics and performance
- Player statistics and agent usage
- Match results and meta trends
- Event data and tournament information

Author: Power BI Dashboard Project
Date: August 2025
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import json
import logging
from datetime import datetime, timedelta
import os
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import warnings
warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VLRScraper:
    def __init__(self, data_folder="G:\\PowerBI-Project\\Data"):
        """Initialize the VLR scraper with data folder path"""
        self.base_url = "https://www.vlr.gg"
        self.data_folder = data_folder
        self.session = requests.Session()
        
        # Set headers to mimic browser requests
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Regional mappings
        self.regions = {
            'NA': ['United States', 'Canada', 'North America'],
            'EMEA': ['Europe', 'Turkey', 'CIS', 'MENA', 'Africa'],
            'PAC': ['Asia-Pacific', 'Japan', 'Korea', 'Australia', 'Pacific'],
            'CN': ['China']
        }
        
        # Agent mappings for consistency
        self.agents = [
            'Jett', 'Reyna', 'Phoenix', 'Raze', 'Yoru', 'Neon',  # Duelists
            'Sova', 'Breach', 'Skye', 'KAY/O', 'Fade', 'Gekko',  # Initiators
            'Brimstone', 'Omen', 'Viper', 'Astra', 'Harbor',     # Controllers
            'Sage', 'Cypher', 'Killjoy', 'Chamber', 'Deadlock'   # Sentinels
        ]
        
        # Maps in Valorant
        self.maps = [
            'Bind', 'Haven', 'Split', 'Ascent', 'Icebox', 
            'Breeze', 'Fracture', 'Pearl', 'Lotus', 'Sunset'
        ]
        
        # Create data folder if it doesn't exist
        os.makedirs(self.data_folder, exist_ok=True)
        
    def setup_selenium_driver(self):
        """Setup Selenium WebDriver for dynamic content"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        try:
            driver = webdriver.Chrome(options=chrome_options)
            return driver
        except Exception as e:
            logger.error(f"Failed to setup Chrome driver: {e}")
            return None
    
    def make_request(self, url, retries=3, delay=1):
        """Make HTTP request with retry logic"""
        for attempt in range(retries):
            try:
                response = self.session.get(url, timeout=30)
                response.raise_for_status()
                time.sleep(delay)  # Rate limiting
                return response
            except requests.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt < retries - 1:
                    time.sleep(delay * (attempt + 1))
                else:
                    logger.error(f"Failed to fetch {url} after {retries} attempts")
                    return None
    
    def get_event_list(self):
        """Scrape list of major events and tournaments"""
        logger.info("Scraping event list...")
        events_data = []
        
        # Major events to scrape
        event_urls = [
            '/events',
            '/events/completed',
            '/events/stats'
        ]
        
        for event_url in event_urls:
            response = self.make_request(f"{self.base_url}{event_url}")
            if not response:
                continue
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find event containers
            event_containers = soup.find_all('div', class_=['event-item', 'events-container'])
            
            for container in event_containers:
                try:
                    # Extract event information
                    event_link = container.find('a')
                    if event_link:
                        event_name = event_link.get_text(strip=True)
                        event_id = event_link.get('href', '').split('/')[-1]
                        
                        # Determine event type and stage
                        event_type = self.classify_event_type(event_name)
                        
                        # Extract date information if available
                        date_elem = container.find('div', class_=['event-dates', 'date'])
                        event_date = date_elem.get_text(strip=True) if date_elem else 'Unknown'
                        
                        events_data.append({
                            'EventID': event_id,
                            'EventName': event_name,
                            'EventType': event_type,
                            'EventDate': event_date,
                            'URL': f"{self.base_url}{event_link.get('href')}"
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing event: {e}")
                    continue
        
        # Save events data
        events_df = pd.DataFrame(events_data)
        events_df.to_csv(f"{self.data_folder}/events.csv", index=False)
        logger.info(f"Scraped {len(events_data)} events")
        
        return events_df
    
    def classify_event_type(self, event_name):
        """Classify event type based on name"""
        event_name_lower = event_name.lower()
        
        if any(word in event_name_lower for word in ['champions', 'championship']):
            return 'Champions'
        elif any(word in event_name_lower for word in ['masters']):
            return 'Masters'
        elif any(word in event_name_lower for word in ['stage 1', 'challengers 1']):
            return 'Stage 1'
        elif any(word in event_name_lower for word in ['stage 2', 'challengers 2']):
            return 'Stage 2'
        elif any(word in event_name_lower for word in ['qualifier', 'lcq']):
            return 'Qualifier'
        else:
            return 'Other'
    
    def scrape_team_stats(self, event_urls=None):
        """Scrape team statistics and performance data"""
        logger.info("Scraping team statistics...")
        teams_data = []
        
        # Get teams from rankings page
        response = self.make_request(f"{self.base_url}/rankings")
        if response:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for team links using the actual pattern from VLR.gg
            team_links = soup.find_all('a', href=True)
            team_elements = [a for a in team_links if '/team/' in a.get('href', '')]
            
            processed_teams = set()  # To avoid duplicates
            
            for team_elem in team_elements:
                try:
                    team_url = team_elem.get('href')
                    if not team_url or team_url in processed_teams:
                        continue
                    
                    processed_teams.add(team_url)
                    
                    # Extract team name from text
                    team_text = team_elem.get_text(strip=True)
                    
                    # Skip if it's just a number or rank
                    if team_text.isdigit() or len(team_text) < 2:
                        continue
                    
                    # Clean team name (remove rank numbers and extra text)
                    team_name = team_text
                    if team_name.endswith('Europe') or team_name.endswith('Americas') or team_name.endswith('Pacific'):
                        team_name = team_name[:-7].strip()
                    if team_name.endswith('Asia'):
                        team_name = team_name[:-4].strip()
                    
                    team_id = team_url.split('/')[-1] if team_url else team_name.replace(' ', '_')
                    
                    # Determine region from team page or text
                    region = self.extract_region_from_team_text(team_text)
                    
                    # Get basic team stats (simplified for now)
                    team_stats = {
                        'Wins': 0,
                        'Losses': 0,
                        'WinRate': 0.0,
                        'MapsWon': 0,
                        'MapsLost': 0,
                        'MapWinRate': 0.0,
                        'RoundsWon': 0,
                        'RoundsLost': 0,
                        'RoundWinRate': 0.0
                    }
                    
                    team_data = {
                        'TeamID': team_id,
                        'TeamName': team_name,
                        'Region': region,
                        'TeamURL': f"{self.base_url}{team_url}",
                        **team_stats
                    }
                    
                    teams_data.append(team_data)
                    
                    # Limit to prevent too many requests
                    if len(teams_data) >= 50:
                        break
                        
                except Exception as e:
                    logger.warning(f"Error processing team: {e}")
                    continue
        
        # Save teams data
        teams_df = pd.DataFrame(teams_data)
        teams_df.to_csv(f"{self.data_folder}/teams.csv", index=False)
        logger.info(f"Scraped {len(teams_data)} teams")
        
        return teams_df
    
    def get_team_detailed_stats(self, team_url):
        """Get detailed statistics for a specific team"""
        stats = {
            'Wins': 0,
            'Losses': 0,
            'WinRate': 0.0,
            'MapsWon': 0,
            'MapsLost': 0,
            'MapWinRate': 0.0,
            'RoundsWon': 0,
            'RoundsLost': 0,
            'RoundWinRate': 0.0
        }
        
        try:
            response = self.make_request(team_url)
            if not response:
                return stats
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for match history and stats
            match_elements = soup.find_all('div', class_=['match-item', 'wf-card'])
            
            for match in match_elements[:20]:  # Last 20 matches
                # Extract win/loss info
                result_elem = match.find('div', class_=['match-result', 'score'])
                if result_elem and 'W' in result_elem.get_text():
                    stats['Wins'] += 1
                elif result_elem and 'L' in result_elem.get_text():
                    stats['Losses'] += 1
            
            # Calculate win rate
            total_matches = stats['Wins'] + stats['Losses']
            if total_matches > 0:
                stats['WinRate'] = round(stats['Wins'] / total_matches * 100, 2)
                
        except Exception as e:
            logger.warning(f"Error getting team stats: {e}")
            
        return stats
    
    def extract_region_from_team_text(self, team_text):
        """Extract region from team text"""
        team_text_lower = team_text.lower()
        
        if 'europe' in team_text_lower or 'emea' in team_text_lower:
            return 'EMEA'
        elif 'americas' in team_text_lower or 'north america' in team_text_lower or 'south america' in team_text_lower:
            return 'NA'
        elif 'pacific' in team_text_lower or 'asia' in team_text_lower or 'korea' in team_text_lower or 'japan' in team_text_lower:
            return 'PAC'
        elif 'china' in team_text_lower or 'cn' in team_text_lower:
            return 'CN'
        else:
            return 'Unknown'
    
    def map_to_region(self, location):
        """Map location/country to region"""
        for region, countries in self.regions.items():
            if any(country.lower() in location.lower() for country in countries):
                return region
        return 'Other'
    
    def scrape_player_stats(self):
        """Scrape player statistics and performance data"""
        logger.info("Scraping player statistics...")
        players_data = []
        
        # Get players from stats page
        response = self.make_request(f"{self.base_url}/stats")
        if response:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            player_elements = soup.find_all('tr', class_=['stats-player', 'player-row'])
            
            for player_elem in player_elements:
                try:
                    # Extract player info
                    player_link = player_elem.find('a')
                    if not player_link:
                        continue
                        
                    player_name = player_link.get_text(strip=True)
                    player_url = player_link.get('href')
                    player_id = player_url.split('/')[-1] if player_url else player_name.replace(' ', '_')
                    
                    # Extract team info
                    team_elem = player_elem.find('div', class_=['player-team', 'team'])
                    team_name = team_elem.get_text(strip=True) if team_elem else 'Unknown'
                    
                    # Extract stats from table columns
                    stat_cells = player_elem.find_all('td')
                    stats = self.extract_player_stats_from_cells(stat_cells)
                    
                    # Get detailed player stats
                    detailed_stats = self.get_player_detailed_stats(f"{self.base_url}{player_url}")
                    
                    player_data = {
                        'PlayerID': player_id,
                        'PlayerName': player_name,
                        'TeamName': team_name,
                        'PlayerURL': f"{self.base_url}{player_url}",
                        **stats,
                        **detailed_stats
                    }
                    
                    players_data.append(player_data)
                    
                except Exception as e:
                    logger.warning(f"Error processing player: {e}")
                    continue
        
        # Save players data
        players_df = pd.DataFrame(players_data)
        players_df.to_csv(f"{self.data_folder}/players.csv", index=False)
        logger.info(f"Scraped {len(players_data)} players")
        
        return players_df
    
    def extract_player_stats_from_cells(self, cells):
        """Extract player statistics from table cells"""
        stats = {
            'ACS': 0.0,
            'KDA': 0.0,
            'KAST': 0.0,
            'ADR': 0.0,
            'HSP': 0.0,
            'FK': 0,
            'FD': 0,
            'FKFD': 0.0
        }
        
        try:
            if len(cells) >= 6:
                # Common stat positions (may vary by page layout)
                stats['ACS'] = float(cells[2].get_text(strip=True)) if cells[2].get_text(strip=True).replace('.', '').isdigit() else 0.0
                stats['KDA'] = float(cells[3].get_text(strip=True)) if cells[3].get_text(strip=True).replace('.', '').isdigit() else 0.0
                stats['KAST'] = float(cells[4].get_text(strip=True).replace('%', '')) if '%' in cells[4].get_text(strip=True) else 0.0
                stats['ADR'] = float(cells[5].get_text(strip=True)) if cells[5].get_text(strip=True).replace('.', '').isdigit() else 0.0
                
        except (ValueError, IndexError) as e:
            logger.warning(f"Error extracting player stats: {e}")
            
        return stats
    
    def get_player_detailed_stats(self, player_url):
        """Get detailed statistics for a specific player"""
        stats = {
            'Matches': 0,
            'Rounds': 0,
            'Kills': 0,
            'Deaths': 0,
            'Assists': 0,
            'FirstBloods': 0,
            'ClutchesWon': 0,
            'ClutchesPlayed': 0,
            'ClutchRate': 0.0,
            'MostPlayedAgent': 'Unknown'
        }
        
        try:
            response = self.make_request(player_url)
            if not response:
                return stats
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract match statistics
            stat_elements = soup.find_all('div', class_=['stat-value', 'player-stat'])
            
            # Extract agent usage
            agent_elements = soup.find_all('div', class_=['agent-item', 'agent-usage'])
            if agent_elements:
                # Get most played agent (first in list usually)
                most_played = agent_elements[0].find('img')
                if most_played:
                    stats['MostPlayedAgent'] = most_played.get('alt', 'Unknown')
                    
        except Exception as e:
            logger.warning(f"Error getting player detailed stats: {e}")
            
        return stats
    
    def scrape_match_data(self, limit=1000):
        """Scrape match results and detailed match data"""
        logger.info("Scraping match data...")
        matches_data = []
        
        # Try different match URLs to get more data
        match_urls = [
            '/matches',
            '/matches/results',
            '/matches/upcoming'
        ]
        
        for match_url in match_urls:
            if len(matches_data) >= limit:
                break
                
            page = 1
            while len(matches_data) < limit and page <= 5:  # Limit pages to avoid too many requests
                response = self.make_request(f"{self.base_url}{match_url}?page={page}")
                if not response:
                    break
                    
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for all links that might be matches
                all_links = soup.find_all('a', href=True)
                match_links = [a for a in all_links if '/match/' in a.get('href', '') or 
                              any(vs_word in a.get_text().lower() for vs_word in ['vs', 'v ', ' v '])]
                
                if not match_links:
                    break
                    
                for match_elem in match_links:
                    if len(matches_data) >= limit:
                        break
                        
                    try:
                        match_data = self.extract_match_info(match_elem)
                        if match_data and match_data['MatchID'] not in [m.get('MatchID') for m in matches_data]:
                            matches_data.append(match_data)
                            
                    except Exception as e:
                        logger.warning(f"Error processing match: {e}")
                        continue
                
                page += 1
        
        # Save matches data
        matches_df = pd.DataFrame(matches_data)
        matches_df.to_csv(f"{self.data_folder}/matches.csv", index=False)
        logger.info(f"Scraped {len(matches_data)} matches")
        
        return matches_df
    
    def extract_match_info(self, match_elem):
        """Extract information from a single match element"""
        try:
            match_url = match_elem.get('href')
            match_id = match_url.split('/')[-1] if match_url else None
            
            if not match_id:
                return None
            
            # Try multiple selectors for team names
            team_elements = (
                match_elem.find_all('div', class_=['team', 'match-team']) or
                match_elem.find_all('span', class_=['team-name']) or
                match_elem.find_all('div', class_=['wf-card-team']) or
                match_elem.find_all('div', class_=['team-name']) or
                []
            )
            
            # If no team elements found in the card, extract from URL/title
            if not team_elements:
                # Try to extract team names from match title/URL
                match_title = match_elem.get('title', '') or match_elem.get_text(strip=True)
                if ' vs ' in match_title:
                    teams = match_title.split(' vs ')
                    team1 = teams[0].strip() if len(teams) > 0 else 'Unknown'
                    team2 = teams[1].strip().split(' ')[0] if len(teams) > 1 else 'Unknown'
                else:
                    team1 = 'Unknown'
                    team2 = 'Unknown'
            else:
                team1 = team_elements[0].get_text(strip=True) if len(team_elements) > 0 else 'Unknown'
                team2 = team_elements[1].get_text(strip=True) if len(team_elements) > 1 else 'Unknown'
            
            # Try multiple selectors for score
            score_elem = (
                match_elem.find('div', class_=['match-score', 'score']) or
                match_elem.find('span', class_=['score']) or
                match_elem.find('div', class_=['wf-card-score']) or
                None
            )
            score = score_elem.get_text(strip=True) if score_elem else '0-0'
            
            # Try multiple selectors for event info
            event_elem = (
                match_elem.find('div', class_=['match-event', 'event']) or
                match_elem.find('span', class_=['event-name']) or
                match_elem.find('div', class_=['wf-card-event']) or
                None
            )
            event_name = event_elem.get_text(strip=True) if event_elem else 'Unknown'
            
            # Try multiple selectors for date
            date_elem = (
                match_elem.find('div', class_=['match-date', 'date']) or
                match_elem.find('span', class_=['date']) or
                match_elem.find('div', class_=['wf-card-date']) or
                None
            )
            match_date = date_elem.get_text(strip=True) if date_elem else 'Unknown'
            
            # Determine winner and map info
            score_parts = score.split('-') if '-' in score else ['0', '0']
            team1_score = int(score_parts[0]) if score_parts[0].isdigit() else 0
            team2_score = int(score_parts[1]) if len(score_parts) > 1 and score_parts[1].isdigit() else 0
            
            winner = team1 if team1_score > team2_score else team2
            
            return {
                'MatchID': match_id,
                'Team1': team1,
                'Team2': team2,
                'Team1Score': team1_score,
                'Team2Score': team2_score,
                'Winner': winner,
                'EventName': event_name,
                'EventType': self.classify_event_type(event_name),
                'MatchDate': match_date,
                'MatchURL': f"{self.base_url}{match_url}"
            }
            
        except Exception as e:
            logger.warning(f"Error extracting match info: {e}")
            return None
    
    def scrape_meta_trends(self):
        """Scrape agent and map pick/ban data for meta analysis"""
        logger.info("Scraping meta trends...")
        
        # Scrape agent meta
        agent_data = self.scrape_agent_meta()
        
        # Scrape map meta
        map_data = self.scrape_map_meta()
        
        return agent_data, map_data
    
    def scrape_agent_meta(self):
        """Scrape agent pick/ban rates and usage statistics"""
        agent_meta_data = []
        
        # Get agent stats from stats page
        response = self.make_request(f"{self.base_url}/stats/agents")
        if response:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            agent_elements = soup.find_all('tr', class_=['agent-row', 'stats-row'])
            
            for agent_elem in agent_elements:
                try:
                    # Extract agent name
                    agent_img = agent_elem.find('img')
                    agent_name = agent_img.get('alt') if agent_img else 'Unknown'
                    
                    # Extract usage stats
                    stat_cells = agent_elem.find_all('td')
                    
                    if len(stat_cells) >= 4:
                        pick_rate = self.extract_percentage(stat_cells[1].get_text(strip=True))
                        win_rate = self.extract_percentage(stat_cells[2].get_text(strip=True))
                        matches = self.extract_number(stat_cells[3].get_text(strip=True))
                        
                        agent_meta_data.append({
                            'Agent': agent_name,
                            'PickRate': pick_rate,
                            'WinRate': win_rate,
                            'Matches': matches,
                            'Role': self.get_agent_role(agent_name),
                            'ScrapedDate': datetime.now().strftime('%Y-%m-%d')
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing agent meta: {e}")
                    continue
        
        # Save agent meta data
        agent_df = pd.DataFrame(agent_meta_data)
        agent_df.to_csv(f"{self.data_folder}/agent_meta.csv", index=False)
        logger.info(f"Scraped meta data for {len(agent_meta_data)} agents")
        
        return agent_df
    
    def scrape_map_meta(self):
        """Scrape map pick/ban rates and statistics"""
        map_meta_data = []
        
        # Get map stats
        response = self.make_request(f"{self.base_url}/stats/maps")
        if response:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            map_elements = soup.find_all('tr', class_=['map-row', 'stats-row'])
            
            for map_elem in map_elements:
                try:
                    # Extract map name
                    map_name_elem = map_elem.find('td')
                    map_name = map_name_elem.get_text(strip=True) if map_name_elem else 'Unknown'
                    
                    # Extract stats
                    stat_cells = map_elem.find_all('td')
                    
                    if len(stat_cells) >= 4:
                        pick_rate = self.extract_percentage(stat_cells[1].get_text(strip=True))
                        att_win_rate = self.extract_percentage(stat_cells[2].get_text(strip=True))
                        def_win_rate = self.extract_percentage(stat_cells[3].get_text(strip=True))
                        
                        map_meta_data.append({
                            'Map': map_name,
                            'PickRate': pick_rate,
                            'AttackerWinRate': att_win_rate,
                            'DefenderWinRate': def_win_rate,
                            'ScrapedDate': datetime.now().strftime('%Y-%m-%d')
                        })
                        
                except Exception as e:
                    logger.warning(f"Error processing map meta: {e}")
                    continue
        
        # Save map meta data
        map_df = pd.DataFrame(map_meta_data)
        map_df.to_csv(f"{self.data_folder}/map_meta.csv", index=False)
        logger.info(f"Scraped meta data for {len(map_meta_data)} maps")
        
        return map_df
    
    def get_agent_role(self, agent_name):
        """Get agent role based on name"""
        duelist_agents = ['Jett', 'Reyna', 'Phoenix', 'Raze', 'Yoru', 'Neon']
        initiator_agents = ['Sova', 'Breach', 'Skye', 'KAY/O', 'Fade', 'Gekko']
        controller_agents = ['Brimstone', 'Omen', 'Viper', 'Astra', 'Harbor']
        sentinel_agents = ['Sage', 'Cypher', 'Killjoy', 'Chamber', 'Deadlock']
        
        if agent_name in duelist_agents:
            return 'Duelist'
        elif agent_name in initiator_agents:
            return 'Initiator'
        elif agent_name in controller_agents:
            return 'Controller'
        elif agent_name in sentinel_agents:
            return 'Sentinel'
        else:
            return 'Unknown'
    
    def extract_percentage(self, text):
        """Extract percentage from text"""
        try:
            # Remove % symbol and convert to float
            return float(text.replace('%', '').strip())
        except (ValueError, AttributeError):
            return 0.0
    
    def extract_number(self, text):
        """Extract number from text"""
        try:
            # Extract digits and convert to int
            numbers = re.findall(r'\d+', text)
            return int(numbers[0]) if numbers else 0
        except (ValueError, IndexError):
            return 0
    
    def run_full_scrape(self):
        """Run complete data scraping process"""
        logger.info("Starting full VLR.gg data scraping process...")
        
        try:
            # 1. Scrape events
            events_df = self.get_event_list()
            
            # 2. Scrape teams
            teams_df = self.scrape_team_stats()
            
            # 3. Scrape players
            players_df = self.scrape_player_stats()
            
            # 4. Scrape matches
            matches_df = self.scrape_match_data()
            
            # 5. Scrape meta trends
            agent_df, map_df = self.scrape_meta_trends()
            
            # Create summary report
            self.create_scraping_summary(events_df, teams_df, players_df, matches_df, agent_df, map_df)
            
            logger.info("Full scraping process completed successfully!")
            
        except Exception as e:
            logger.error(f"Error in full scraping process: {e}")
            raise
    
    def create_scraping_summary(self, events_df, teams_df, players_df, matches_df, agent_df, map_df):
        """Create summary report of scraped data"""
        summary = {
            'ScrapingDate': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'EventsScraped': len(events_df),
            'TeamsScraped': len(teams_df),
            'PlayersScraped': len(players_df),
            'MatchesScraped': len(matches_df),
            'AgentsTracked': len(agent_df),
            'MapsTracked': len(map_df),
            'DataFiles': [
                'events.csv',
                'teams.csv', 
                'players.csv',
                'matches.csv',
                'agent_meta.csv',
                'map_meta.csv'
            ]
        }
        
        # Save summary as JSON
        with open(f"{self.data_folder}/scraping_summary.json", 'w') as f:
            json.dump(summary, f, indent=2)
        
        logger.info(f"Scraping summary saved: {summary}")

def main():
    """Main function to run the scraper"""
    scraper = VLRScraper()
    scraper.run_full_scrape()

if __name__ == "__main__":
    main()
