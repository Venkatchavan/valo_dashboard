"""
Quick test script to check VLR.gg current structure
"""
import requests
from bs4 import BeautifulSoup
import json

def test_vlr_structure():
    """Test current VLR.gg page structures"""
    
    # Test rankings page
    print("Testing VLR.gg Rankings Page...")
    response = requests.get("https://www.vlr.gg/rankings")
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for ranking items
        ranking_elements = soup.find_all('a', href=True)
        team_links = [a for a in ranking_elements if '/team/' in a.get('href', '')]
        
        print(f"Found {len(team_links)} team links")
        if team_links:
            for i, link in enumerate(team_links[:5]):
                print(f"Team {i+1}: {link.get_text(strip=True)} - {link.get('href')}")
    
    # Test matches page
    print("\nTesting VLR.gg Matches Page...")
    response = requests.get("https://www.vlr.gg/matches")
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for match items
        match_links = soup.find_all('a', href=True)
        match_items = [a for a in match_links if '/match/' in a.get('href', '') or 'vs' in a.get_text().lower()]
        
        print(f"Found {len(match_items)} potential match items")
        if match_items:
            for i, match in enumerate(match_items[:5]):
                print(f"Match {i+1}: {match.get_text(strip=True)[:100]} - {match.get('href')}")
    
    # Test events page
    print("\nTesting VLR.gg Events Page...")
    response = requests.get("https://www.vlr.gg/events")
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for event items
        event_links = soup.find_all('a', href=True)
        event_items = [a for a in event_links if '/event/' in a.get('href', '')]
        
        print(f"Found {len(event_items)} event items")
        if event_items:
            for i, event in enumerate(event_items[:5]):
                print(f"Event {i+1}: {event.get_text(strip=True)} - {event.get('href')}")

if __name__ == "__main__":
    test_vlr_structure()
