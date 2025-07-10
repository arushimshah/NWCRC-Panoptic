# UDS Extension API

This repository contains a Flask-based API for UDS (Urine Drug Screen) reporting tools.

## Overview

The UDS Extension API provides functionality for test entry, patient matching, and reporting. It's designed to streamline the process of managing and reporting urine drug screen tests.

## API Routes

The following routes are available in this API:

### Root Route
- **/** - Redirects to the test entry page

### Test Entry Routes
- **/test-entry/** - Renders the test entry page
- **/test-entry/test-substances** - Returns a list of configured substances in JSON format

### Patient Match Routes
- **/patient-match/** - Renders the patient match resolution page

### Reporting Routes
- **/reporting/** - Renders the reporting page

## Project Structure

The application is organized using Flask blueprints to separate functionality:

- `test_entry_bp`: Handles test entry functionality
- `patient_match_bp`: Manages patient matching processes
- `reporting_bp`: Provides reporting capabilities

## Setup and Installation

### Prerequisites
- Python 3.x
- Flask

### Installation

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set up environment variables in a `.env` file
4. Run the application:
   ```
   python run.py
   ```

## Development

The application runs in debug mode by default on port 5000. You can modify the port by setting the `PORT` environment variable.

## Docker Support

A Dockerfile is included for containerized deployment.
