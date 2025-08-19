# Valorant Esports Power BI Dashboard - Comprehensive Guide

## Table of Contents
1. [Project Overview](#project-overview)
2. [Data Collection Strategy](#data-collection-strategy)
3. [Data Model Design](#data-model-design)
4. [Dashboard Pages & Visualizations](#dashboard-pages--visualizations)
5. [Setup Instructions](#setup-instructions)
6. [Automation & Maintenance](#automation--maintenance)
7. [Technical Implementation](#technical-implementation)
8. [Troubleshooting](#troubleshooting)

## Project Overview

This comprehensive Power BI dashboard provides deep analysis and comparison of Valorant esports across PAC, EMEA, NA, and CN regions. It enables analysis of team/player performance, meta trends, and statistical comparisons for both historical and current data.

### Key Features
- **Regional Comparison**: Side-by-side analysis of all major regions
- **Meta Trends**: Agent and map pick/ban rates with time-based analysis
- **Performance Analytics**: Team and player deep-dive statistics
- **Event Analysis**: Tournament brackets and regional performance
- **Automated Data Refresh**: Scheduled scraping and data updates

## Data Collection Strategy

### 1. VLR.gg Scraping Approach

The scraping strategy targets multiple data sources:

#### Team Statistics
- **Source**: VLR.gg rankings and team pages
- **Data Points**: Win/loss records, map performance, head-to-head results
- **Frequency**: Every 6 hours
- **Storage**: `teams.csv`, `teams_processed.csv`

#### Player Statistics  
- **Source**: VLR.gg stats pages and player profiles
- **Data Points**: KDA, ACS, first blood %, clutch rates, agent usage
- **Frequency**: Daily
- **Storage**: `players.csv`, `players_processed.csv`

#### Meta Trends
- **Source**: VLR.gg agent and map statistics
- **Data Points**: Pick/ban rates, win rates, regional variations
- **Frequency**: Daily
- **Storage**: `agent_meta.csv`, `map_meta.csv`

#### Event Data
- **Source**: VLR.gg events and match pages
- **Data Points**: Match results, tournament brackets, event types
- **Frequency**: Real-time during events, weekly otherwise
- **Storage**: `events.csv`, `matches.csv`

### 2. Data Structure

```
Data/
├── Raw Data Files
│   ├── teams.csv              # Team basic statistics
│   ├── players.csv            # Player performance data
│   ├── matches.csv            # Match results and details
│   ├── events.csv             # Event information
│   ├── agent_meta.csv         # Agent pick/ban/win rates
│   └── map_meta.csv           # Map statistics
├── Processed Data Files
│   ├── teams_processed.csv    # Enhanced team data
│   ├── players_processed.csv  # Enhanced player data
│   ├── matches_processed.csv  # Enhanced match data
│   └── regional_summary.csv   # Regional aggregations
└── Derived Datasets
    ├── event_summary.csv      # Event performance summaries
    ├── role_summary.csv       # Agent role summaries
    └── map_meta_enhanced.csv  # Enhanced map analysis
```

## Data Model Design

### Star Schema Architecture

```
Fact Tables:
├── MatchFacts (Central fact table)
├── PlayerPerformanceFacts
├── AgentUsageFacts
└── MapPerformanceFacts

Dimension Tables:
├── DimTeams
├── DimPlayers  
├── DimEvents
├── DimAgents
├── DimMaps
├── DimRegions
└── DimTime
```

### Key Relationships

1. **MatchFacts** ↔ **DimTeams** (Many-to-One, multiple relationships)
2. **PlayerPerformanceFacts** ↔ **DimPlayers** (Many-to-One)
3. **AgentUsageFacts** ↔ **DimAgents** (Many-to-One)
4. **MapPerformanceFacts** ↔ **DimMaps** (Many-to-One)
5. **All Fact Tables** ↔ **DimTime** (Many-to-One)

### Data Types and Keys

```sql
-- Primary Keys
TeamID: Text (e.g., "SEN", "G2", "DRX")
PlayerID: Text (e.g., "TenZ", "Aspas", "Derke")
EventID: Text (e.g., "Champions2023", "Masters_Tokyo")
MatchID: Text (Unique identifier per match)

-- Measures Data Types
Win Rates: Percentage (0-100)
ACS/ADR: Decimal numbers
Pick Rates: Percentage (0-100)
Dates: DateTime format
```

## Dashboard Pages & Visualizations

### 1. Overview Page

**Purpose**: High-level regional performance and recent activity

**Visualizations**:
- **Regional Win Rates Card Grid**: 2x2 card layout showing win percentage for each region
- **Top Teams Table**: Sortable table with team name, region, win rate, recent form
- **Top Players by ACS**: Horizontal bar chart of top 10 players
- **Recent Results Ticker**: Scrolling table of latest match results
- **Event Calendar**: Timeline of upcoming/recent events

**Slicers**:
- Region (Multi-select: PAC, EMEA, NA, CN)
- Event Type (Stage 1, Stage 2, Masters, Champions)
- Time Period (Last 30 days, Last 90 days, YTD, All time)

### 2. Regional Comparison

**Purpose**: Side-by-side regional analysis

**Visualizations**:
- **Win Rate Comparison**: Clustered column chart by region and event type
- **Map Performance Matrix**: Heatmap showing regional win rates by map
- **Agent Meta by Region**: Stacked bar chart of agent pick rates
- **Regional Trends**: Line chart showing performance over time
- **Head-to-Head Records**: Matrix showing inter-regional match results

**Interactivity**:
- Region selector (compare 2-4 regions)
- Time period slider
- Event type filter
- Drill-through to team details

### 3. Meta Trends

**Purpose**: Agent and map meta analysis

**Visualizations**:
- **Agent Pick Rate Heatmap**: Agent x Region grid with pick rate color coding
- **Meta Evolution Timeline**: Line chart showing agent pick rates over time
- **Map Ban/Pick Analysis**: Waterfall chart showing pick/ban sequences
- **Role Distribution**: Pie chart of role representation in meta
- **Meta Shift Indicators**: Arrow indicators showing trend direction

**Advanced Features**:
- Meta comparison between events
- Regional meta differences highlighting
- Prediction models for upcoming meta shifts

### 4. Team/Player Deep Dive

**Purpose**: Detailed individual analysis

**Team Analysis**:
- **Performance Radar Chart**: Multi-dimensional team analysis
- **Map Win Rate Grid**: Team performance across all maps
- **Recent Form Tracker**: Win/loss streak visualization
- **Player Roster Table**: Team composition with individual stats

**Player Analysis**:
- **Player Comparison Matrix**: Side-by-side player statistics
- **Agent Proficiency Chart**: Player performance by agent
- **Clutch Performance Tracker**: Clutch success rates and situations
- **Performance Trends**: Individual player form over time

### 5. Event Analysis

**Purpose**: Tournament and event performance

**Visualizations**:
- **Tournament Bracket**: Interactive bracket display
- **Regional Representation**: Pie chart of teams by region
- **Event Timeline**: Gantt chart of event schedule
- **Performance by Stage**: Funnel chart showing team progression
- **Prize Pool Distribution**: Treemap of winnings by region/team

## Setup Instructions

### Prerequisites

1. **Software Requirements**:
   - Power BI Desktop (latest version)
   - Python 3.8+ with required libraries
   - Chrome/Chromium browser for web scraping

2. **Python Libraries Installation**:
```bash
pip install requests beautifulsoup4 pandas selenium schedule logging
pip install lxml html5lib openpyxl
```

3. **Chrome Driver Setup**:
   - Download ChromeDriver matching your Chrome version
   - Add to system PATH or place in project folder

### Step-by-Step Setup

#### 1. Data Collection Setup

1. **Clone/Download Project Files**:
```bash
# Extract to G:\PowerBI-Project\ (or modify paths in scripts)
```

2. **Configure Scraping Parameters**:
   - Edit `vlr_scraper.py` for any URL or data field changes
   - Set appropriate delays to avoid rate limiting
   - Configure data folder paths

3. **Run Initial Data Collection**:
```bash
python G:\PowerBI-Project\Scripts\vlr_scraper.py
```

4. **Verify Data Files**:
   - Check `G:\PowerBI-Project\Data\` folder for CSV files
   - Review `scraping_summary.json` for collection status

#### 2. Power BI Model Creation

1. **Create New Power BI File**:
   - Open Power BI Desktop
   - Create new blank report

2. **Import Data Sources**:
   - Get Data → Text/CSV
   - Import all processed CSV files from Data folder
   - Apply Power Query transformations from `power_query_scripts.m`

3. **Build Data Model**:
   - Create relationships as defined in data model section
   - Set up calculated columns and measures from `data_model_and_dax.py`
   - Configure data types and formats

4. **Create Visualizations**:
   - Build dashboard pages as outlined above
   - Apply consistent formatting and branding
   - Set up slicers and filters

#### 3. Automation Setup

1. **Configure Automation Script**:
   - Edit email settings in `data_automation.py`
   - Set validation thresholds
   - Configure scheduling preferences

2. **Setup Windows Task Scheduler** (for production):
```bash
# Create batch file to run automation
echo "python G:\PowerBI-Project\Scripts\data_automation.py schedule" > run_automation.bat

# Schedule in Task Scheduler:
# - Trigger: Daily at 2:00 AM
# - Action: Start Program → run_automation.bat
# - Conditions: Run only if computer is idle
```

3. **Power BI Refresh Configuration**:
   - Set up data source credentials
   - Configure refresh schedule in Power BI Service
   - Enable email notifications for failures

## Automation & Maintenance

### Scheduled Tasks

1. **Data Collection**:
   - **Every 6 hours**: Quick update (recent matches, current stats)
   - **Daily at 2 AM**: Full data refresh
   - **Weekly on Sunday**: Complete historical update

2. **Data Validation**:
   - Automatic validation after each scraping run
   - Email alerts for data quality issues
   - Backup and rollback procedures

3. **Power BI Refresh**:
   - Automatic refresh after successful data collection
   - Error handling and retry logic
   - Performance monitoring

### Monitoring and Alerts

```python
# Email notification triggers:
- Data collection failures (>5 consecutive)
- Data validation failures
- Significant data volume changes
- Power BI refresh errors
```

### Maintenance Tasks

**Weekly**:
- Review scraping logs for errors
- Check data quality metrics
- Update agent/map lists if new additions
- Verify dashboard performance

**Monthly**:
- Full data validation and cleanup
- Performance optimization review
- Backup data files
- Update documentation

**Quarterly**:
- Review and update scraping logic
- Evaluate new data sources
- Dashboard user feedback integration
- Meta analysis review

## Technical Implementation

### Key DAX Measures

```dax
-- Essential Performance Measures
Total Matches = COUNTROWS(MatchFacts)
Win Rate = DIVIDE([Wins], [Total Matches]) * 100
Regional Win Rate = [Complex calculation with regional filtering]
Agent Pick Rate = [Agent-specific calculation]
Meta Trend = [Time-based comparison with previous periods]
```

### Power Query Transformations

```m
// Data cleaning and enhancement
- Text trimming and standardization
- Null value handling
- Data type conversions
- Calculated column additions
- Error handling and logging
```

### Performance Optimization

1. **Data Model**:
   - Proper data types (reduce memory usage)
   - Calculated columns vs measures optimization
   - Aggregation tables for large datasets

2. **Visualizations**:
   - Limit data points in charts
   - Use appropriate chart types
   - Implement drill-through instead of large tables

3. **Refresh Strategy**:
   - Incremental refresh for large fact tables
   - Parallel processing where possible
   - Optimized SQL queries

## Troubleshooting

### Common Issues and Solutions

#### 1. Scraping Issues

**Problem**: "Request failed" or timeout errors
**Solution**:
- Increase delay between requests
- Check if VLR.gg structure changed
- Verify internet connection and firewall settings
- Use VPN if IP is blocked

**Problem**: Data validation failures
**Solution**:
- Check minimum threshold settings
- Review data quality in source files
- Verify scraping logic for recent site changes

#### 2. Power BI Issues

**Problem**: Relationship errors
**Solution**:
- Verify key column data types match
- Check for null values in key columns
- Ensure cardinality settings are correct

**Problem**: Slow refresh performance
**Solution**:
- Implement incremental refresh
- Optimize Power Query steps
- Review data model for unnecessary columns

#### 3. Data Quality Issues

**Problem**: Inconsistent team/player names
**Solution**:
- Implement data standardization in scraping
- Create lookup tables for name mapping
- Add data validation rules

**Problem**: Missing data for certain periods
**Solution**:
- Check event coverage in scraping logic
- Implement data completeness monitoring
- Add manual data entry for critical gaps

### Contact and Support

For technical issues or questions:
1. Review logs in `G:\PowerBI-Project\Data\automation.log`
2. Check data validation reports
3. Consult this documentation
4. Contact dashboard administrator

### Version History

- **v1.0** (August 2025): Initial release with core functionality
- **v1.1** (Planned): Enhanced meta analysis and prediction models
- **v1.2** (Planned): Real-time match integration and live updates

## Appendix

### File Structure Reference
```
G:\PowerBI-Project\
├── Scripts\
│   ├── vlr_scraper.py           # Main scraping script
│   └── data_automation.py       # Automation and scheduling
├── Data\
│   ├── [CSV files]              # Scraped and processed data
│   └── [Log files]              # Automation logs
├── PowerBI\
│   ├── data_model_and_dax.py    # Data model and DAX reference
│   ├── power_query_scripts.m    # Power Query transformations
│   └── Valorant_Dashboard.pbix  # Power BI file
└── Documentation\
    └── README.md                # This documentation
```

### Resource Links
- [VLR.gg](https://www.vlr.gg) - Data source
- [Power BI Documentation](https://docs.microsoft.com/en-us/power-bi/)
- [Python BeautifulSoup Guide](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [DAX Reference](https://docs.microsoft.com/en-us/dax/)

---

*This documentation provides a complete guide for implementing and maintaining the Valorant Esports Power BI Dashboard. For updates and additional resources, check the project repository.*
