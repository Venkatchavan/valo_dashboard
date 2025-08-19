"""
Process Sample Data Script
=========================

This script processes the sample data without running the scraper,
preparing it for Power BI consumption.
"""

import pandas as pd
import logging
from datetime import datetime
import os

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self, data_folder="G:\\PowerBI-Project\\Data"):
        self.data_folder = data_folder
    
    def process_teams_data(self):
        """Process and enhance teams data"""
        teams_file = f"{self.data_folder}/teams.csv"
        
        if os.path.exists(teams_file):
            df = pd.read_csv(teams_file)
            
            # Data cleaning
            df['TeamName'] = df['TeamName'].str.strip()
            df['Region'] = df['Region'].fillna('Unknown')
            
            # Add performance tiers
            df['PerformanceTier'] = df['WinRate'].apply(self.classify_team_tier)
            
            # Add data freshness
            df['LastUpdated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save processed data
            df.to_csv(f"{self.data_folder}/teams_processed.csv", index=False)
            logger.info(f"Processed {len(df)} teams")
            return df
    
    def classify_team_tier(self, win_rate):
        """Classify team performance tier"""
        if win_rate >= 70:
            return 'Elite'
        elif win_rate >= 55:
            return 'Strong'
        elif win_rate >= 45:
            return 'Competitive'
        elif win_rate >= 30:
            return 'Developing'
        else:
            return 'Struggling'
    
    def process_players_data(self):
        """Process and enhance players data"""
        players_file = f"{self.data_folder}/players.csv"
        
        if os.path.exists(players_file):
            df = pd.read_csv(players_file)
            
            # Data cleaning
            df['PlayerName'] = df['PlayerName'].str.strip()
            df['TeamName'] = df['TeamName'].str.strip()
            
            # Handle missing values
            numeric_columns = ['ACS', 'KDA', 'KAST', 'ADR', 'HSP']
            for col in numeric_columns:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
            # Add performance tiers
            df['PerformanceTier'] = df['ACS'].apply(self.classify_performance_tier)
            
            # Add clutch success rate
            if 'ClutchesWon' in df.columns and 'ClutchesPlayed' in df.columns:
                df['ClutchSuccessRate'] = (df['ClutchesWon'] / df['ClutchesPlayed'] * 100).round(2)
                df['ClutchSuccessRate'] = df['ClutchSuccessRate'].fillna(0)
            
            # Add data freshness
            df['LastUpdated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save processed data
            df.to_csv(f"{self.data_folder}/players_processed.csv", index=False)
            logger.info(f"Processed {len(df)} players")
            return df
    
    def classify_performance_tier(self, acs_score):
        """Classify player performance tier based on ACS"""
        if acs_score >= 250:
            return 'Elite'
        elif acs_score >= 200:
            return 'Professional'
        elif acs_score >= 150:
            return 'Competitive'
        elif acs_score >= 100:
            return 'Developing'
        else:
            return 'Amateur'
    
    def process_matches_data(self):
        """Process and enhance matches data"""
        matches_file = f"{self.data_folder}/matches.csv"
        
        if os.path.exists(matches_file):
            df = pd.read_csv(matches_file)
            
            # Data cleaning
            df['Team1'] = df['Team1'].str.strip()
            df['Team2'] = df['Team2'].str.strip()
            df['Winner'] = df['Winner'].str.strip()
            
            # Parse and standardize dates
            df['MatchDate'] = pd.to_datetime(df['MatchDate'], errors='coerce')
            
            # Add derived fields
            df['ScoreDifference'] = abs(df['Team1Score'] - df['Team2Score'])
            df['IsCloseMatch'] = df['ScoreDifference'] <= 1
            
            # Add time-based groupings
            df['Year'] = df['MatchDate'].dt.year
            df['Month'] = df['MatchDate'].dt.month
            df['Quarter'] = df['MatchDate'].dt.quarter
            
            # Add match competitiveness
            df['MatchType'] = df['ScoreDifference'].apply(lambda x: 
                'Very Close' if x <= 1 else 'Close' if x == 2 else 'Decisive')
            
            # Add data freshness
            df['LastUpdated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save processed data
            df.to_csv(f"{self.data_folder}/matches_processed.csv", index=False)
            logger.info(f"Processed {len(df)} matches")
            return df
    
    def create_derived_datasets(self):
        """Create derived datasets for analysis"""
        
        # Regional summary
        teams_file = f"{self.data_folder}/teams_processed.csv"
        if os.path.exists(teams_file):
            teams_df = pd.read_csv(teams_file)
            
            regional_summary = teams_df.groupby('Region').agg({
                'TeamName': 'count',
                'Wins': 'sum',
                'Losses': 'sum',
                'WinRate': 'mean',
                'MapsWon': 'sum',
                'MapsLost': 'sum'
            }).round(2)
            
            regional_summary.columns = [
                'TotalTeams', 'TotalWins', 'TotalLosses', 
                'AvgWinRate', 'TotalMapsWon', 'TotalMapsLost'
            ]
            
            regional_summary['RegionalMapWinRate'] = (
                regional_summary['TotalMapsWon'] / 
                (regional_summary['TotalMapsWon'] + regional_summary['TotalMapsLost']) * 100
            ).round(2)
            
            regional_summary.to_csv(f"{self.data_folder}/regional_summary.csv")
            logger.info("Created regional summary")
        
        # Event summary
        matches_file = f"{self.data_folder}/matches_processed.csv"
        if os.path.exists(matches_file):
            matches_df = pd.read_csv(matches_file)
            
            event_summary = matches_df.groupby(['EventType', 'EventName']).agg({
                'MatchID': 'count',
                'TotalMaps': 'sum',
                'ScoreDifference': 'mean',
                'IsCloseMatch': 'sum'
            }).round(2)
            
            event_summary.columns = [
                'TotalMatches', 'TotalMaps', 'AvgScoreDiff', 'CloseMatches'
            ]
            
            event_summary['CloseMatchPercentage'] = (
                event_summary['CloseMatches'] / event_summary['TotalMatches'] * 100
            ).round(2)
            
            event_summary.to_csv(f"{self.data_folder}/event_summary.csv")
            logger.info("Created event summary")
        
        # Role summary from agent meta
        agent_file = f"{self.data_folder}/agent_meta.csv"
        if os.path.exists(agent_file):
            agent_df = pd.read_csv(agent_file)
            
            role_summary = agent_df.groupby('Role').agg({
                'PickRate': 'mean',
                'WinRate': 'mean',
                'Matches': 'sum',
                'Agent': 'count'
            }).round(2)
            
            role_summary.columns = ['AvgPickRate', 'AvgWinRate', 'TotalMatches', 'AgentCount']
            role_summary.to_csv(f"{self.data_folder}/role_summary.csv")
            logger.info("Created role summary")
    
    def process_all_data(self):
        """Process all data files"""
        logger.info("Starting data processing...")
        
        # Process core data
        teams_df = self.process_teams_data()
        players_df = self.process_players_data()
        matches_df = self.process_matches_data()
        
        # Create derived datasets
        self.create_derived_datasets()
        
        # Create processing summary
        summary = {
            'ProcessingDate': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'TeamsProcessed': len(teams_df) if teams_df is not None else 0,
            'PlayersProcessed': len(players_df) if players_df is not None else 0,
            'MatchesProcessed': len(matches_df) if matches_df is not None else 0,
            'ProcessedFiles': [
                'teams_processed.csv',
                'players_processed.csv',
                'matches_processed.csv',
                'regional_summary.csv',
                'event_summary.csv',
                'role_summary.csv'
            ]
        }
        
        logger.info("Data processing completed successfully!")
        logger.info(f"Summary: {summary}")
        
        return summary

def main():
    """Main processing function"""
    processor = DataProcessor()
    processor.process_all_data()

if __name__ == "__main__":
    main()
