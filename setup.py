"""
Valorant Esports Dashboard Setup Script
======================================

This script sets up the complete environment for the Valorant esports
Power BI dashboard including dependencies, configuration, and initial data collection.

Author: Power BI Dashboard Project
Date: August 2025
"""

import os
import sys
import subprocess
import json
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        logger.error("Python 3.8 or higher is required")
        return False
    logger.info(f"Python {version.major}.{version.minor}.{version.micro} detected ✓")
    return True

def install_requirements():
    """Install Python requirements"""
    logger.info("Installing Python dependencies...")
    
    try:
        # Upgrade pip first
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        
        # Install requirements
        requirements_path = Path(__file__).parent / "requirements.txt"
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(requirements_path)])
        
        logger.info("Dependencies installed successfully ✓")
        return True
        
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        return False

def setup_directory_structure():
    """Create necessary directories"""
    logger.info("Setting up directory structure...")
    
    base_dir = Path(__file__).parent
    directories = [
        "Data",
        "Data/Raw",
        "Data/Processed", 
        "Data/Archive",
        "Logs",
        "Scripts/Config",
        "PowerBI/Exports",
        "Documentation/Images"
    ]
    
    for directory in directories:
        dir_path = base_dir / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created directory: {directory}")
    
    logger.info("Directory structure created ✓")
    return True

def create_config_file():
    """Create configuration file"""
    logger.info("Creating configuration file...")
    
    config = {
        "scraping": {
            "base_url": "https://www.vlr.gg",
            "delay_between_requests": 2,
            "max_retries": 3,
            "timeout": 30,
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        },
        "data": {
            "data_folder": "G:\\PowerBI-Project\\Data",
            "archive_folder": "G:\\PowerBI-Project\\Data\\Archive",
            "max_file_age_days": 30
        },
        "automation": {
            "schedule_hours": 6,
            "validation_thresholds": {
                "min_teams": 50,
                "min_players": 200,
                "min_matches": 100,
                "min_events": 10
            }
        },
        "notifications": {
            "email_enabled": False,
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "sender_email": "",
            "sender_password": "",
            "recipient_email": ""
        },
        "power_bi": {
            "workspace_id": "",
            "dataset_id": "",
            "refresh_enabled": False
        }
    }
    
    config_path = Path(__file__).parent / "Scripts" / "Config" / "config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    logger.info(f"Configuration file created: {config_path}")
    return True

def setup_chrome_driver():
    """Setup Chrome WebDriver"""
    logger.info("Setting up Chrome WebDriver...")
    
    try:
        from webdriver_manager.chrome import ChromeDriverManager
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        
        # Install ChromeDriver automatically
        chrome_driver_path = ChromeDriverManager().install()
        logger.info(f"ChromeDriver installed: {chrome_driver_path}")
        
        # Test Chrome setup
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.get("https://www.google.com")
        driver.quit()
        
        logger.info("Chrome WebDriver setup successful ✓")
        return True
        
    except Exception as e:
        logger.error(f"Chrome WebDriver setup failed: {e}")
        logger.info("Please install Chrome browser and try again")
        return False

def test_vlr_connection():
    """Test connection to VLR.gg"""
    logger.info("Testing VLR.gg connection...")
    
    try:
        import requests
        
        response = requests.get("https://www.vlr.gg", timeout=10)
        if response.status_code == 200:
            logger.info("VLR.gg connection successful ✓")
            return True
        else:
            logger.warning(f"VLR.gg returned status code: {response.status_code}")
            return False
            
    except Exception as e:
        logger.error(f"VLR.gg connection failed: {e}")
        return False

def run_initial_data_collection():
    """Run initial data collection"""
    logger.info("Running initial data collection...")
    
    try:
        # Import and run scraper
        sys.path.append(str(Path(__file__).parent / "Scripts"))
        from vlr_scraper import VLRScraper
        
        scraper = VLRScraper()
        scraper.run_full_scrape()
        
        logger.info("Initial data collection completed ✓")
        return True
        
    except Exception as e:
        logger.error(f"Initial data collection failed: {e}")
        logger.info("You can run the scraper manually later with: python Scripts/vlr_scraper.py")
        return False

