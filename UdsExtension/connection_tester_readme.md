# SQL Connection String Tester

This script helps you test and iterate through different SQL Server connection strings until you find one that works correctly.

## Features

- Test SQL Server connection strings
- Interactive mode for iteratively modifying connection strings
- Break down connection strings into individual parts for targeted editing
- Save successful connection strings to your `.env` file
- Automatically loads existing connection strings from environment variables

## Requirements

- Python 3.6+
- pyodbc
- python-dotenv

## Usage

### Basic Usage

```bash
python connection_tester.py
```

This will test the connection string from your environment variables or use the default one.

### Interactive Mode

```bash
python connection_tester.py --interactive
# or
python connection_tester.py -i
```

Interactive mode allows you to:
1. Test the current connection string
2. Modify the entire string or individual parts
3. Save successful connections to your `.env` file
4. Easily iterate until you find a working connection

### Specify a Connection String

```bash
python connection_tester.py --connection "DRIVER={SQL Server};SERVER=myserver;DATABASE=mydatabase;UID=myusername;PWD=mypassword;"
# or
python connection_tester.py -c "DRIVER={SQL Server};SERVER=myserver;DATABASE=mydatabase;UID=myusername;PWD=mypassword;"
```

### Save Successful Connections

```bash
python connection_tester.py --save
# or
python connection_tester.py -s
```

Add this flag to automatically save successful connections to your `.env` file.

### Combined Options

```bash
python connection_tester.py -i -s
```

Run in interactive mode and automatically save successful connections.

## Common Connection String Parameters

- **DRIVER**: The ODBC driver to use, e.g., `{SQL Server}`, `{ODBC Driver 17 for SQL Server}`
- **SERVER**: The server name or IP address
- **DATABASE**: The database name
- **UID/USER**: Username for SQL authentication
- **PWD/PASSWORD**: Password for SQL authentication
- **Trusted_Connection**: Use Windows authentication (`yes` or `no`)
- **Encrypt**: Enable encryption (`yes` or `no`)
- **TrustServerCertificate**: Trust the server certificate (`yes` or `no`)
- **Connection Timeout**: Timeout in seconds

## Example Connection Strings

### Windows Authentication
```
DRIVER={SQL Server};SERVER=myserver;DATABASE=mydatabase;Trusted_Connection=yes;
```

### SQL Authentication
```
DRIVER={SQL Server};SERVER=myserver;DATABASE=mydatabase;UID=myusername;PWD=mypassword;
```

### With Encryption Settings
```
DRIVER={SQL Server};SERVER=myserver;DATABASE=mydatabase;UID=myusername;PWD=mypassword;Encrypt=yes;TrustServerCertificate=yes;
```

## Troubleshooting

### Driver Issues
If you encounter driver-related errors, try:
- Using a different driver version: `{ODBC Driver 17 for SQL Server}`, `{ODBC Driver 18 for SQL Server}`
- Installing the latest SQL Server ODBC drivers

### Connection Timeout
If connections are timing out, try:
- Adding `Connection Timeout=30;` to your connection string
- Checking network connectivity to the SQL Server
- Verifying firewall settings

### Authentication Issues
- For Windows Authentication, ensure `Trusted_Connection=yes;` is set
- For SQL Authentication, verify username and password
- Check if the SQL Server allows the authentication method you're using

### Encryption Issues
- If you get certificate errors, try adding `TrustServerCertificate=yes;`
- If encryption is causing problems, try `Encrypt=no;` (less secure)
