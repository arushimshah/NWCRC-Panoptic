import json
from flask import current_app
from app.db.database import get_pm360_cursor

class PatientService:
    """
    Service for patient-related operations, including patient matching and retrieving patient information.
    """
    
    @staticmethod
    def find_screen_matches(patient_initials, birth_year_digits):
        """
        Find patients matching the provided identifiers for SCREEN test type.
        
        For SCREEN type: Match against patients based on initials and birth year
        
        Args:
            patient_initials: Patient's initials (e.g., 'JD')
            birth_year_digits: Last two digits of birth year (e.g., '80')
            
        Returns:
            List of dictionaries containing patient details for matches
        """
        cursor = get_pm360_cursor()
        
        # Simplified query that doesn't rely on appointment-related columns
        query = """
        SELECT 
            p.PatientId,
            p.FirstName,
            p.LastName,
            p.DateOfBirth
        FROM 
            Patient p
        WHERE 
            LEFT(p.FirstName, 1) + LEFT(p.LastName, 1) = ?
            AND RIGHT(YEAR(p.DateOfBirth), 2) = ?
        """
        
        cursor.execute(query, (patient_initials, birth_year_digits))
        
        matches = []
        for row in cursor.fetchall():
            matches.append({
                'patient_id': row.PatientId,
                'first_name': row.FirstName,
                'last_name': row.LastName,
                'date_of_birth': row.DateOfBirth.strftime('%Y-%m-%d')
            })
        
        return matches
    
    @staticmethod
    def find_protocol_matches(patient_initials, birth_year_digits, protocol_id):
        """
        Find patients matching the provided identifiers for PROTOCOL test type.
        
        For PROTOCOL type: Match against patients based on initials and birth year
        
        Args:
            patient_initials: Patient's initials (e.g., 'JD')
            birth_year_digits: Last two digits of birth year (e.g., '80')
            protocol_id: ID of the selected protocol
            
        Returns:
            List of dictionaries containing patient details for matches
        """
        cursor = get_pm360_cursor()
        
        # Simplified query that doesn't rely on protocol-related columns
        query = """
        SELECT 
            p.PatientId,
            p.FirstName,
            p.LastName,
            p.DateOfBirth
        FROM 
            Patient p
        WHERE 
            LEFT(p.FirstName, 1) + LEFT(p.LastName, 1) = ?
            AND RIGHT(YEAR(p.DateOfBirth), 2) = ?
        """
        
        cursor.execute(query, (patient_initials, birth_year_digits))
        
        matches = []
        for row in cursor.fetchall():
            matches.append({
                'patient_id': row.PatientId,
                'first_name': row.FirstName,
                'last_name': row.LastName,
                'date_of_birth': row.DateOfBirth.strftime('%Y-%m-%d'),
                'protocol_id': protocol_id  # Use the provided protocol_id parameter
            })
        
        return matches
    
    @staticmethod
    def get_active_protocols():
        """
        Get a list of active protocols for the dropdown in the PROTOCOL test type interface.
        
        Returns:
            List of dictionaries containing protocol ID and name
        """
        # Return mock protocols for development/testing since the actual table structure is unknown
        protocols = [
            {'id': 1, 'name': 'ABCD - Alzheimer\'s Biomarker Characterization'},
            {'id': 2, 'name': 'LXBD - Lexicon Biomarker Discovery'},
            {'id': 3, 'name': 'MDPD - Mood Disorder Protocol'},
            {'id': 4, 'name': 'NRTX - Neurotropic Exploration'},
            {'id': 5, 'name': 'PTEN - Parkinson\'s Therapeutic Exploration'}
        ]
        
        return protocols
    
    @staticmethod
    def get_patient_details(patient_id):
        """
        Get detailed information for a specific patient.
        
        Args:
            patient_id: ID of the patient
            
        Returns:
            Dictionary containing patient details or None if not found
        """
        cursor = get_pm360_cursor()
        
        query = """
        SELECT 
            PatientId,
            FirstName,
            LastName,
            DateOfBirth,
            Gender
        FROM 
            Patient
        WHERE 
            PatientId = ?
        """
        
        cursor.execute(query, (patient_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        return {
            'patient_id': row.PatientId,
            'first_name': row.FirstName,
            'last_name': row.LastName,
            'date_of_birth': row.DateOfBirth.strftime('%Y-%m-%d'),
            'gender': row.Gender
        }