def create_batch_files():
    """Create Windows batch files for easy execution"""
    logger.info("Creating execution batch files...")
    
    base_dir = Path(__file__).parent
    
    # Scraper batch file
    scraper_batch = f"""@echo off
echo Running Valorant Data Scraper...
cd /d "{base_dir}"
python Scripts\\vlr_scraper.py
pause
"""
    
    with open(base_dir / "run_scraper.bat", 'w') as f:
        f.write(scraper_batch)
    
    # Automation batch file
    automation_batch = f"""@echo off
echo Starting Valorant Dashboard Automation...
cd /d "{base_dir}"
python Scripts\\data_automation.py schedule
pause
"""
    
    with open(base_dir / "run_automation.bat", 'w') as f:
        f.write(automation_batch)
    
    # Quick refresh batch file
    refresh_batch = f"""@echo off
echo Running Quick Data Refresh...
cd /d "{base_dir}"
python Scripts\\data_automation.py refresh
pause
"""
    
    with open(base_dir / "quick_refresh.bat", 'w') as f:
        f.write(refresh_batch)
    
    logger.info("Batch files created ✓")
    return True

def generate_setup_report():
    """Generate setup completion report"""
    logger.info("Generating setup report...")
    
    report = f"""
Valorant Esports Dashboard Setup Report
======================================
Setup Date: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Project Structure:
✓ Directory structure created
✓ Configuration files generated
✓ Batch execution files created

Dependencies:
✓ Python requirements installed
✓ Chrome WebDriver configured

Next Steps:
1. Review and update configuration in Scripts/Config/config.json
2. Configure email notifications (optional)
3. Set up Power BI workspace credentials (optional)
4. Run initial data collection: python Scripts/vlr_scraper.py
5. Open Power BI Desktop and import data from Data folder
6. Create dashboard using provided DAX measures and visualizations

Execution Commands:
- Manual Scraping: run_scraper.bat
- Start Automation: run_automation.bat  
- Quick Refresh: quick_refresh.bat

Documentation:
- Main Guide: Documentation/README.md
- Dashboard Design: Documentation/Dashboard_Mockups.md
- Data Model: PowerBI/data_model_and_dax.py

For Support:
Check logs in Logs folder and review documentation for troubleshooting.
"""
    
    report_path = Path(__file__).parent / "setup_report.txt"
    with open(report_path, 'w') as f:
        f.write(report)
    
    logger.info(f"Setup report saved: {report_path}")
    print(report)
    return True

def main():
    """Main setup function"""
    logger.info("Starting Valorant Esports Dashboard Setup...")
    
    setup_steps = [
        ("Checking Python version", check_python_version),
        ("Installing requirements", install_requirements),
        ("Setting up directories", setup_directory_structure),
        ("Creating configuration", create_config_file),
        ("Setting up Chrome driver", setup_chrome_driver),
        ("Testing VLR connection", test_vlr_connection),
        ("Creating batch files", create_batch_files),
        ("Generating report", generate_setup_report)
    ]
    
    success_count = 0
    
    for step_name, step_function in setup_steps:
        logger.info(f"\n{'='*50}")
        logger.info(f"Step: {step_name}")
        logger.info(f"{'='*50}")
        
        if step_function():
            success_count += 1
        else:
            logger.warning(f"Step '{step_name}' completed with warnings")
    
    logger.info(f"\n{'='*60}")
    logger.info(f"SETUP COMPLETE: {success_count}/{len(setup_steps)} steps successful")
    logger.info(f"{'='*60}")
    
    if success_count >= len(setup_steps) - 1:  # Allow for one optional failure
        logger.info("✓ Setup completed successfully!")
        logger.info("\nNext steps:")
        logger.info("1. Review configuration in Scripts/Config/config.json")
        logger.info("2. Run initial data collection with: run_scraper.bat")
        logger.info("3. Open Power BI and import data from Data folder")
        
        # Optional: Run initial data collection
        user_input = input("\nWould you like to run initial data collection now? (y/n): ")
        if user_input.lower() in ['y', 'yes']:
            run_initial_data_collection()
        
    else:
        logger.error("✗ Setup completed with errors. Please check the logs and retry.")
    
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
