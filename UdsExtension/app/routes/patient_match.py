from flask import Blueprint, render_template, request, jsonify

# Create a blueprint without complex imports
patient_match_bp = Blueprint('patient_match', __name__, url_prefix='/patient-match')

@patient_match_bp.route('/', methods=['GET'])
def match_resolution_page():
    """Render a simple test page."""
    return "Patient Match Resolution Page - Basic version to verify routing"