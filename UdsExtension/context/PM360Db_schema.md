# PM360Db Database Schema for UDS Test Results System

This document contains the key table structures from PM360Db needed for the UDS Test Results System. The system will primarily interact with these tables to record and manage urine drug screen test results.

## Prerequisites - SQL Server 2012 Compatibility Setup

**IMPORTANT:** Before using the advanced name matching queries, you must install the custom string splitting function below. This is required because the PM360Db runs on SQL Server 2012, which doesn't have the STRING_SPLIT function (added in SQL Server 2016).

### String Splitting Function Setup

Run this script ONCE to create the required string splitting function:

```sql
-- Check if the function already exists and create it if it doesn't
IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[fn_SplitString]') AND type = 'TF')
BEGIN
    EXEC('
    CREATE FUNCTION [dbo].[fn_SplitString]
    (
        @String NVARCHAR(MAX),
        @Delimiter NVARCHAR(1)
    )
    RETURNS @Result TABLE (value NVARCHAR(MAX))
    AS
    BEGIN
        DECLARE @Start INT = 1
        DECLARE @End INT
        
        WHILE @Start <= LEN(@String)
        BEGIN
            SET @End = CHARINDEX(@Delimiter, @String, @Start)
            
            IF @End = 0
                SET @End = LEN(@String) + 1
            
            INSERT INTO @Result (value)
            VALUES (LTRIM(RTRIM(SUBSTRING(@String, @Start, @End - @Start))))
            
            SET @Start = @End + 1
        END
        
        RETURN
    END')
    
    PRINT 'fn_SplitString function created successfully.'
END
ELSE
BEGIN
    PRINT 'fn_SplitString function already exists.'
END

-- Test the function to make sure it works
SELECT value FROM dbo.fn_SplitString('Brian Eduardo Gonzales Montoya', ' ');
-- Should return: Brian, Eduardo, Gonzales, Montoya
```

### Verification Query
After running the setup script, verify the function works correctly:

```sql
-- This should return 4 rows: Brian, Eduardo, Gonzales, Montoya
SELECT value FROM dbo.fn_SplitString('Brian Eduardo Gonzales Montoya', ' ')
WHERE LEN(LTRIM(RTRIM(value))) > 0;
```

## Key Tables for UDS Test Results System

### Patient Table
Stores patient demographic information and identifiers.

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| PatientId | int | No | Primary key |
| FirstName | varchar(40) | No | |
| LastName | varchar(40) | Yes | |
| MiddleInitial | char(1) | Yes | |
| Initials | varchar(3) | Yes | Critical for UDS matching |
| DateOfBirth | datetime | Yes | Used for identifying patients (last 2 digits) |
| GenderTypeId | int | Yes | Foreign key to gender type |
| PrimaryPhone | varchar(20) | Yes | |
| Email | varchar(50) | Yes | |
| Address1 | varchar(40) | Yes | |
| City | varchar(50) | Yes | |
| State | char(2) | Yes | |
| Zip | varchar(9) | Yes | |
| RowStatus | char(1) | No | Record status |
| ChangedBy | int | No | User who last modified record |
| ChangedDate | datetime | No | Last modification date |
| CreatedBy | int | No | User who created record |
| CreatedDate | datetime | No | Creation date |

### PatientNote Table
Stores patient notes, including UDS test results.

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| PatientNoteId | int | No | Primary key |
| PatientId | int | No | Foreign key to Patient table |
| ModifiedById | int | Yes | User who modified the note |
| ResultId | int | Yes | Result identifier |
| NoteTypeId | int | No | Type of note |
| NoteDate | datetime | Yes | Date of the note |
| NoteText | varchar(max) | Yes | Content of the note - will store UDS results |
| DisplayWhenPatientIsSelected | bit | No | Display flags |
| DisplayWhenApptIsMade | bit | No | Display flags |
| DisplayOnPatientCheckIn | bit | No | Display flags |
| RowStatus | char(1) | No | Record status |
| ChangedBy | int | No | User who last modified record |
| ChangedDate | datetime | No | Last modification date |
| CreatedBy | int | No | User who created record |
| CreatedDate | datetime | No | Creation date |
| TouchPointId | int | Yes | Will identify "UDS Results" type |

