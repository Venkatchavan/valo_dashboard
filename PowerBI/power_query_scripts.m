/*
Power Query M Scripts for Valorant Esports Data Transformation
============================================================

This file contains Power Query M scripts for cleaning and transforming
the scraped Valorant data for use in Power BI.

Author: Power BI Dashboard Project
Date: August 2025
*/

// TEAMS DATA TRANSFORMATION
// =========================

let
    // Load source data
    Source = Csv.Document(File.Contents("G:\PowerBI-Project\Data\teams.csv"),[Delimiter=",", Columns=null, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Clean and transform data
    CleanedData = Table.TransformColumns(PromotedHeaders, {
        {"TeamName", Text.Trim},
        {"Region", Text.Trim},
        {"Wins", Int64.From},
        {"Losses", Int64.From},
        {"MapsWon", Int64.From},
        {"MapsLost", Int64.From}
    }),
    
    // Handle null values
    ReplaceNulls = Table.ReplaceValue(CleanedData, null, 0, Replacer.ReplaceValue, {"Wins", "Losses", "MapsWon", "MapsLost"}),
    
    // Add calculated columns
    AddWinRate = Table.AddColumn(ReplaceNulls, "WinRate", each 
        if [Wins] + [Losses] > 0 then 
            Number.Round(([Wins] / ([Wins] + [Losses])) * 100, 2) 
        else 0, type number),
    
    AddMapWinRate = Table.AddColumn(AddWinRate, "MapWinRate", each 
        if [MapsWon] + [MapsLost] > 0 then 
            Number.Round(([MapsWon] / ([MapsWon] + [MapsLost])) * 100, 2) 
        else 0, type number),
    
    // Add performance tier
    AddPerformanceTier = Table.AddColumn(AddMapWinRate, "PerformanceTier", each 
        if [WinRate] >= 70 then "Elite"
        else if [WinRate] >= 55 then "Strong"
        else if [WinRate] >= 45 then "Average"
        else if [WinRate] >= 30 then "Developing"
        else "Struggling", type text),
    
    // Add regional grouping
    AddRegionalGroup = Table.AddColumn(AddPerformanceTier, "RegionalGroup", each 
        if [Region] = "NA" then "Americas"
        else if [Region] = "EMEA" then "Europe/Middle East/Africa"
        else if [Region] = "PAC" then "Asia-Pacific"
        else if [Region] = "CN" then "China"
        else "Other", type text),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(AddRegionalGroup, {
        {"TeamID", type text},
        {"TeamName", type text},
        {"Region", type text},
        {"RegionalGroup", type text},
        {"Wins", Int64.Type},
        {"Losses", Int64.Type},
        {"WinRate", type number},
        {"MapsWon", Int64.Type},
        {"MapsLost", Int64.Type},
        {"MapWinRate", type number},
        {"PerformanceTier", type text},
        {"LastUpdated", type datetime}
    })
in
    TypedData

// PLAYERS DATA TRANSFORMATION
// ===========================

let
    // Load source data
    Source = Csv.Document(File.Contents("G:\PowerBI-Project\Data\players.csv"),[Delimiter=",", Columns=null, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Clean and transform data
    CleanedData = Table.TransformColumns(PromotedHeaders, {
        {"PlayerName", Text.Trim},
        {"TeamName", Text.Trim},
        {"ACS", Number.From},
        {"KDA", Number.From},
        {"KAST", Number.From},
        {"ADR", Number.From},
        {"HSP", Number.From}
    }),
    
    // Handle null values and errors
    ReplaceNulls = Table.ReplaceValue(CleanedData, null, 0, Replacer.ReplaceValue, {"ACS", "KDA", "KAST", "ADR", "HSP", "FK", "FD"}),
    ReplaceErrors = Table.ReplaceErrorValues(ReplaceNulls, {
        {"ACS", 0},
        {"KDA", 0},
        {"KAST", 0},
        {"ADR", 0},
        {"HSP", 0}
    }),
    
    // Add performance classifications
    AddACSRating = Table.AddColumn(ReplaceErrors, "ACS_Rating", each 
        if [ACS] >= 250 then "Elite"
        else if [ACS] >= 200 then "Professional"
        else if [ACS] >= 150 then "Competitive"
        else if [ACS] >= 100 then "Developing"
        else "Amateur", type text),
    
    AddKDACategory = Table.AddColumn(AddACSRating, "KDA_Category", each 
        if [KDA] >= 1.5 then "Excellent"
        else if [KDA] >= 1.2 then "Good"
        else if [KDA] >= 1.0 then "Average"
        else if [KDA] >= 0.8 then "Below Average"
        else "Poor", type text),
    
    // Add role classification based on most played agent
    AddRoleFromAgent = Table.AddColumn(AddKDACategory, "Role", each 
        let
            agent = [MostPlayedAgent]
        in
            if List.Contains({"Jett", "Reyna", "Phoenix", "Raze", "Yoru", "Neon"}, agent) then "Duelist"
            else if List.Contains({"Sova", "Breach", "Skye", "KAY/O", "Fade", "Gekko"}, agent) then "Initiator"
            else if List.Contains({"Brimstone", "Omen", "Viper", "Astra", "Harbor"}, agent) then "Controller"
            else if List.Contains({"Sage", "Cypher", "Killjoy", "Chamber", "Deadlock"}, agent) then "Sentinel"
            else "Unknown", type text),
    
    // Add overall performance score
    AddPerformanceScore = Table.AddColumn(AddRoleFromAgent, "PerformanceScore", each 
        Number.Round(([ACS] * 0.4 + [KDA] * 30 + [KAST] * 0.3), 2), type number),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(AddPerformanceScore, {
        {"PlayerID", type text},
        {"PlayerName", type text},
        {"TeamName", type text},
        {"ACS", type number},
        {"KDA", type number},
        {"KAST", type number},
        {"ADR", type number},
        {"HSP", type number},
        {"Role", type text},
        {"ACS_Rating", type text},
        {"KDA_Category", type text},
        {"PerformanceScore", type number},
        {"MostPlayedAgent", type text},
        {"LastUpdated", type datetime}
    })
in
    TypedData

// MATCHES DATA TRANSFORMATION
// ===========================

let
    // Load source data
    Source = Csv.Document(File.Contents("G:\PowerBI-Project\Data\matches.csv"),[Delimiter=",", Columns=null, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Clean and transform data
    CleanedData = Table.TransformColumns(PromotedHeaders, {
        {"Team1", Text.Trim},
        {"Team2", Text.Trim},
        {"Winner", Text.Trim},
        {"EventName", Text.Trim},
        {"Team1Score", Int64.From},
        {"Team2Score", Int64.From}
    }),
    
    // Parse and clean dates
    ParseDates = Table.TransformColumns(CleanedData, {
        {"MatchDate", each 
            try DateTime.FromText(_) 
            otherwise try Date.FromText(_) 
            otherwise #datetime(2023, 1, 1, 0, 0, 0), type datetime}
    }),
    
    // Add calculated columns
    AddTotalMaps = Table.AddColumn(ParseDates, "TotalMaps", each [Team1Score] + [Team2Score], Int64.Type),
    
    AddMatchResult = Table.AddColumn(AddTotalMaps, "MatchResult", each 
        if [Team1Score] > [Team2Score] then "Team1_Win"
        else if [Team2Score] > [Team1Score] then "Team2_Win"
        else "Draw", type text),
    
    AddScoreDifference = Table.AddColumn(AddMatchResult, "ScoreDifference", each 
        Number.Abs([Team1Score] - [Team2Score]), Int64.Type),
    
    AddMatchCloseness = Table.AddColumn(AddScoreDifference, "MatchCloseness", each 
        if [ScoreDifference] <= 1 then "Very Close"
        else if [ScoreDifference] <= 2 then "Close"
        else "Decisive", type text),
    
    // Add time-based columns
    AddYear = Table.AddColumn(AddMatchCloseness, "Year", each Date.Year([MatchDate]), Int64.Type),
    AddMonth = Table.AddColumn(AddYear, "Month", each Date.Month([MatchDate]), Int64.Type),
    AddQuarter = Table.AddColumn(AddMonth, "Quarter", each Date.QuarterOfYear([MatchDate]), Int64.Type),
    AddWeekday = Table.AddColumn(AddQuarter, "Weekday", each Date.DayOfWeek([MatchDate]), Int64.Type),
    
    // Add event period classification
    AddEventPeriod = Table.AddColumn(AddWeekday, "EventPeriod", each 
        let
            month = Date.Month([MatchDate])
        in
            if month >= 1 and month <= 3 then "Q1_Stage1"
            else if month >= 4 and month <= 6 then "Q2_Masters"
            else if month >= 7 and month <= 9 then "Q3_Stage2"
            else "Q4_Champions", type text),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(AddEventPeriod, {
        {"MatchID", type text},
        {"Team1", type text},
        {"Team2", type text},
        {"Team1Score", Int64.Type},
        {"Team2Score", Int64.Type},
        {"Winner", type text},
        {"EventName", type text},
        {"EventType", type text},
        {"MatchDate", type datetime},
        {"TotalMaps", Int64.Type},
        {"MatchResult", type text},
        {"ScoreDifference", Int64.Type},
        {"MatchCloseness", type text},
        {"Year", Int64.Type},
        {"Month", Int64.Type},
        {"Quarter", Int64.Type},
        {"EventPeriod", type text}
    })
in
    TypedData

// AGENT META DATA TRANSFORMATION
// ==============================

let
    // Load source data
    Source = Csv.Document(File.Contents("G:\PowerBI-Project\Data\agent_meta.csv"),[Delimiter=",", Columns=null, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Clean and transform data
    CleanedData = Table.TransformColumns(PromotedHeaders, {
        {"Agent", Text.Trim},
        {"Role", Text.Trim},
        {"PickRate", Number.From},
        {"WinRate", Number.From},
        {"Matches", Int64.From}
    }),
    
    // Handle null values
    ReplaceNulls = Table.ReplaceValue(CleanedData, null, 0, Replacer.ReplaceValue, {"PickRate", "WinRate", "Matches"}),
    
    // Add meta classifications
    AddPickRateCategory = Table.AddColumn(ReplaceNulls, "PickRateCategory", each 
        if [PickRate] >= 20 then "Meta"
        else if [PickRate] >= 10 then "Popular"
        else if [PickRate] >= 5 then "Situational"
        else if [PickRate] >= 1 then "Niche"
        else "Rarely Picked", type text),
    
    AddWinRateCategory = Table.AddColumn(AddPickRateCategory, "WinRateCategory", each 
        if [WinRate] >= 55 then "Strong"
        else if [WinRate] >= 50 then "Balanced"
        else if [WinRate] >= 45 then "Weak"
        else "Very Weak", type text),
    
    // Add role priority (for sorting)
    AddRolePriority = Table.AddColumn(AddWinRateCategory, "RolePriority", each 
        if [Role] = "Duelist" then 1
        else if [Role] = "Initiator" then 2
        else if [Role] = "Controller" then 3
        else if [Role] = "Sentinel" then 4
        else 5, Int64.Type),
    
    // Add meta strength score
    AddMetaStrength = Table.AddColumn(AddRolePriority, "MetaStrength", each 
        Number.Round(([PickRate] * 0.6 + [WinRate] * 0.4), 2), type number),
    
    // Parse scraped date
    ParseScrapedDate = Table.TransformColumns(AddMetaStrength, {
        {"ScrapedDate", each 
            try Date.FromText(_) 
            otherwise Date.From(DateTime.LocalNow()), type date}
    }),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(ParseScrapedDate, {
        {"Agent", type text},
        {"PickRate", type number},
        {"WinRate", type number},
        {"Matches", Int64.Type},
        {"Role", type text},
        {"PickRateCategory", type text},
        {"WinRateCategory", type text},
        {"RolePriority", Int64.Type},
        {"MetaStrength", type number},
        {"ScrapedDate", type date}
    })
in
    TypedData

// MAP META DATA TRANSFORMATION
// ============================

let
    // Load source data
    Source = Csv.Document(File.Contents("G:\PowerBI-Project\Data\map_meta.csv"),[Delimiter=",", Columns=null, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Clean and transform data
    CleanedData = Table.TransformColumns(PromotedHeaders, {
        {"Map", Text.Trim},
        {"PickRate", Number.From},
        {"AttackerWinRate", Number.From},
        {"DefenderWinRate", Number.From}
    }),
    
    // Handle null values
    ReplaceNulls = Table.ReplaceValue(CleanedData, null, 50, Replacer.ReplaceValue, {"AttackerWinRate", "DefenderWinRate"}),
    ReplacePickRateNulls = Table.ReplaceValue(ReplaceNulls, null, 0, Replacer.ReplaceValue, {"PickRate"}),
    
    // Add calculated columns
    AddSideBalance = Table.AddColumn(ReplacePickRateNulls, "SideBalance", each 
        Number.Round(Number.Abs([AttackerWinRate] - [DefenderWinRate]), 2), type number),
    
    AddFavoredSide = Table.AddColumn(AddSideBalance, "FavoredSide", each 
        if [AttackerWinRate] > [DefenderWinRate] then "Attacker"
        else if [DefenderWinRate] > [AttackerWinRate] then "Defender"
        else "Balanced", type text),
    
    AddBalanceCategory = Table.AddColumn(AddFavoredSide, "BalanceCategory", each 
        if [SideBalance] <= 5 then "Very Balanced"
        else if [SideBalance] <= 10 then "Balanced"
        else if [SideBalance] <= 15 then "Slightly Imbalanced"
        else "Imbalanced", type text),
    
    AddPickCategory = Table.AddColumn(AddBalanceCategory, "PickCategory", each 
        if [PickRate] >= 20 then "Frequently Picked"
        else if [PickRate] >= 10 then "Moderately Picked"
        else if [PickRate] >= 5 then "Occasionally Picked"
        else "Rarely Picked", type text),
    
    // Add map tier based on pick rate and balance
    AddMapTier = Table.AddColumn(AddPickCategory, "MapTier", each 
        if [PickRate] >= 15 and [SideBalance] <= 10 then "S-Tier"
        else if [PickRate] >= 10 and [SideBalance] <= 15 then "A-Tier"
        else if [PickRate] >= 5 then "B-Tier"
        else "C-Tier", type text),
    
    // Parse scraped date
    ParseScrapedDate = Table.TransformColumns(AddMapTier, {
        {"ScrapedDate", each 
            try Date.FromText(_) 
            otherwise Date.From(DateTime.LocalNow()), type date}
    }),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(ParseScrapedDate, {
        {"Map", type text},
        {"PickRate", type number},
        {"AttackerWinRate", type number},
        {"DefenderWinRate", type number},
        {"SideBalance", type number},
        {"FavoredSide", type text},
        {"BalanceCategory", type text},
        {"PickCategory", type text},
        {"MapTier", type text},
        {"ScrapedDate", type date}
    })
in
    TypedData

// EVENTS DATA TRANSFORMATION
// ==========================

let
    // Load source data
    Source = Csv.Document(File.Contents("G:\PowerBI-Project\Data\events.csv"),[Delimiter=",", Columns=null, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    
    // Clean and transform data
    CleanedData = Table.TransformColumns(PromotedHeaders, {
        {"EventName", Text.Trim},
        {"EventType", Text.Trim}
    }),
    
    // Parse event dates
    ParseEventDate = Table.TransformColumns(CleanedData, {
        {"EventDate", each 
            try DateTime.FromText(_) 
            otherwise try Date.FromText(_) 
            otherwise #datetime(2023, 1, 1, 0, 0, 0), type datetime}
    }),
    
    // Add event importance scoring
    AddEventImportance = Table.AddColumn(ParseEventDate, "EventImportance", each 
        if [EventType] = "Champions" then 100
        else if [EventType] = "Masters" then 80
        else if [EventType] = "Stage 2" then 60
        else if [EventType] = "Stage 1" then 50
        else if [EventType] = "Qualifier" then 30
        else 20, Int64.Type),
    
    // Add season classification
    AddSeason = Table.AddColumn(AddEventImportance, "Season", each 
        let
            year = Date.Year([EventDate])
        in
            "Season " & Text.From(year), type text),
    
    // Add event period
    AddEventPeriod = Table.AddColumn(AddSeason, "EventPeriod", each 
        let
            month = Date.Month([EventDate])
        in
            if month >= 1 and month <= 3 then "Early Season"
            else if month >= 4 and month <= 6 then "Mid Season"
            else if month >= 7 and month <= 9 then "Late Season"
            else "Championship Season", type text),
    
    // Add regional indicator (if available in event name)
    AddRegionalIndicator = Table.AddColumn(AddEventPeriod, "RegionalEvent", each 
        if Text.Contains([EventName], "EMEA") or Text.Contains([EventName], "Europe") then "EMEA"
        else if Text.Contains([EventName], "Americas") or Text.Contains([EventName], "NA") then "NA"
        else if Text.Contains([EventName], "Pacific") or Text.Contains([EventName], "APAC") then "PAC"
        else if Text.Contains([EventName], "China") or Text.Contains([EventName], "CN") then "CN"
        else "International", type text),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(AddRegionalIndicator, {
        {"EventID", type text},
        {"EventName", type text},
        {"EventType", type text},
        {"EventDate", type datetime},
        {"EventImportance", Int64.Type},
        {"Season", type text},
        {"EventPeriod", type text},
        {"RegionalEvent", type text}
    })
in
    TypedData

// DATE DIMENSION CREATION
// =======================

let
    // Create date range
    StartDate = #date(2021, 1, 1),
    EndDate = #date(2025, 12, 31),
    DateList = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
    
    // Convert to table
    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), null, null, ExtraValues.Error),
    RenameColumn = Table.RenameColumns(DateTable, {{"Column1", "Date"}}),
    
    // Add date attributes
    AddYear = Table.AddColumn(RenameColumn, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddYear, "Quarter", each Date.QuarterOfYear([Date]), Int64.Type),
    AddMonth = Table.AddColumn(AddQuarter, "Month", each Date.Month([Date]), Int64.Type),
    AddMonthName = Table.AddColumn(AddMonth, "MonthName", each Date.MonthName([Date]), type text),
    AddWeek = Table.AddColumn(AddMonthName, "Week", each Date.WeekOfYear([Date]), Int64.Type),
    AddWeekday = Table.AddColumn(AddWeek, "Weekday", each Date.DayOfWeek([Date]), Int64.Type),
    AddWeekdayName = Table.AddColumn(AddWeekday, "WeekdayName", each Date.DayOfWeekName([Date]), type text),
    AddIsWeekend = Table.AddColumn(AddWeekdayName, "IsWeekend", each [Weekday] = 0 or [Weekday] = 6, type logical),
    
    // Add Valorant-specific periods
    AddValorantSeason = Table.AddColumn(AddIsWeekend, "ValorantSeason", each 
        let
            year = Date.Year([Date]),
            month = Date.Month([Date])
        in
            if month >= 1 and month <= 3 then Text.From(year) & " Stage 1"
            else if month >= 4 and month <= 6 then Text.From(year) & " Masters"
            else if month >= 7 and month <= 9 then Text.From(year) & " Stage 2"
            else Text.From(year) & " Champions", type text),
    
    AddEventPeriod = Table.AddColumn(AddValorantSeason, "EventPeriod", each 
        let
            month = Date.Month([Date])
        in
            if month >= 1 and month <= 3 then "Stage 1"
            else if month >= 4 and month <= 6 then "Masters"
            else if month >= 7 and month <= 9 then "Stage 2"
            else "Champions", type text),
    
    // Add date key for relationships
    AddDateKey = Table.AddColumn(AddEventPeriod, "DateKey", each 
        Date.Year([Date]) * 10000 + Date.Month([Date]) * 100 + Date.Day([Date]), Int64.Type),
    
    // Set data types
    TypedData = Table.TransformColumnTypes(AddDateKey, {
        {"Date", type date},
        {"Year", Int64.Type},
        {"Quarter", Int64.Type},
        {"Month", Int64.Type},
        {"MonthName", type text},
        {"Week", Int64.Type},
        {"Weekday", Int64.Type},
        {"WeekdayName", type text},
        {"IsWeekend", type logical},
        {"ValorantSeason", type text},
        {"EventPeriod", type text},
        {"DateKey", Int64.Type}
    })
in
    TypedData

// DATA VALIDATION FUNCTION
// ========================

let
    ValidateData = (tableName as text, table as table, minRows as number) as record =>
    let
        rowCount = Table.RowCount(table),
        hasData = rowCount >= minRows,
        nullCounts = List.Transform(
            Table.ColumnNames(table),
            each [
                ColumnName = _,
                NullCount = Table.RowCount(Table.SelectRows(table, each Record.Field(_, _) = null))
            ]
        ),
        validationResult = [
            TableName = tableName,
            RowCount = rowCount,
            MinimumRows = minRows,
            HasSufficientData = hasData,
            NullCounts = nullCounts,
            ValidationStatus = if hasData then "PASS" else "FAIL"
        ]
    in
        validationResult
in
    ValidateData

// ERROR HANDLING FUNCTION
// =======================

let
    SafeTransform = (table as table, columnName as text, transformation as function) as table =>
    let
        result = try Table.TransformColumns(table, {{columnName, transformation}})
    in
        if result[HasError] then
            let
                errorTable = Table.AddColumn(table, columnName & "_Error", each "Transformation Error"),
                loggedTable = Table.AddColumn(errorTable, "ErrorDetails", each Text.From(result[Error]))
            in
                loggedTable
        else
            result[Value]
in
    SafeTransform
