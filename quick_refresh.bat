@echo off
echo Running Quick Data Refresh...
cd /d "G:\PowerBI-Project"
python Scripts\data_automation.py refresh
pause
