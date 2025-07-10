import pyodbc
import sys
import os
import argparse
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

def test_connection(connection_string):
    """
    Test a SQL Server connection string.
    
    Args:
        connection_string: The connection string to test
        
    Returns:
        tuple: (success, message)
    """
    try:
        # Attempt to establish a connection
        conn = pyodbc.connect(connection_string)
        
        # If successful, get server info and version
        cursor = conn.cursor()
        cursor.execute("SELECT @@version")
        version = cursor.fetchone()[0]
        
        # Close the connection
        cursor.close()
        conn.close()
        
        return True, f"Connection successful!\nSQL Server version: {version}"
    
    except pyodbc.Error as e:
        return False, f"Connection failed: {str(e)}"

def save_successful_connection(connection_string):
    """Save a successful connection string to the .env file"""
    # Read existing .env file
    env_path = '.env'
    lines = []
    
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            lines = f.readlines()
    
    # Check if PM360_CONNECTION_STRING already exists in the file
    connection_var_exists = False
    for i, line in enumerate(lines):
        if line.startswith('PM360_CONNECTION_STRING='):
            lines[i] = f'PM360_CONNECTION_STRING="{connection_string}"\n'
            connection_var_exists = True
            break
    
    # If it doesn't exist, add it
    if not connection_var_exists:
        lines.append(f'PM360_CONNECTION_STRING="{connection_string}"\n')
    
    # Write back to .env file
    with open(env_path, 'w') as f:
        f.writelines(lines)
    
    print(f"Connection string saved to {env_path}")

def main():
    parser = argparse.ArgumentParser(description='Test SQL Server connection strings')
    parser.add_argument('--connection', '-c', help='Connection string to test')
    parser.add_argument('--save', '-s', action='store_true', help='Save successful connection to .env file')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    
    args = parser.parse_args()
    
    # Get the connection string from arguments, environment, or default
    connection_string = args.connection
    
    if not connection_string:
        # Try to get from environment
        connection_string = os.getenv('PM360_CONNECTION_STRING')
    
    if not connection_string:
        # Use default from PM360 config
        connection_string = 'DRIVER={SQL Server};SERVER=NWCRC-SQL;DATABASE=PM360Db;UID=PM360User;PWD=ilove1980#;'
        print(f"Using default connection string: {connection_string}")
    
    # Interactive mode
    if args.interactive:
        while True:
            print("\n" + "="*80)
            print(f"Current connection string: {connection_string}")
            print("="*80)
            
            # Test the connection
            success, message = test_connection(connection_string)
            print(message)
            
            if success and args.save:
                save_successful_connection(connection_string)
            
            # Ask for next action
            print("\nOptions:")
            print("1. Try a different connection string")
            print("2. Save this connection string to .env (if successful)")
            print("3. Exit")
            
            choice = input("Enter your choice (1-3): ")
            
            if choice == '1':
                print("\nEnter a new connection string or modify parts of the current one.")
                print("Current parts:")
                
                # Parse the connection string into parts for easier editing
                parts = connection_string.split(';')
                for i, part in enumerate(parts):
                    if part:  # Skip empty parts
                        print(f"{i+1}. {part}")
                
                print("\nOptions:")
                print("a. Edit the entire string")
                print("b. Edit individual parts")
                
                edit_choice = input("Enter your choice (a/b): ")
                
                if edit_choice.lower() == 'a':
                    new_string = input("Enter new connection string: ")
                    if new_string:
                        connection_string = new_string
                
                elif edit_choice.lower() == 'b':
                    part_num = input("Enter part number to edit (or 0 to add a new part): ")
                    try:
                        part_num = int(part_num)
                        if part_num == 0:
                            new_part = input("Enter new part (e.g., 'Encrypt=yes'): ")
                            if new_part:
                                parts.append(new_part)
                        elif 1 <= part_num <= len(parts):
                            print(f"Current value: {parts[part_num-1]}")
                            new_value = input("Enter new value (or leave empty to delete): ")
                            if new_value:
                                parts[part_num-1] = new_value
                            else:
                                parts.pop(part_num-1)
                        else:
                            print("Invalid part number")
                        
                        # Reconstruct the connection string
                        connection_string = ';'.join(parts)
                    except ValueError:
                        print("Invalid input. Please enter a number.")
            
            elif choice == '2':
                if success:
                    save_successful_connection(connection_string)
                else:
                    print("Cannot save a failed connection string.")
            
            elif choice == '3':
                print("Exiting...")
                break
            
            else:
                print("Invalid choice. Please enter 1, 2, or 3.")
    
    # Non-interactive mode
    else:
        success, message = test_connection(connection_string)
        print(message)
        
        if success and args.save:
            save_successful_connection(connection_string)
        
        return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