### PatientAppointment Table
Stores appointment information.

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| PatientAppointmentId | int | No | Primary key |
| CalendarTabPageId | int | No | Which calendar tab this appears on |
| StartTime | datetime | No | Appointment start time |
| EndTime | datetime | No | Appointment end time |
| PatientId | int | Yes | Foreign key to Patient table |
| PatientStudyId | int | Yes | Foreign key to PatientStudy |
| ResourceID | int | Yes | Resource ID (provider/room) |
| IsCancelled | bit | No | Appointment status |
| Note | nvarchar(max) | Yes | Appointment notes |
| Subject | nvarchar(500) | Yes | Appointment subject |
| RowStatus | char(1) | No | Record status |
| ChangedBy | int | No | User who last modified record |
| ChangedDate | datetime | No | Last modification date |
| CreatedBy | int | No | User who created record |
| CreatedDate | datetime | No | Creation date |

### Protocol Table
Stores protocol information.

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| ProtocolId | int | No | Primary key |
| ProtocolNumber | varchar(150) | No | Protocol identifier |
| ProtocolTitle | varchar(1024) | No | Protocol name/title |
| ListAlias | varchar(20) | Yes | Short name |
| DisplayName | varchar(150) | Yes | For display purposes |
| RowStatus | char(1) | No | Record status |
| ChangedBy | int | No | User who last modified record |
| ChangedDate | datetime | No | Last modification date |
| CreatedBy | int | No | User who created record |
| CreatedDate | datetime | No | Creation date |

### CalendarTabPage Table
Stores calendar configuration.

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| CalendarTabPageId | int | No | Primary key |
| CalendarTypeId | int | No | Type of calendar |
| Caption | varchar(50) | No | Display name |
| RowStatus | char(1) | No | Record status |
| ChangedBy | int | No | User who last modified record |
| ChangedDate | datetime | No | Last modification date |
| CreatedBy | int | No | User who created record |
| CreatedDate | datetime | No | Creation date |

### CalendarResource Table
Stores calendar resources.

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| CalendarResourceId | int | No | Primary key |
| Name | varchar(50) | No | Resource name |
| IsHidden | bit | No | Visibility flag |
| RowStatus | char(1) | No | Record status |
| ChangedBy | int | No | User who last modified record |
| ChangedDate | datetime | No | Last modification date |
| CreatedBy | int | No | User who created record |
| CreatedDate | datetime | No | Creation date |

## Advanced Name Matching Logic

### Handling Complex Names
The system accounts for these real-world scenarios:

**Name Storage Patterns:**
- `Brian Eduardo Gonzales Montoya` could be stored as:
  - FirstName: "Brian", MiddleInitial: "E", LastName: "Gonzales Montoya" 
  - FirstName: "Brian Eduardo", MiddleInitial: "G", LastName: "Montoya"

**UDS Cup Initials Patterns:**
- **Guaranteed:** First and Last initials will ALWAYS be present
- **Variable:** Middle initials may be missing, incomplete, or represent different name parts
- Examples:
  - Cup shows "BM" (Brian + Montoya) 
  - Cup shows "BGM" (Brian + Gonzales + Montoya)
  - Cup shows "BEGM" (Brian + Eduardo + Gonzales + Montoya)
  - Cup shows "BG" (Brian + Gonzales) - missing final surname

**Matching Strategy:**
1. **Exact Match (100%):** Stored initials exactly match cup initials
2. **Guaranteed Match (95%):** First and Last initials match (minimum requirement)
3. **Complex Name Match (90-85%):** Handle multiple words in names
4. **Partial Match (75-80%):** First/Last confirmed, middle initials vary
5. **Extract and Compare:** Parse all possible initials from complex names

## Relationships and Query Requirements
For SCREEN type tests, match patients with appointments in:
- CalendarTabPage = 1
- CalendarResourceId IN (49, 50, 51, 52) /* New Patient 1, New Patient 2, New Patient 3, New Patient 4 */

### Patient Matching for PROTOCOL Test Type
For PROTOCOL type tests, match against patients in the selected protocol.

### Writing Test Results
Test results will be written to the PatientNote table with:
- TouchPointId for "UDS Results"
- NoteText containing formatted string of positive substances

## Sample Queries

