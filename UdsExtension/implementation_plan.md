# UDS Extension Implementation Plan

## Overview

This implementation plan outlines the steps needed to fully implement the UDS (Urine Drug Screen) Extension application, with a primary focus on getting the test entry page working first. The plan is based on the existing codebase and the UI mockup provided.

## Current State Analysis

The application has a basic structure in place:

1. **Flask Backend**: The application uses Flask with a blueprint structure for routes.
2. **Dual Database Setup**: 
   - PM360Db (SQL Server) for patient data and final test results
   - SQLite for temporary storage of unmatched/multiple match tests
3. **Service Layer**: Services for substances, patients, and test results
4. **Templates**: Basic templates are in place but need implementation
5. **Routes**: Route definitions exist but need implementation

The test entry page has a template with HTML structure and JavaScript, but the backend route only returns a placeholder text instead of rendering the template.

## Implementation Priorities

1. **Test Entry Page** (Highest Priority)
2. Patient Match Resolution Page
3. Reporting Dashboard

## Detailed Implementation Plan for Test Entry Page

### 1. Update Test Entry Route

First, we need to update the test entry route to render the template and provide necessary data:

```python
@test_entry_bp.route('/', methods=['GET'])
def test_entry_page():
    """Render the test entry page."""
    # Get list of substances from service
    substances = SubstanceService.get_substance_list()
    
    # Get list of protocols for dropdown
    protocols = PatientService.get_active_protocols()
    
    return render_template(
        'test_entry.html', 
        substances=substances,
        protocols=protocols
    )
```

### 2. Add Submit Test Endpoint

Add a new endpoint to handle test submission:

```python
@test_entry_bp.route('/submit', methods=['POST'])
def submit_test():
    """Handle test submission."""
    # Get JSON data from request
    data = request.get_json()
    
    # Extract data
    patient_initials = data.get('patientInitials')
    birth_year_digits = data.get('birthYearDigits')
    test_type = data.get('testType')
    substance_results = data.get('substanceResults')
    protocol_id = data.get('protocolId') if test_type == 'PROTOCOL' else None
    
    # Validate data
    if not patient_initials or not birth_year_digits or not test_type:
        return jsonify({
            'status': 'error',
            'message': 'Missing required fields'
        }), 400
    
    # Process test results
    status, message, result_data = ResultsService.process_test_results(
        patient_initials, birth_year_digits, test_type, substance_results, protocol_id
    )
    
    # Return response
    return jsonify({
        'status': status,
        'message': message,
        'data': result_data
    })
```

### 3. Create Base Template

Create a base.html template that was referenced but not found:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}UDS Extension{% endblock %}</title>
    
    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/css/bootstrap.min.css" rel="stylesheet">
    
    <!-- Font Awesome -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    
    <!-- Main CSS -->
    <link rel="stylesheet" href="{{ url_for('static', filename='css/styles.css') }}">
    
    {% block extra_css %}{% endblock %}
</head>
<body>
    <header class="bg-dark text-white py-3 mb-4">
        <div class="container">
            <div class="d-flex justify-content-between align-items-center">
                <h1 class="h4 mb-0">UDS Extension</h1>
                <nav>
                    <ul class="nav">
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{{ url_for('test_entry.test_entry_page') }}">
                                <i class="fas fa-vial me-1"></i> Test Entry
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{{ url_for('patient_match.match_resolution_page') }}">
                                <i class="fas fa-user-check me-1"></i> Match Resolution
                            </a>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link text-white" href="{{ url_for('reporting.reporting_page') }}">
                                <i class="fas fa-chart-bar me-1"></i> Reporting
                            </a>
                        </li>
                    </ul>
                </nav>
            </div>
        </div>
    </header>
    
    <main class="container mb-5">
        {% block content %}{% endblock %}
    </main>
    
    <footer class="footer bg-light py-3 mt-auto">
        <div class="container text-center">
            <span class="text-muted">UDS Extension &copy; 2025</span>
        </div>
    </footer>
    
    <!-- jQuery -->
    <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
    
    <!-- Bootstrap JS -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0-alpha1/dist/js/bootstrap.bundle.min.js"></script>
    
    <!-- Main JS -->
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
    
    {% block scripts %}{% endblock %}
</body>
</html>
```

### 4. Update Test Entry Template

The test_entry.html template already exists but needs to be updated to match the UI mockup more closely. The key changes needed are:

1. Update the substance buttons to match the mockup style
2. Adjust the layout to be more touch-friendly
3. Ensure the form submission works correctly

### 5. Testing Plan

1. Test substance button toggling
2. Test form submission with different test types
3. Test patient matching scenarios:
   - Exact match
   - Multiple matches
   - No match
4. Test error handling

## Implementation Plan for Patient Match Resolution Page

After the test entry page is working, we'll implement the patient match resolution page:

1. Update the patient_match.py route to render the template
2. Implement the patient match resolution functionality
3. Create the patient_match.html template based on the mockup

## Implementation Plan for Reporting Dashboard

Finally, we'll implement the reporting dashboard:

1. Update the reporting.py route to render the template
2. Implement the reporting functionality
3. Create the reporting.html template based on the mockup

## Technical Considerations

1. **Database Connections**: Ensure proper connection handling and error recovery
2. **Error Handling**: Implement comprehensive error handling
3. **Logging**: Add logging for important events and errors
4. **Security**: Ensure proper input validation and sanitization
5. **Performance**: Optimize database queries for performance
6. **Responsiveness**: Ensure the UI is responsive and works well on touch screens

## Timeline

1. **Test Entry Page**: 2-3 days
2. **Patient Match Resolution Page**: 2 days
3. **Reporting Dashboard**: 2-3 days
4. **Testing and Refinement**: 2 days

Total estimated time: 8-10 days
