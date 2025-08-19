"""
Power BI Data Model and DAX Measures for Valorant Esports Dashboard
==================================================================

This file contains the recommended data model structure, relationships,
and DAX measures for the Valorant esports Power BI dashboard.

Author: Power BI Dashboard Project
Date: August 2025
"""

# DATA MODEL STRUCTURE
# ===================

# FACT TABLES
# -----------

MATCH_FACTS = """
Table: MatchFacts
- MatchID (Primary Key)
- EventID (Foreign Key to Events)
- Team1ID (Foreign Key to Teams)
- Team2ID (Foreign Key to Teams)
- WinnerTeamID (Foreign Key to Teams)
- MatchDate
- Team1Score
- Team2Score
- TotalMaps
- MatchDuration
- EventType
- Region
- IsUpset (Boolean)
- LastUpdated
"""

PLAYER_PERFORMANCE_FACTS = """
Table: PlayerPerformanceFacts
- PerformanceID (Primary Key)
- PlayerID (Foreign Key to Players)
- TeamID (Foreign Key to Teams)
- MatchID (Foreign Key to Matches)
- EventID (Foreign Key to Events)
- MapID (Foreign Key to Maps)
- AgentID (Foreign Key to Agents)
- ACS
- KDA
- KAST
- ADR
- HSP
- Kills
- Deaths
- Assists
- FirstBloods
- FirstDeaths
- ClutchesWon
- ClutchesPlayed
- EconomyRating
- LastUpdated
"""

AGENT_USAGE_FACTS = """
Table: AgentUsageFacts
- UsageID (Primary Key)
- AgentID (Foreign Key to Agents)
- EventID (Foreign Key to Events)
- RegionID (Foreign Key to Regions)
- PickRate
- BanRate
- WinRate
- Matches
- MapsPlayed
- AvgACS
- AvgKDA
- ScrapedDate
"""

MAP_PERFORMANCE_FACTS = """
Table: MapPerformanceFacts
- MapPerformanceID (Primary Key)
- MapID (Foreign Key to Maps)
- EventID (Foreign Key to Events)
- RegionID (Foreign Key to Regions)
- PickRate
- BanRate
- AttackerWinRate
- DefenderWinRate
- AvgRoundDuration
- MatchesPlayed
- ScrapedDate
"""

# DIMENSION TABLES
# ----------------

TEAMS_DIMENSION = """
Table: DimTeams
- TeamID (Primary Key)
- TeamName
- Region
- Country
- Established
- IsActive
- CurrentRanking
- TotalWins
- TotalLosses
- WinRate
- MapsWon
- MapsLost
- MapWinRate
- LastMatchDate
- LastUpdated
"""

PLAYERS_DIMENSION = """
Table: DimPlayers
- PlayerID (Primary Key)
- PlayerName
- RealName
- TeamID (Foreign Key to Teams)
- Country
- Region
- Role
- Age
- IsActive
- JoinDate
- OverallACS
- OverallKDA
- OverallKAST
- MostPlayedAgent
- PerformanceTier
- LastUpdated
"""

EVENTS_DIMENSION = """
Table: DimEvents
- EventID (Primary Key)
- EventName
- EventType (Stage 1, Stage 2, Masters, Champions)
- StartDate
- EndDate
- Region
- PrizePool
- TeamsParticipating
- MatchesPlayed
- IsCompleted
- LastUpdated
"""

AGENTS_DIMENSION = """
Table: DimAgents
- AgentID (Primary Key)
- AgentName
- Role (Duelist, Initiator, Controller, Sentinel)
- ReleaseDate
- IsActive
- Description
- Abilities
- PlaystyleDescription
"""

MAPS_DIMENSION = """
Table: DimMaps
- MapID (Primary Key)
- MapName
- ReleaseDate
- IsActive
- MapType
- SitesCount
- Description
- OverallAttackerWinRate
- OverallDefenderWinRate
- SideBalance
"""

REGIONS_DIMENSION = """
Table: DimRegions
- RegionID (Primary Key)
- RegionName (NA, EMEA, PAC, CN)
- RegionFullName
- Countries
- TimeZone
- IsActive
"""

TIME_DIMENSION = """
Table: DimTime
- DateKey (Primary Key)
- Date
- Year
- Quarter
- Month
- MonthName
- Week
- WeekDay
- IsWeekend
- Season
- EventPeriod
"""

# DAX MEASURES
# ============

