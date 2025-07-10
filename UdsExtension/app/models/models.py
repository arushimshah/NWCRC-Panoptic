from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

# Create a new SQLAlchemy instance for models
db = SQLAlchemy()

class UnmatchedTest(db.Model):
    """
    Model for storing unmatched test results temporarily until they can be
    resolved and written to the PM360Db database.
    """
    __tablename__ = 'unmatched_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_initials = db.Column(db.String(5), nullable=False)
    birth_year_digits = db.Column(db.String(2), nullable=False)
    test_type = db.Column(db.String(10), nullable=False)  # SCREEN or PROTOCOL
    protocol_id = db.Column(db.Integer, nullable=True)    # Only for PROTOCOL tests
    
    # Test results stored as a JSON string of substance:result pairs
    test_results = db.Column(db.Text, nullable=False)
    
    # Count of positive results for easier querying
    positive_count = db.Column(db.Integer, nullable=False, default=0)
    
    # Status tracking
    status = db.Column(db.String(20), default='pending')  # pending, resolved, error
    error_message = db.Column(db.Text, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<UnmatchedTest {self.patient_initials}-{self.birth_year_digits} ({self.test_type})>"


class MultipleMatchTest(db.Model):
    """
    Model for storing test results that have multiple potential patient matches.
    These need to be resolved by a human operator.
    """
    __tablename__ = 'multiple_match_tests'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_initials = db.Column(db.String(5), nullable=False)
    birth_year_digits = db.Column(db.String(2), nullable=False)
    test_type = db.Column(db.String(10), nullable=False)  # SCREEN or PROTOCOL
    protocol_id = db.Column(db.Integer, nullable=True)    # Only for PROTOCOL tests
    
    # Test results stored as a JSON string of substance:result pairs
    test_results = db.Column(db.Text, nullable=False)
    
    # Count of positive results for easier querying
    positive_count = db.Column(db.Integer, nullable=False, default=0)
    
    # Potential matches stored as a JSON array of patient IDs
    potential_matches = db.Column(db.Text, nullable=False)
    
    # Status tracking
    status = db.Column(db.String(20), default='pending')  # pending, resolved, error
    resolved_patient_id = db.Column(db.Integer, nullable=True)  # The ID of the patient once resolved
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<MultipleMatchTest {self.id} - {self.patient_initials}-{self.birth_year_digits}>"


class TestLog(db.Model):
    """
    Model for logging all test results for reporting purposes,
    regardless of whether they were successfully matched immediately or not.
    """
    __tablename__ = 'test_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, nullable=True)  # Can be null for unmatched tests
    patient_initials = db.Column(db.String(5), nullable=False)
    birth_year_digits = db.Column(db.String(2), nullable=False)
    test_type = db.Column(db.String(10), nullable=False)  # SCREEN or PROTOCOL
    protocol_id = db.Column(db.Integer, nullable=True)    # Only for PROTOCOL tests
    
    # Test results stored as a JSON string of substance:result pairs
    test_results = db.Column(db.Text, nullable=False)
    
    # Number of positive results
    positive_count = db.Column(db.Integer, nullable=False, default=0)
    
    # Processing status
    status = db.Column(db.String(20), nullable=False)  # immediate_match, resolved, unmatched
    
    # Reference to other tables if applicable
    unmatched_test_id = db.Column(db.Integer, nullable=True)
    multiple_match_test_id = db.Column(db.Integer, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<TestLog {self.id} - Patient {self.patient_id or 'Unknown'}>"
