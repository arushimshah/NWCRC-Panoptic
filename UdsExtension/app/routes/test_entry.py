from flask import Blueprint, render_template, request, jsonify, current_app
from app.services.substance_service import SubstanceService
from app.services.patient_service import PatientService
from app.services.results_service import ResultsService

# Create a blueprint without complex imports
test_entry_bp = Blueprint('test_entry', __name__, url_prefix='/test-entry')

@test_entry_bp.route('/', methods=['GET'])
def test_entry_page():
    """Render the test entry page."""
    # Get list of substances from service
    substances = SubstanceService.get_substance_list()
    
    # Get list of protocols for dropdown
    try:
        protocols = PatientService.get_active_protocols()
    except Exception as e:
        current_app.logger.error(f"Error fetching protocols: {str(e)}")
        # Provide mock protocols for development/testing
        protocols = [
            {'id': 1, 'name': 'ABCD - Alzheimer\'s Biomarker Characterization'},
            {'id': 2, 'name': 'LXBD - Lexicon Biomarker Discovery'},
            {'id': 3, 'name': 'MDPD - Mood Disorder Protocol'},
            {'id': 4, 'name': 'NRTX - Neurotropic Exploration'},
            {'id': 5, 'name': 'PTEN - Parkinson\'s Therapeutic Exploration'}
        ]
    
    return render_template(
        'test_entry.html', 
        substances=substances,
        protocols=protocols
    )

@test_entry_bp.route('/test-substances', methods=['GET'])
def test_substances():
    """A simple endpoint to test substance configuration."""
    substances = current_app.config.get('DEFAULT_SUBSTANCES', [])
    return jsonify(substances)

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