DAX_MEASURES = """
-- BASIC PERFORMANCE METRICS
-- ========================

Total Matches = COUNTROWS(MatchFacts)

Total Teams = DISTINCTCOUNT(DimTeams[TeamID])

Total Players = DISTINCTCOUNT(DimPlayers[PlayerID])

Average ACS = AVERAGE(PlayerPerformanceFacts[ACS])

Average KDA = AVERAGE(PlayerPerformanceFacts[KDA])

Average KAST = AVERAGE(PlayerPerformanceFacts[KAST])

-- WIN RATE CALCULATIONS
-- =====================

Team Win Rate = 
VAR TotalMatches = 
    COUNTROWS(
        FILTER(
            MatchFacts,
            MatchFacts[Team1ID] = SELECTEDVALUE(DimTeams[TeamID]) ||
            MatchFacts[Team2ID] = SELECTEDVALUE(DimTeams[TeamID])
        )
    )
VAR Wins = 
    COUNTROWS(
        FILTER(
            MatchFacts,
            MatchFacts[WinnerTeamID] = SELECTEDVALUE(DimTeams[TeamID])
        )
    )
RETURN
    IF(TotalMatches > 0, DIVIDE(Wins, TotalMatches) * 100, 0)

Regional Win Rate = 
VAR RegionMatches = 
    COUNTROWS(
        FILTER(
            MatchFacts,
            RELATED(DimTeams[Region]) = SELECTEDVALUE(DimRegions[RegionName])
        )
    )
VAR RegionWins = 
    COUNTROWS(
        FILTER(
            MatchFacts,
            RELATED(DimTeams[Region]) = SELECTEDVALUE(DimRegions[RegionName]) &&
            MatchFacts[WinnerTeamID] <> BLANK()
        )
    )
RETURN
    IF(RegionMatches > 0, DIVIDE(RegionWins, RegionMatches) * 100, 0)

Map Win Rate = 
DIVIDE(
    SUMX(
        FILTER(MapPerformanceFacts, MapPerformanceFacts[MapID] = SELECTEDVALUE(DimMaps[MapID])),
        MapPerformanceFacts[AttackerWinRate] + MapPerformanceFacts[DefenderWinRate]
    ),
    2
)

-- AGENT PERFORMANCE METRICS
-- =========================

Agent Pick Rate = 
VAR TotalPicks = SUMX(AgentUsageFacts, AgentUsageFacts[Matches])
VAR AgentPicks = 
    SUMX(
        FILTER(AgentUsageFacts, AgentUsageFacts[AgentID] = SELECTEDVALUE(DimAgents[AgentID])),
        AgentUsageFacts[Matches]
    )
RETURN
    IF(TotalPicks > 0, DIVIDE(AgentPicks, TotalPicks) * 100, 0)

Agent Win Rate = 
AVERAGE(
    FILTER(AgentUsageFacts, AgentUsageFacts[AgentID] = SELECTEDVALUE(DimAgents[AgentID]))
    [WinRate]
)

Most Picked Agent = 
TOPN(
    1,
    SUMMARIZE(
        AgentUsageFacts,
        DimAgents[AgentName],
        "TotalPicks", SUM(AgentUsageFacts[Matches])
    ),
    [TotalPicks],
    DESC
)

-- PLAYER PERFORMANCE METRICS
-- ==========================

Player Match Count = 
COUNTROWS(
    FILTER(
        PlayerPerformanceFacts,
        PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
    )
)

Player Average ACS = 
AVERAGE(
    FILTER(
        PlayerPerformanceFacts,
        PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
    )
    [ACS]
)

Player KDA Ratio = 
VAR TotalKills = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [Kills]
    )
VAR TotalDeaths = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [Deaths]
    )
VAR TotalAssists = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [Assists]
    )
RETURN
    IF(TotalDeaths > 0, DIVIDE(TotalKills + TotalAssists, TotalDeaths), TotalKills + TotalAssists)

Clutch Success Rate = 
VAR ClutchesWon = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [ClutchesWon]
    )
VAR ClutchesPlayed = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [ClutchesPlayed]
    )
RETURN
    IF(ClutchesPlayed > 0, DIVIDE(ClutchesWon, ClutchesPlayed) * 100, 0)

First Blood Percentage = 
VAR FirstBloods = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [FirstBloods]
    )
VAR TotalRounds = 
    SUM(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        )
        [Kills] + [Deaths] + [Assists]
    ) / 3  -- Approximation
RETURN
    IF(TotalRounds > 0, DIVIDE(FirstBloods, TotalRounds) * 100, 0)

-- TIME INTELLIGENCE MEASURES
-- ==========================

Win Rate Previous Period = 
CALCULATE(
    [Team Win Rate],
    PREVIOUSPERIOD(DimTime[Date])
)

Win Rate Change = [Team Win Rate] - [Win Rate Previous Period]

YTD Matches = 
CALCULATE(
    [Total Matches],
    DATESYTD(DimTime[Date])
)

MTD Performance = 
CALCULATE(
    [Average ACS],
    DATESMTD(DimTime[Date])
)

-- RANKING AND COMPARISON MEASURES
-- ===============================

Team Rank by Win Rate = 
RANKX(
    ALL(DimTeams),
    [Team Win Rate],
    ,
    DESC
)

Player Rank by ACS = 
RANKX(
    ALL(DimPlayers),
    [Player Average ACS],
    ,
    DESC
)

Regional Performance Rank = 
RANKX(
    ALL(DimRegions),
    [Regional Win Rate],
    ,
    DESC
)

-- ADVANCED ANALYTICS MEASURES
-- ===========================

Performance Volatility = 
VAR PerformanceTable = 
    SUMMARIZE(
        FILTER(
            PlayerPerformanceFacts,
            PlayerPerformanceFacts[PlayerID] = SELECTEDVALUE(DimPlayers[PlayerID])
        ),
        PlayerPerformanceFacts[MatchID],
        "MatchACS", AVERAGE(PlayerPerformanceFacts[ACS])
    )
VAR AverageACS = AVERAGEX(PerformanceTable, [MatchACS])
VAR Variance = 
    AVERAGEX(
        PerformanceTable,
        POWER([MatchACS] - AverageACS, 2)
    )
RETURN
    SQRT(Variance)

Meta Deviation = 
VAR CurrentPickRate = [Agent Pick Rate]
VAR AveragePickRate = 
    CALCULATE(
        [Agent Pick Rate],
        ALL(DimAgents)
    )
RETURN
    ABS(CurrentPickRate - AveragePickRate)

Regional Dominance Score = 
VAR RegionWinRate = [Regional Win Rate]
VAR RegionMatches = 
    CALCULATE(
        [Total Matches],
        FILTER(MatchFacts, RELATED(DimTeams[Region]) = SELECTEDVALUE(DimRegions[RegionName]))
    )
RETURN
    RegionWinRate * LOG(RegionMatches + 1)  -- Weighted by match volume

-- CONDITIONAL FORMATTING MEASURES
-- ===============================

Win Rate Color = 
VAR WinRate = [Team Win Rate]
RETURN
    SWITCH(
        TRUE(),
        WinRate >= 70, "Green",
        WinRate >= 50, "Yellow",
        "Red"
    )

Performance Tier Color = 
VAR ACS = [Player Average ACS]
RETURN
    SWITCH(
        TRUE(),
        ACS >= 250, "#1f77b4",  -- Blue for Elite
        ACS >= 200, "#2ca02c",  -- Green for Professional
        ACS >= 150, "#ff7f0e",  -- Orange for Competitive
        ACS >= 100, "#d62728",  -- Red for Developing
        "#7f7f7f"               -- Gray for Amateur
    )

Meta Trend Arrow = 
VAR CurrentPeriodPickRate = [Agent Pick Rate]
VAR PreviousPeriodPickRate = 
    CALCULATE(
        [Agent Pick Rate],
        PREVIOUSPERIOD(DimTime[Date])
    )
VAR Change = CurrentPeriodPickRate - PreviousPeriodPickRate
RETURN
    SWITCH(
        TRUE(),
        Change > 5, "↗",    -- Strong increase
        Change > 1, "↑",    -- Increase
        Change < -5, "↙",   -- Strong decrease
        Change < -1, "↓",   -- Decrease
        "→"                 -- Stable
    )

-- TOOLTIP MEASURES
-- ===============

Team Tooltip = 
"Team: " & SELECTEDVALUE(DimTeams[TeamName]) & UNICHAR(10) &
"Region: " & SELECTEDVALUE(DimTeams[Region]) & UNICHAR(10) &
"Win Rate: " & FORMAT([Team Win Rate], "0.0%") & UNICHAR(10) &
"Total Matches: " & [Total Matches] & UNICHAR(10) &
"Last Match: " & FORMAT(SELECTEDVALUE(DimTeams[LastMatchDate]), "mm/dd/yyyy")

Player Tooltip = 
"Player: " & SELECTEDVALUE(DimPlayers[PlayerName]) & UNICHAR(10) &
"Team: " & SELECTEDVALUE(DimPlayers[TeamID]) & UNICHAR(10) &
"ACS: " & FORMAT([Player Average ACS], "0.0") & UNICHAR(10) &
"KDA: " & FORMAT([Player KDA Ratio], "0.00") & UNICHAR(10) &
"Matches: " & [Player Match Count]

Match Tooltip = 
"Match: " & SELECTEDVALUE(MatchFacts[Team1ID]) & " vs " & SELECTEDVALUE(MatchFacts[Team2ID]) & UNICHAR(10) &
"Score: " & SELECTEDVALUE(MatchFacts[Team1Score]) & "-" & SELECTEDVALUE(MatchFacts[Team2Score]) & UNICHAR(10) &
"Winner: " & SELECTEDVALUE(MatchFacts[WinnerTeamID]) & UNICHAR(10) &
"Event: " & RELATED(DimEvents[EventName]) & UNICHAR(10) &
"Date: " & FORMAT(SELECTEDVALUE(MatchFacts[MatchDate]), "mm/dd/yyyy")

-- CUSTOM CALCULATED COLUMNS (for tables)
-- =====================================

-- For DimTeams table:
Team Performance Rating = 
VAR WinRate = DimTeams[WinRate]
VAR MapWinRate = DimTeams[MapWinRate]
VAR TotalMatches = DimTeams[TotalWins] + DimTeams[TotalLosses]
RETURN
    (WinRate * 0.5 + MapWinRate * 0.3 + LOG(TotalMatches + 1) * 0.2)

-- For DimPlayers table:
Player Impact Score = 
VAR ACS = DimPlayers[OverallACS]
VAR KDA = DimPlayers[OverallKDA]
VAR KAST = DimPlayers[OverallKAST]
RETURN
    (ACS * 0.4 + KDA * 30 + KAST * 0.3)

-- For DimEvents table:
Event Importance = 
SWITCH(
    DimEvents[EventType],
    "Champions", 100,
    "Masters", 80,
    "Stage 2", 60,
    "Stage 1", 50,
    "Qualifier", 30,
    20
)
"""

