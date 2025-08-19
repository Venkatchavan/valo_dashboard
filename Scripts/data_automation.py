"""
Data Automation and Refresh Script for Valorant Power BI Dashboard
================================================================

This script automates the data collection and refresh process for the Power BI dashboard.
It includes error handling, scheduling capabilities, and data validation.

Author: Power BI Dashboard Project
Date: August 2025
"""

import schedule
import time
import logging
import pandas as pd
import json
from datetime import datetime, timedelta
import os
import sys
import smtplib
import email
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import subprocess
from vlr_scraper import VLRScraper

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('G:\\PowerBI-Project\\Data\\automation.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class DataAutomation:
    def __init__(self, data_folder="G:\\PowerBI-Project\\Data"):
        """Initialize data automation system"""
        self.data_folder = data_folder
        self.scraper = VLRScraper(data_folder)
        self.last_successful_run = None
        self.error_count = 0
        self.max_errors = 5
        
        # Email configuration for alerts (configure as needed)
        self.email_config = {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'sender_email': 'your_email@gmail.com',
            'sender_password': 'your_app_password',  # Use app password for Gmail
            'recipient_email': 'admin@yourcompany.com'
        }
        
        # Data validation thresholds
        self.validation_thresholds = {
            'min_teams': 50,
            'min_players': 200,
            'min_matches': 100,
            'min_events': 10
        }
        
    def run_data_refresh(self):
        """Run complete data refresh process with error handling"""
        logger.info("Starting scheduled data refresh...")
        
        try:
            # Check if previous run was recent
            if self.should_skip_run():
                logger.info("Skipping run - recent successful refresh detected")
                return
            
            # Run the scraper
            self.scraper.run_full_scrape()
            
            # Validate scraped data
            if self.validate_scraped_data():
                # Process and clean data
                self.process_data()
                
                # Update Power BI dataset (if configured)
                self.refresh_powerbi_dataset()
                
                # Update tracking
                self.last_successful_run = datetime.now()
                self.error_count = 0
                
                logger.info("Data refresh completed successfully!")
                
            else:
                raise Exception("Data validation failed")
                
        except Exception as e:
            self.error_count += 1
            logger.error(f"Data refresh failed: {e}")
            
            # Send alert if error threshold reached
            if self.error_count >= self.max_errors:
                self.send_alert(f"Data refresh has failed {self.error_count} times. Last error: {e}")
                
            raise
    
    def should_skip_run(self):
        """Check if we should skip this run based on recent activity"""
        if not self.last_successful_run:
            return False
            
        # Skip if last successful run was less than 6 hours ago
        time_since_last = datetime.now() - self.last_successful_run
        return time_since_last < timedelta(hours=6)
    
    def validate_scraped_data(self):
        """Validate that scraped data meets quality thresholds"""
        logger.info("Validating scraped data...")
        
        try:
            # Load data files
            data_files = {
                'teams': f"{self.data_folder}/teams.csv",
                'players': f"{self.data_folder}/players.csv", 
                'matches': f"{self.data_folder}/matches.csv",
                'events': f"{self.data_folder}/events.csv"
            }
            
            validation_results = {}
            
            for data_type, file_path in data_files.items():
                if os.path.exists(file_path):
                    df = pd.read_csv(file_path)
                    count = len(df)
                    
                    # Check against thresholds
                    threshold_key = f"min_{data_type}"
                    min_threshold = self.validation_thresholds.get(threshold_key, 0)
                    
                    validation_results[data_type] = {
                        'count': count,
                        'threshold': min_threshold,
                        'passed': count >= min_threshold
                    }
                    
                    if count < min_threshold:
                        logger.warning(f"{data_type} validation failed: {count} < {min_threshold}")
                else:
                    validation_results[data_type] = {
                        'count': 0,
                        'threshold': self.validation_thresholds.get(f"min_{data_type}", 0),
                        'passed': False
                    }
                    logger.warning(f"Data file missing: {file_path}")
            
            # Overall validation
            all_passed = all(result['passed'] for result in validation_results.values())
            
            # Save validation report
            validation_report = {
                'timestamp': datetime.now().isoformat(),
                'overall_passed': all_passed,
                'results': validation_results
            }
            
            with open(f"{self.data_folder}/validation_report.json", 'w') as f:
                json.dump(validation_report, f, indent=2)
            
            logger.info(f"Data validation {'passed' if all_passed else 'failed'}")
            return all_passed
            
        except Exception as e:
            logger.error(f"Error during data validation: {e}")
            return False
    
    def process_data(self):
        """Process and clean scraped data for Power BI consumption"""
        logger.info("Processing and cleaning data...")
        
        try:
            # Process teams data
            self.process_teams_data()
            
            # Process players data
            self.process_players_data()
            
            # Process matches data
            self.process_matches_data()
            
            # Create derived datasets
            self.create_derived_datasets()
            
            logger.info("Data processing completed")
            
        except Exception as e:
            logger.error(f"Error during data processing: {e}")
            raise
    
    def process_teams_data(self):
        """Process and enhance teams data"""
        teams_file = f"{self.data_folder}/teams.csv"
        
        if os.path.exists(teams_file):
            df = pd.read_csv(teams_file)
            
            # Data cleaning
            df['TeamName'] = df['TeamName'].str.strip()
            df['Region'] = df['Region'].fillna('Unknown')
            
            # Add calculated fields
            df['WinRate'] = df.apply(lambda row: 
                round(row['Wins'] / (row['Wins'] + row['Losses']) * 100, 2) 
                if (row['Wins'] + row['Losses']) > 0 else 0, axis=1)
            
            # Add data freshness
            df['LastUpdated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save processed data
            df.to_csv(f"{self.data_folder}/teams_processed.csv", index=False)
    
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
            
            # Add data freshness
            df['LastUpdated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save processed data
            df.to_csv(f"{self.data_folder}/players_processed.csv", index=False)
    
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
            df['TotalMaps'] = df['Team1Score'] + df['Team2Score']
            df['IsUpset'] = False  # Can be enhanced with ranking data
            
            # Add time-based groupings
            df['Year'] = df['MatchDate'].dt.year
            df['Month'] = df['MatchDate'].dt.month
            df['Quarter'] = df['MatchDate'].dt.quarter
            
            # Add data freshness
            df['LastUpdated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save processed data
            df.to_csv(f"{self.data_folder}/matches_processed.csv", index=False)
    
    def create_derived_datasets(self):
        """Create derived datasets for specific analyses"""
        logger.info("Creating derived datasets...")
        
        try:
            # Regional performance summary
            self.create_regional_summary()
            
            # Event performance summary
            self.create_event_summary()
            
            # Meta trends summary
            self.create_meta_summary()
            
        except Exception as e:
            logger.error(f"Error creating derived datasets: {e}")
    
    def create_regional_summary(self):
        """Create regional performance summary"""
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
    
    def create_event_summary(self):
        """Create event performance summary"""
        matches_file = f"{self.data_folder}/matches_processed.csv"
        
        if os.path.exists(matches_file):
            matches_df = pd.read_csv(matches_file)
            
            event_summary = matches_df.groupby(['EventType', 'EventName']).agg({
                'MatchID': 'count',
                'TotalMaps': 'sum',
                'Team1Score': 'sum',
                'Team2Score': 'sum'
            }).round(2)
            
            event_summary.columns = [
                'TotalMatches', 'TotalMaps', 'Team1TotalScore', 'Team2TotalScore'
            ]
            
            event_summary.to_csv(f"{self.data_folder}/event_summary.csv")
    
    def create_meta_summary(self):
        """Create meta trends summary"""
        agent_file = f"{self.data_folder}/agent_meta.csv"
        map_file = f"{self.data_folder}/map_meta.csv"
        
        # Process agent meta
        if os.path.exists(agent_file):
            agent_df = pd.read_csv(agent_file)
            
            role_summary = agent_df.groupby('Role').agg({
                'PickRate': 'mean',
                'WinRate': 'mean',
                'Matches': 'sum'
            }).round(2)
            
            role_summary.to_csv(f"{self.data_folder}/role_summary.csv")
        
        # Process map meta
        if os.path.exists(map_file):
            map_df = pd.read_csv(map_file)
            
            # Add attacker/defender balance
            map_df['SideBalance'] = abs(map_df['AttackerWinRate'] - map_df['DefenderWinRate'])
            map_df['FavoredSide'] = map_df.apply(
                lambda row: 'Attacker' if row['AttackerWinRate'] > row['DefenderWinRate'] else 'Defender',
                axis=1
            )
            
            map_df.to_csv(f"{self.data_folder}/map_meta_enhanced.csv", index=False)
    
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
    
    def refresh_powerbi_dataset(self):
        """Refresh Power BI dataset using Power BI REST API or Power BI CLI"""
        logger.info("Refreshing Power BI dataset...")
        
        try:
            # Method 1: Using Power BI CLI (requires installation and authentication)
            # subprocess.run(['pbi', 'dataset', 'refresh', '-w', 'workspace_id', '-d', 'dataset_id'], check=True)
            
            # Method 2: Direct file update (Power BI will auto-refresh if watching folder)
            # This is a simpler approach for file-based data sources
            
            # Create a timestamp file to trigger refresh
            with open(f"{self.data_folder}/last_refresh.txt", 'w') as f:
                f.write(datetime.now().isoformat())
            
            logger.info("Power BI refresh trigger updated")
            
        except Exception as e:
            logger.warning(f"Power BI dataset refresh failed: {e}")
            # Don't raise - this is not critical for data collection
    
    def send_alert(self, message):
        """Send email alert for critical errors"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['sender_email']
            msg['To'] = self.email_config['recipient_email']
            msg['Subject'] = "Valorant Dashboard - Data Refresh Alert"
            
            body = f"""
            Alert: Valorant Dashboard Data Refresh Issue
            
            Message: {message}
            Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            Please check the automation logs for more details.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['sender_email'], self.email_config['sender_password'])
            
            text = msg.as_string()
            server.sendmail(self.email_config['sender_email'], self.email_config['recipient_email'], text)
            server.quit()
            
            logger.info("Alert email sent successfully")
            
        except Exception as e:
            logger.error(f"Failed to send alert email: {e}")
    
    def setup_schedule(self):
        """Setup automated scheduling"""
        logger.info("Setting up data refresh schedule...")
        
        # Schedule data refresh every 6 hours
        schedule.every(6).hours.do(self.run_data_refresh)
        
        # Schedule daily validation at 2 AM
        schedule.every().day.at("02:00").do(self.run_data_refresh)
        
        # Schedule weekly full refresh on Sundays at 1 AM
        schedule.every().sunday.at("01:00").do(self.run_full_refresh)
        
        logger.info("Schedule configured: Every 6 hours, Daily at 2 AM, Weekly on Sundays at 1 AM")
    
    def run_full_refresh(self):
        """Run full data refresh including historical data"""
        logger.info("Starting full data refresh...")
        
        try:
            # Clear existing data
            self.clear_old_data()
            
            # Run complete scraping
            self.run_data_refresh()
            
            logger.info("Full data refresh completed")
            
        except Exception as e:
            logger.error(f"Full data refresh failed: {e}")
            self.send_alert(f"Full data refresh failed: {e}")
    
    def clear_old_data(self):
        """Clear old data files before full refresh"""
        data_files = [
            'teams.csv', 'players.csv', 'matches.csv', 'events.csv',
            'agent_meta.csv', 'map_meta.csv', 'teams_processed.csv',
            'players_processed.csv', 'matches_processed.csv'
        ]
        
        for file_name in data_files:
            file_path = f"{self.data_folder}/{file_name}"
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    logger.info(f"Removed old data file: {file_name}")
                except Exception as e:
                    logger.warning(f"Failed to remove {file_name}: {e}")
    
    def run_scheduler(self):
        """Run the scheduler continuously"""
        logger.info("Starting data automation scheduler...")
        
        # Setup schedule
        self.setup_schedule()
        
        # Run initial data refresh
        try:
            self.run_data_refresh()
        except Exception as e:
            logger.error(f"Initial data refresh failed: {e}")
        
        # Keep scheduler running
        while True:
            try:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            except KeyboardInterrupt:
                logger.info("Scheduler stopped by user")
                break
            except Exception as e:
                logger.error(f"Scheduler error: {e}")
                time.sleep(300)  # Wait 5 minutes before retrying

def main():
    """Main function to run data automation"""
    automation = DataAutomation()
    
    # Check command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == 'refresh':
            automation.run_data_refresh()
        elif sys.argv[1] == 'validate':
            automation.validate_scraped_data()
        elif sys.argv[1] == 'schedule':
            automation.run_scheduler()
        else:
            print("Usage: python data_automation.py [refresh|validate|schedule]")
    else:
        # Default: run single refresh
        automation.run_data_refresh()

if __name__ == "__main__":
    main()