### Query to Find Patient by Identials (SCREEN type) - Advanced Flexible Matching
```sql
-- Advanced fuzzy matching that handles multiple names and flexible middle initials
-- Guarantees: First initial and Last initial will ALWAYS be on the cup
-- Variables: Middle initials may be missing, incomplete, or represent different name parts
SELECT 
    P.PatientId, 
    P.FirstName, 
    P.LastName, 
    P.MiddleInitial,
    P.Initials AS StoredInitials,
    P.DateOfBirth,
    PA.StartTime,
    -- Calculate match confidence score
    CASE 
        -- Exact match on stored initials (highest confidence)
        WHEN P.Initials = @PatientInitials THEN 100
        
        -- Perfect First + Last match (very high confidence - guaranteed to be correct)
        WHEN LEFT(LTRIM(P.FirstName), 1) = LEFT(@PatientInitials, 1) 
             AND LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) = RIGHT(@PatientInitials, 1)
             AND LEN(@PatientInitials) = 2 THEN 95
        
        -- First + stored middle + Last match
        WHEN LEFT(LTRIM(P.FirstName), 1) + ISNULL(P.MiddleInitial, '') + LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) = @PatientInitials THEN 98
        
        -- First + Last match where input has middle initial(s) we ignore
        WHEN LEFT(LTRIM(P.FirstName), 1) = LEFT(@PatientInitials, 1) 
             AND LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) = RIGHT(@PatientInitials, 1)
             AND LEN(@PatientInitials) >= 3 THEN 90
        
        -- Match considering multiple words in FirstName (e.g., "Brian Eduardo" -> "BE...")
        WHEN @PatientInitials LIKE LEFT(LTRIM(P.FirstName), 1) + '%' + LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1)
             AND LEN(@PatientInitials) >= 2 THEN 85
        
        -- Match considering multiple words in LastName (e.g., "Gonzales Montoya" -> "...GM")
        WHEN LEFT(LTRIM(P.FirstName), 1) = LEFT(@PatientInitials, 1)
             AND @PatientInitials LIKE '%' + LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) THEN 80
        
        -- Partial match - First and Last confirmed, middle differs
        WHEN LEFT(LTRIM(P.FirstName), 1) = LEFT(@PatientInitials, 1) 
             AND LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) = RIGHT(@PatientInitials, 1) THEN 75
        
        ELSE 0
    END AS MatchConfidence,
    
    -- Show what we're matching against for debugging
    LEFT(LTRIM(P.FirstName), 1) AS FirstInitialExtracted,
    LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) AS LastInitialExtracted,
    CASE 
        WHEN CHARINDEX(' ', LTRIM(P.FirstName)) > 0 THEN 'Multiple First Names'
        WHEN CHARINDEX(' ', LTRIM(RTRIM(P.LastName))) > 0 THEN 'Multiple Last Names'
        ELSE 'Standard Names'
    END AS NameComplexity

FROM Patient P
JOIN PatientAppointment PA ON P.PatientId = PA.PatientId
WHERE YEAR(P.DateOfBirth) % 100 = @BirthYearLastTwoDigits
AND PA.CalendarTabPageId = 1
AND PA.ResourceID IN (49, 50, 51, 52) /* New Patient 1, New Patient 2, New Patient 3, New Patient 4 */
AND CONVERT(date, PA.StartTime) = CONVERT(date, GETDATE())
AND LEN(@PatientInitials) >= 2  -- Must have at least First and Last initial
AND (
    -- Exact initials match
    P.Initials = @PatientInitials
    OR
    -- GUARANTEED MATCH: First and Last initial must match (minimum requirement)
    (LEFT(LTRIM(P.FirstName), 1) = LEFT(@PatientInitials, 1) 
     AND LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), 1) = RIGHT(@PatientInitials, 1))
)
ORDER BY MatchConfidence DESC, P.LastName, P.FirstName;

-- Additional helper query to handle complex name extraction
WITH NameParts AS (
    SELECT 
        P.PatientId,
        P.FirstName,
        P.LastName,
        P.MiddleInitial,
        P.Initials,
        P.DateOfBirth,
        -- Extract first word of FirstName
        CASE 
            WHEN CHARINDEX(' ', LTRIM(P.FirstName)) > 0 
            THEN LEFT(LTRIM(P.FirstName), CHARINDEX(' ', LTRIM(P.FirstName)) - 1)
            ELSE LTRIM(P.FirstName)
        END AS FirstNamePart,
        -- Extract last word of LastName  
        CASE 
            WHEN CHARINDEX(' ', REVERSE(LTRIM(RTRIM(P.LastName)))) > 0
            THEN REVERSE(LEFT(REVERSE(LTRIM(RTRIM(P.LastName))), CHARINDEX(' ', REVERSE(LTRIM(RTRIM(P.LastName)))) - 1))
            ELSE LTRIM(RTRIM(P.LastName))
        END AS LastNamePart,
        -- Build all possible initial combinations from complex names (SQL Server 2012 compatible)
        STUFF((
            SELECT DISTINCT '' + LEFT(value, 1)
            FROM dbo.fn_SplitString(LTRIM(P.FirstName) + ' ' + ISNULL(P.MiddleInitial, '') + ' ' + LTRIM(RTRIM(P.LastName)), ' ') 
            WHERE LEN(LTRIM(RTRIM(value))) > 0
            FOR XML PATH('')
        ), 1, 0, '') AS AllPossibleInitials
    FROM Patient P
    WHERE YEAR(P.DateOfBirth) % 100 = @BirthYearLastTwoDigits
)
SELECT 
    NP.PatientId,
    NP.FirstName,
    NP.LastName,
    NP.MiddleInitial,
    NP.Initials,
    NP.DateOfBirth,
    NP.AllPossibleInitials,
    CASE 
        WHEN NP.Initials = @PatientInitials THEN 100
        WHEN LEFT(NP.FirstNamePart, 1) + LEFT(NP.LastNamePart, 1) = @PatientInitials THEN 95
        WHEN NP.AllPossibleInitials LIKE '%' + @PatientInitials + '%' THEN 85
        WHEN LEFT(NP.FirstNamePart, 1) = LEFT(@PatientInitials, 1) 
             AND LEFT(NP.LastNamePart, 1) = RIGHT(@PatientInitials, 1) THEN 90
        ELSE 0
    END AS MatchConfidence
FROM NameParts NP
JOIN PatientAppointment PA ON NP.PatientId = PA.PatientId
WHERE PA.CalendarTabPageId = 1
AND PA.ResourceID IN (49, 50, 51, 52)
AND CONVERT(date, PA.StartTime) = CONVERT(date, GETDATE())
AND (
    NP.Initials = @PatientInitials
    OR LEFT(NP.FirstNamePart, 1) = LEFT(@PatientInitials, 1) 
    OR NP.AllPossibleInitials LIKE '%' + @PatientInitials + '%'
)
ORDER BY MatchConfidence DESC;
```