# RELATIONSHIPS
# =============

RELATIONSHIPS = """
Data Model Relationships:

1. MatchFacts[EventID] -> DimEvents[EventID] (Many-to-One)
2. MatchFacts[Team1ID] -> DimTeams[TeamID] (Many-to-One)
3. MatchFacts[Team2ID] -> DimTeams[TeamID] (Many-to-One)  
4. MatchFacts[WinnerTeamID] -> DimTeams[TeamID] (Many-to-One)
5. MatchFacts[MatchDate] -> DimTime[Date] (Many-to-One)

6. PlayerPerformanceFacts[PlayerID] -> DimPlayers[PlayerID] (Many-to-One)
7. PlayerPerformanceFacts[TeamID] -> DimTeams[TeamID] (Many-to-One)
8. PlayerPerformanceFacts[MatchID] -> MatchFacts[MatchID] (Many-to-One)
9. PlayerPerformanceFacts[EventID] -> DimEvents[EventID] (Many-to-One)
10. PlayerPerformanceFacts[MapID] -> DimMaps[MapID] (Many-to-One)
11. PlayerPerformanceFacts[AgentID] -> DimAgents[AgentID] (Many-to-One)

12. AgentUsageFacts[AgentID] -> DimAgents[AgentID] (Many-to-One)
13. AgentUsageFacts[EventID] -> DimEvents[EventID] (Many-to-One)
14. AgentUsageFacts[RegionID] -> DimRegions[RegionID] (Many-to-One)

15. MapPerformanceFacts[MapID] -> DimMaps[MapID] (Many-to-One)
16. MapPerformanceFacts[EventID] -> DimEvents[EventID] (Many-to-One)
17. MapPerformanceFacts[RegionID] -> DimRegions[RegionID] (Many-to-One)

18. DimPlayers[TeamID] -> DimTeams[TeamID] (Many-to-One)
19. DimTeams[Region] -> DimRegions[RegionName] (Many-to-One)

Cross-Filter Direction: Single (except for specific bidirectional relationships as needed)
"""

# SECURITY AND PERFORMANCE
# ========================

PERFORMANCE_TIPS = """
Performance Optimization Tips:

1. Use calculated columns for static calculations
2. Use measures for dynamic calculations
3. Implement proper data types and formatting
4. Create aggregation tables for large datasets
5. Use SUMMARIZE and SUMMARIZECOLUMNS for complex aggregations
6. Implement incremental refresh for large fact tables
7. Use composite models if needed for real-time data
8. Optimize relationships and avoid many-to-many when possible
9. Use variables in DAX to avoid repeated calculations
10. Implement proper error handling in measures

Row-Level Security (if needed):
- Filter teams by user region
- Filter events by access level
- Implement dynamic security based on user attributes
"""

print("Power BI Data Model and DAX Measures documentation generated successfully!")
print("This file contains the complete data model structure and DAX formulas.")
print("Import this structure into your Power BI model for optimal performance.")
