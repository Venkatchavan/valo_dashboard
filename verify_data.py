"""
Data Verification Script for Valorant Esports Dashboard
Checks data quality and provides summary statistics
"""

import pandas as pd
import json
from pathlib import Path

def verify_data():
    """Verify all data files and provide quality summary"""
    
    data_dir = Path("data")
    print("🔍 Valorant Esports Dashboard - Data Verification")
    print("=" * 50)
    
    # Check raw data files
    raw_files = {
        'teams.csv': 'Teams Data',
        'players.csv': 'Players Data', 
        'matches.csv': 'Matches Data',
        'events.csv': 'Events Data',
        'agent_meta.csv': 'Agent Metadata',
        'map_meta.csv': 'Map Metadata'
    }
    
    print("\n📊 Raw Data Files:")
    for file, desc in raw_files.items():
        filepath = data_dir / file
        if filepath.exists():
            df = pd.read_csv(filepath)
            print(f"✅ {desc}: {len(df)} records")
        else:
            print(f"❌ {desc}: File not found")
    
    # Check processed data files
    processed_files = {
        'teams_processed.csv': 'Processed Teams',
        'players_processed.csv': 'Processed Players',
        'matches_processed.csv': 'Processed Matches',
        'regional_summary.csv': 'Regional Summary',
        'event_summary.csv': 'Event Summary',
        'role_summary.csv': 'Role Summary'
    }
    
    print("\n🔧 Processed Data Files:")
    for file, desc in processed_files.items():
        filepath = data_dir / file
        if filepath.exists():
            df = pd.read_csv(filepath)
            print(f"✅ {desc}: {len(df)} records")
        else:
            print(f"❌ {desc}: File not found")
    
    # Data quality checks
    print("\n📈 Data Quality Summary:")
    
    # Teams analysis
    teams_df = pd.read_csv(data_dir / 'teams_processed.csv')
    print(f"🏆 Teams by Region:")
    region_counts = teams_df['Region'].value_counts()
    for region, count in region_counts.items():
        print(f"   {region}: {count} teams")
    
    # Players analysis
    players_df = pd.read_csv(data_dir / 'players_processed.csv')
    print(f"\n👥 Players by Role:")
    role_counts = players_df['Role'].value_counts()
    for role, count in role_counts.items():
        print(f"   {role}: {count} players")
    
    # Performance tiers
    print(f"\n⭐ Team Performance Tiers:")
    tier_counts = teams_df['PerformanceTier'].value_counts()
    for tier, count in tier_counts.items():
        print(f"   {tier}: {count} teams")
    
    # Matches analysis
    matches_df = pd.read_csv(data_dir / 'matches_processed.csv')
    print(f"\n🎮 Match Statistics:")
    print(f"   Total Matches: {len(matches_df)}")
    print(f"   Close Matches: {len(matches_df[matches_df['IsCloseMatch'] == True])}")
    print(f"   Average Score Difference: {matches_df['ScoreDifference'].mean():.1f}")
    
    # Events analysis
    events_df = pd.read_csv(data_dir / 'events.csv')
    print(f"\n🏆 Tournament Events:")
    for _, event in events_df.iterrows():
        print(f"   {event['EventName']} ({event['EventType']})")
    
    print("\n" + "=" * 50)
    print("✅ Data verification complete! Ready for Power BI import.")
    print("\n📋 Next Steps:")
    print("1. Open Power BI Desktop")
    print("2. Import CSV files from data/ folder")
    print("3. Follow the dashboard template guide")
    print("4. Enjoy exploring Valorant esports data! 🎮")

if __name__ == "__main__":
    verify_data()
