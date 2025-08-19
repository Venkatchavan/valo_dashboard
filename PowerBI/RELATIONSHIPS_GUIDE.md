# 🔗 POWER BI DATA RELATIONSHIPS SETUP

## After importing all 9 CSV files, follow these steps:

### 1. Switch to Model View
- Click the "Model" icon on the left sidebar (looks like three connected boxes)

### 2. Create These Relationships (Drag and Drop):

#### Primary Relationships:
1. **players_processed[TeamName]** → **teams_processed[TeamName]**
   - Cardinality: Many to One (*:1)
   - Cross filter: Single

2. **matches_processed[Team1]** → **teams_processed[TeamName]** 
   - Cardinality: Many to One (*:1)
   - Cross filter: Single

3. **matches_processed[EventName]** → **events[EventName]**
   - Cardinality: Many to One (*:1)
   - Cross filter: Single

#### Optional Enhancement Relationships:
4. **players_processed[Region]** → **regional_summary[Region]**
5. **players_processed[Role]** → **role_summary[Role]**

### 3. Verify Relationships:
- You should see lines connecting the tables
- Each line should show "1" on one side and "*" on the other

### 4. Test the Model:
- Switch back to Report view
- Create a simple table with Team Name and Player Count
- If it works, your relationships are correct!

## NEXT: Build Your First Visual (Step 4)