### Alternative Simplified Matching Query
```sql
-- Simpler version that checks multiple initial combinations
SELECT 
    P.PatientId, 
    P.FirstName, 
    P.LastName, 
    P.MiddleInitial,
    P.Initials AS StoredInitials,
    P.DateOfBirth,
    'Exact Match' as MatchType
FROM Patient P
JOIN PatientAppointment PA ON P.PatientId = PA.PatientId
WHERE P.Initials = @PatientInitials
AND YEAR(P.DateOfBirth) % 100 = @BirthYearLastTwoDigits
AND PA.CalendarTabPageId = 1
AND PA.ResourceID IN (49, 50, 51, 52)
AND CONVERT(date, PA.StartTime) = CONVERT(date, GETDATE())

UNION

SELECT 
    P.PatientId, 
    P.FirstName, 
    P.LastName, 
    P.MiddleInitial,
    P.Initials AS StoredInitials,
    P.DateOfBirth,
    'First+Last Match' as MatchType
FROM Patient P
JOIN PatientAppointment PA ON P.PatientId = PA.PatientId
WHERE LEFT(P.FirstName, 1) + LEFT(P.LastName, 1) = @PatientInitials
AND YEAR(P.DateOfBirth) % 100 = @BirthYearLastTwoDigits
AND PA.CalendarTabPageId = 1
AND PA.ResourceID IN (49, 50, 51, 52)
AND CONVERT(date, PA.StartTime) = CONVERT(date, GETDATE())
AND P.Initials != @PatientInitials  -- Exclude if already found in exact match

UNION

SELECT 
    P.PatientId, 
    P.FirstName, 
    P.LastName, 
    P.MiddleInitial,
    P.Initials AS StoredInitials,
    P.DateOfBirth,
    'First+Middle+Last Match' as MatchType
FROM Patient P
JOIN PatientAppointment PA ON P.PatientId = PA.PatientId
WHERE LEFT(P.FirstName, 1) + ISNULL(P.MiddleInitial, '') + LEFT(P.LastName, 1) = @PatientInitials
AND YEAR(P.DateOfBirth) % 100 = @BirthYearLastTwoDigits
AND PA.CalendarTabPageId = 1
AND PA.ResourceID IN (49, 50, 51, 52)
AND CONVERT(date, PA.StartTime) = CONVERT(date, GETDATE())
AND P.Initials != @PatientInitials  -- Exclude if already found in exact match
AND LEFT(P.FirstName, 1) + LEFT(P.LastName, 1) != @PatientInitials  -- Exclude if found in F+L match

ORDER BY MatchType, LastName, FirstName;
```

