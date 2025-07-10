# Reporting Tools
Each folder in the main directory contains all files pertaining to an individual report. Below find the descriptions of each report.  
`PyInstaller` is used to package and deliver each tool as an `.exe` file. As a note, PyInstaller seems to struggle with the directory structure of this project, in particular the `ConnectionLoader` class.  

## Using PyInstaller
Command line:  
`pyinstaller -F .\<main_file>.py`  
This will bundle any relevant files into a single executable which can be easily moved to the correct location.

## Daily Report
**Relevant Team:** Recruitment - opener  
**Run Frequency:** Daily - in the morning  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis`  
This report expedites the collecting of information given by recruitment in the morning meeting. The relevant information is: screen count, transportation for given day and next day.

## Tomorrow's Appointments
**Relevant Team:** Follow-up & Screen  
**Run Frequency:** Daily - in the morning  
The primary purpose of this report is to show the list of screen and follow-up appointments for the next day of operations. This is used to send appointment reminders, and inform lab of the patients to expect for the next day.

## Unscheduled Active Patients
**Relevant Team:** Follow-up  
**Run Frequency:** Weekly - Monday mornings  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Reporting\MondayMorningReports`  
This report details all the patients who have randomized in a study but do not have any appointments in the future. This is to ensure no patients get lost in the follow-up process.

## Upcoming V23s
**Relevant Team:** Follow-up  
**Run Frequency:** Weekly - Monday mornings  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Reporting\MondayMorningReports`  
This report highlights all the V23 appointments for GZBJ and GOA1 as these are long visits, and we want to avoid scheduling multiple of them on the same days.

## Case Load Report Generator
**Relevant Team:** Leadership - Follow-up  
**Run Frequency:** Weekly - Thursday mornings  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Case Load Reports`  
This report shows how many patients, and in which protocols, each screener and coordinator has. This is used to determine who to assign new randomizations to.
There exists a Coordinators.txt here which is a csv of coordinator names. Add or remove names to add/remove them from the generated report.
**CAUTION** The report will crash if a coordinator name is not found!


## Duplicate Patient Finder
**Relevant Team:** Leadership  
**Run Frequency:** On Demand  
This very resource intensive report finds duplicate patients based on how similar first name, last name, phone number, email, and date of birth are.

## Screen Report Builder
**Relevant Team:** Recruitment  
**Run Frequency:** Monthly & and otherwise intermittently  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Reporting`  
This report shows the progress of patients through their studies, their current status, what lead source they came from, and with what indication they came in. This is used to inform recruitment efforts.

## New Patients Tomorrow
**Relevant Team:** Lab  
**Run Frequency:** Daily  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Laboratory\Screen List Reports`  
This report is run by lab to keep track of the screens that occur during a given day.

## Contact Transfer
**Relevant Team:** Recruitment  
**Run Frequency:** Daily  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\PM360 into Textedly Uploader`  
This report is run by recruitment to create a csv file of new patients to upload to textedly.

## Leads Report
**Relevant Team:** Recruitment  
**Run Frequency:** On Demand  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Reporting`  
This report is run by recruitment, creates an excel sheet of all leads generated for the date range given by the user.

## Recruitment Reports
**Relevant Team:** Recruitment, Dr. Khan, Kimberlee  
**Run Frequency:** Weekly, Monthly  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Reporting`  
There are two primary reports here, a monthly and a weekly. Runs for the prior period (month/week). Printed copies to be given to all people in relevant team. Weekly runs on Monday mornings, monthly on first workday of new month. There is also a third report used for finding monthly trends in numbers. This is designed to create a pivot table in excel to create a chart for a helpful visual.

## Upcoming Lab Appointments
**Relevant Team:** Lab  
**Run Frequency:** Weekly on Tuesday  
**EXE Location:** `\\nwcrc-fs01\Shared Docs\Fed-Ellis\Reporting`  
To be run and given to lab every Tuesday morning to help with lab kit inventory and ordering. Lists all appointments possibly requiring lab work.

## Enrolling Study Status
**Relevant Team:** Regulatory/Study-Startup  
**Run Frequency:** On Demand - at least weekly  
**EXE Location:** `\\nwcrc-fs01\Regulatory\Recruitment Tool`  
Used to help track the current status of each study that is enrolling. Compliment to the manual `Regulatory recruitment tool.xlsx` in the same folder.  