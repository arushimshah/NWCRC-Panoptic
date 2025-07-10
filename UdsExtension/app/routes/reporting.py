from flask import Blueprint, render_template, request, jsonify

# Create a blueprint without complex imports
reporting_bp = Blueprint('reporting', __name__, url_prefix='/reporting')

@reporting_bp.route('/', methods=['GET'])
def reporting_page():
    """Render a simple test page."""
    return "Reporting Page - Basic version to verify routing"