### Query to Find Patient by Identifiers (PROTOCOL type) - Flexible Initials Matching
```sql
-- Fuzzy matching for protocol patients
SELECT 
    P.PatientId, 
    P.FirstName, 
    P.LastName, 
    P.MiddleInitial,
    P.Initials AS StoredInitials,
    P.DateOfBirth,
    PS.ProtocolId,
    -- Calculate match confidence score
    CASE 
        WHEN P.Initials = @PatientInitials THEN 100
        WHEN LEFT(P.FirstName, 1) + LEFT(P.LastName, 1) = @PatientInitials THEN 90
        WHEN LEFT(P.FirstName, 1) + ISNULL(P.MiddleInitial, '') + LEFT(P.LastName, 1) = @PatientInitials THEN 95
        WHEN LEN(@PatientInitials) = 3 
             AND LEFT(P.FirstName, 1) + LEFT(P.LastName, 1) = LEFT(@PatientInitials, 1) + RIGHT(@PatientInitials, 1) THEN 85
        WHEN LEFT(P.FirstName, 1) = LEFT(@PatientInitials, 1) 
             AND LEFT(P.LastName, 1) = RIGHT(@PatientInitials, 1) THEN 75
        ELSE 0
    END AS MatchConfidence
FROM Patient P
JOIN PatientStudy PS ON P.PatientId = PS.PatientId
WHERE YEAR(P.DateOfBirth) % 100 = @BirthYearLastTwoDigits
AND PS.ProtocolId = @SelectedProtocolId
AND (
    P.Initials = @PatientInitials
    OR LEFT(P.FirstName, 1) + LEFT(P.LastName, 1) = @PatientInitials
    OR LEFT(P.FirstName, 1) + ISNULL(P.MiddleInitial, '') + LEFT(P.LastName, 1) = @PatientInitials
    OR (LEN(@PatientInitials) = 3 
        AND LEFT(P.FirstName, 1) = LEFT(@PatientInitials, 1) 
        AND LEFT(P.LastName, 1) = RIGHT(@PatientInitials, 1))
)
ORDER BY MatchConfidence DESC, P.LastName, P.FirstName;
```

## Implementation Notes for UDS Test Results System

### Before First Use
1. **Run the Prerequisites Setup:** Execute the `fn_SplitString` function creation script above
2. **Verify Function:** Run the verification query to ensure it works correctly
3. **Test with Sample Data:** Try the advanced matching queries with known patient data

### Development Workflow
1. **Patient Matching:** Use the advanced fuzzy matching queries to find patients by initials and birth year
2. **Result Storage:** Insert UDS results into PatientNote table with appropriate TouchPointId
3. **Error Handling:** Store unmatched tests in local SQLite database for later resolution

### Query Performance Considerations
- The advanced matching queries use complex string operations that may be slower on large datasets
- Consider adding indexes on frequently queried columns:
  ```sql
  CREATE INDEX IX_Patient_Names_DOB ON Patient (FirstName, LastName, DateOfBirth);
  CREATE INDEX IX_PatientAppointment_Resource_Date ON PatientAppointment (CalendarTabPageId, ResourceID, StartTime);
  ```
```sql
INSERT INTO PatientNote (
    PatientId, NoteTypeId, NoteDate, NoteText, 
    RowStatus, ChangedBy, ChangedDate, CreatedBy, CreatedDate, TouchPointId
)
VALUES (
    @PatientId, @UDSNoteTypeId, GETDATE(), @FormattedResults,
    'A', @CurrentUserId, GETDATE(), @CurrentUserId, GETDATE(), @UDSTouchPointId
);
```