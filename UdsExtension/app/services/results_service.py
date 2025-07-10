import json
from datetime import datetime
from flask import current_app
from app.db.database import get_pm360_cursor, get_sqlite_session
from app.models.models import UnmatchedTest, MultipleMatchTest, TestLog
from app.services.substance_service import SubstanceService

class ResultsService:
    """
    Service for handling test result operations, including saving results to the appropriate
    databases and resolving matches.
    """
    
    @staticmethod
    def process_test_results(patient_initials, birth_year_digits, test_type, substance_results, protocol_id=None):
        """
        Process test results by finding patient matches and saving the results.
        
        Args:
            patient_initials: Patient's initials (e.g., 'JD')
            birth_year_digits: Last two digits of birth year (e.g., '80')
            test_type: Test type ('SCREEN' or 'PROTOCOL')
            substance_results: Dictionary with substance codes as keys and boolean results as values
            protocol_id: ID of the protocol if test_type is 'PROTOCOL'
            
        Returns:
            Tuple (status, message, data) where:
            - status: 'exact_match', 'multiple_matches', 'no_match'
            - message: Message describing the result
            - data: Additional data (e.g., patient details for exact match, potential matches for multiple matches)
        """
        from app.services.patient_service import PatientService
        
        # Format substance results for storage
        formatted_results = SubstanceService.format_test_results(substance_results)
        positive_count = SubstanceService.count_positive_results(substance_results)
        
        # Find patient matches based on test type
        if test_type == 'SCREEN':
            matches = PatientService.find_screen_matches(patient_initials, birth_year_digits)
        else:  # PROTOCOL
            if not protocol_id:
                return ('error', 'Protocol ID is required for PROTOCOL test type', None)
            matches = PatientService.find_protocol_matches(patient_initials, birth_year_digits, protocol_id)
        
        # Process based on number of matches
        if len(matches) == 0:
            # No matches found - store in UnmatchedTest table
            return ResultsService._handle_no_match(
                patient_initials, birth_year_digits, test_type, formatted_results, 
                positive_count, protocol_id
            )
        elif len(matches) == 1:
            # Exact match found - write to PatientNote table
            return ResultsService._handle_exact_match(
                matches[0], test_type, formatted_results, positive_count, protocol_id
            )
        else:
            # Multiple matches found - store in MultipleMatchTest table
            return ResultsService._handle_multiple_matches(
                matches, patient_initials, birth_year_digits, test_type, 
                formatted_results, positive_count, protocol_id
            )
    
    @staticmethod
    def _handle_no_match(patient_initials, birth_year_digits, test_type, formatted_results, positive_count, protocol_id=None):
        """
        Handle case where no patient match is found.
        Store in UnmatchedTest table for later resolution.
        """
        session = get_sqlite_session()
        
        # Create unmatched test record
        unmatched_test = UnmatchedTest(
            patient_initials=patient_initials,
            birth_year_digits=birth_year_digits,
            test_type=test_type,
            protocol_id=protocol_id,
            test_results=formatted_results,
            positive_count=positive_count,
            status='pending'
        )
        
        session.add(unmatched_test)
        session.commit()
        
        # Create test log for reporting
        test_log = TestLog(
            patient_id=None,
            patient_initials=patient_initials,
            birth_year_digits=birth_year_digits,
            test_type=test_type,
            protocol_id=protocol_id,
            test_results=formatted_results,
            positive_count=positive_count,
            status='unmatched',
            unmatched_test_id=unmatched_test.id
        )
        
        session.add(test_log)
        session.commit()
        
        return (
            'no_match', 
            f"No patient matches found for {patient_initials}-{birth_year_digits}. Test saved for later resolution.", 
            {'unmatched_test_id': unmatched_test.id}
        )
    
    @staticmethod
    def _handle_exact_match(patient_match, test_type, formatted_results, positive_count, protocol_id=None):
        """
        Handle case where exactly one patient match is found.
        Write results directly to the PatientNote table.
        """
        cursor = get_pm360_cursor()
        session = get_sqlite_session()
        
        # Format results for PatientNote
        formatted_note = SubstanceService.format_for_patient_note(formatted_results)
        patient_id = patient_match['patient_id']
        
        # Get TouchPointId for UDS Results
        query_touchpoint = """
        SELECT TouchPointId FROM TouchPoint WHERE TouchPointName = 'UDS Results'
        """
        cursor.execute(query_touchpoint)
        row = cursor.fetchone()
        if not row:
            # If TouchPoint doesn't exist, create it
            query_create_touchpoint = """
            INSERT INTO TouchPoint (TouchPointName, IsActive)
            VALUES ('UDS Results', 1);
            SELECT SCOPE_IDENTITY();
            """
            cursor.execute(query_create_touchpoint)
            touchpoint_id = cursor.fetchone()[0]
        else:
            touchpoint_id = row.TouchPointId
        
        # Write to PatientNote
        query_insert_note = """
        INSERT INTO PatientNote (
            PatientId, TouchPointId, Note, IsActive, 
            CreatedBy, CreatedDate, ModifiedBy, ModifiedDate
        )
        VALUES (?, ?, ?, 1, 'UDS System', GETDATE(), 'UDS System', GETDATE())
        """
        cursor.execute(query_insert_note, (patient_id, touchpoint_id, formatted_note))
        cursor.commit()
        
        # Create test log for reporting
        test_log = TestLog(
            patient_id=patient_id,
            patient_initials=patient_match.get('first_name', '')[0] + patient_match.get('last_name', '')[0],
            birth_year_digits=patient_match.get('date_of_birth', '')[-2:],
            test_type=test_type,
            protocol_id=protocol_id,
            test_results=formatted_results,
            positive_count=positive_count,
            status='immediate_match'
        )
        
        session.add(test_log)
        session.commit()
        
        return (
            'exact_match',
            f"Test results successfully saved for patient {patient_match.get('first_name', '')} {patient_match.get('last_name', '')}.",
            {'patient': patient_match}
        )
    
    @staticmethod
    def _handle_multiple_matches(matches, patient_initials, birth_year_digits, test_type, formatted_results, positive_count, protocol_id=None):
        """
        Handle case where multiple patient matches are found.
        Store in MultipleMatchTest table for later resolution.
        """
        session = get_sqlite_session()
        
        # Format potential matches for storage
        potential_matches_json = json.dumps([match['patient_id'] for match in matches])
        
        # Create multiple match test record
        multiple_match = MultipleMatchTest(
            patient_initials=patient_initials,
            birth_year_digits=birth_year_digits,
            test_type=test_type,
            protocol_id=protocol_id,
            test_results=formatted_results,
            positive_count=positive_count,
            potential_matches=potential_matches_json,
            status='pending'
        )
        
        session.add(multiple_match)
        session.commit()
        
        # Create test log for reporting
        test_log = TestLog(
            patient_id=None,
            patient_initials=patient_initials,
            birth_year_digits=birth_year_digits,
            test_type=test_type,
            protocol_id=protocol_id,
            test_results=formatted_results,
            positive_count=positive_count,
            status='multiple_matches',
            multiple_match_test_id=multiple_match.id
        )
        
        session.add(test_log)
        session.commit()
        
        return (
            'multiple_matches',
            f"Multiple patient matches found ({len(matches)}). Please select the correct patient.",
            {'multiple_match_id': multiple_match.id, 'matches': matches}
        )
    
    @staticmethod
    def resolve_multiple_match(multiple_match_id, selected_patient_id):
        """
        Resolve a multiple match by selecting the correct patient.
        
        Args:
            multiple_match_id: ID of the MultipleMatchTest record
            selected_patient_id: ID of the selected patient
            
        Returns:
            Tuple (success, message)
        """
        session = get_sqlite_session()
        
        # Get the multiple match record
        multiple_match = session.query(MultipleMatchTest).get(multiple_match_id)
        if not multiple_match:
            return (False, f"Multiple match record with ID {multiple_match_id} not found.")
        
        # Check if patient ID is in potential matches
        potential_matches = json.loads(multiple_match.potential_matches)
        if selected_patient_id not in potential_matches:
            return (False, f"Selected patient ID is not in the list of potential matches.")
        
        # Update the multiple match record
        multiple_match.status = 'resolved'
        multiple_match.resolved_patient_id = selected_patient_id
        session.commit()
        
        # Write to PatientNote
        cursor = get_pm360_cursor()
        
        # Format results for PatientNote
        formatted_note = SubstanceService.format_for_patient_note(multiple_match.test_results)
        
        # Get TouchPointId for UDS Results
        query_touchpoint = """
        SELECT TouchPointId FROM TouchPoint WHERE TouchPointName = 'UDS Results'
        """
        cursor.execute(query_touchpoint)
        row = cursor.fetchone()
        touchpoint_id = row.TouchPointId if row else None
        
        if not touchpoint_id:
            # If TouchPoint doesn't exist, create it
            query_create_touchpoint = """
            INSERT INTO TouchPoint (TouchPointName, IsActive)
            VALUES ('UDS Results', 1);
            SELECT SCOPE_IDENTITY();
            """
            cursor.execute(query_create_touchpoint)
            touchpoint_id = cursor.fetchone()[0]
        
        # Write to PatientNote
        query_insert_note = """
        INSERT INTO PatientNote (
            PatientId, TouchPointId, Note, IsActive, 
            CreatedBy, CreatedDate, ModifiedBy, ModifiedDate
        )
        VALUES (?, ?, ?, 1, 'UDS System', GETDATE(), 'UDS System', GETDATE())
        """
        cursor.execute(query_insert_note, (selected_patient_id, touchpoint_id, formatted_note))
        cursor.commit()
        
        # Update test log
        test_log = session.query(TestLog).filter_by(multiple_match_test_id=multiple_match_id).first()
        if test_log:
            test_log.status = 'resolved'
            test_log.patient_id = selected_patient_id
            session.commit()
        
        return (True, f"Multiple match successfully resolved and test results saved.")
    
    @staticmethod
    def resolve_unmatched_test(unmatched_test_id, patient_id):
        """
        Resolve an unmatched test by assigning it to a patient.
        
        Args:
            unmatched_test_id: ID of the UnmatchedTest record
            patient_id: ID of the patient to assign the test to
            
        Returns:
            Tuple (success, message)
        """
        session = get_sqlite_session()
        
        # Get the unmatched test record
        unmatched_test = session.query(UnmatchedTest).get(unmatched_test_id)
        if not unmatched_test:
            return (False, f"Unmatched test record with ID {unmatched_test_id} not found.")
        
        # Update the unmatched test record
        unmatched_test.status = 'resolved'
        session.commit()
        
        # Write to PatientNote
        cursor = get_pm360_cursor()
        
        # Format results for PatientNote
        formatted_note = SubstanceService.format_for_patient_note(unmatched_test.test_results)
        
        # Get TouchPointId for UDS Results
        query_touchpoint = """
        SELECT TouchPointId FROM TouchPoint WHERE TouchPointName = 'UDS Results'
        """
        cursor.execute(query_touchpoint)
        row = cursor.fetchone()
        touchpoint_id = row.TouchPointId if row else None
        
        if not touchpoint_id:
            # If TouchPoint doesn't exist, create it
            query_create_touchpoint = """
            INSERT INTO TouchPoint (TouchPointName, IsActive)
            VALUES ('UDS Results', 1);
            SELECT SCOPE_IDENTITY();
            """
            cursor.execute(query_create_touchpoint)
            touchpoint_id = cursor.fetchone()[0]
        
        # Write to PatientNote
        query_insert_note = """
        INSERT INTO PatientNote (
            PatientId, TouchPointId, Note, IsActive, 
            CreatedBy, CreatedDate, ModifiedBy, ModifiedDate
        )
        VALUES (?, ?, ?, 1, 'UDS System', GETDATE(), 'UDS System', GETDATE())
        """
        cursor.execute(query_insert_note, (patient_id, touchpoint_id, formatted_note))
        cursor.commit()
        
        # Update test log
        test_log = session.query(TestLog).filter_by(unmatched_test_id=unmatched_test_id).first()
        if test_log:
            test_log.status = 'resolved'
            test_log.patient_id = patient_id
            session.commit()
        
        return (True, f"Unmatched test successfully resolved and assigned to patient ID {patient_id}.")
    
    @staticmethod
    def get_test_statistics(start_date=None, end_date=None):
        """
        Get statistics for tests in a given date range.
        
        Args:
            start_date: Start date for reporting (defaults to 30 days ago)
            end_date: End date for reporting (defaults to today)
            
        Returns:
            Dictionary with test statistics
        """
        session = get_sqlite_session()
        
        if not start_date:
            start_date = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0) - datetime.timedelta(days=30)
        if not end_date:
            end_date = datetime.utcnow().replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Query for basic statistics
        query = session.query(TestLog).filter(
            TestLog.created_at.between(start_date, end_date)
        )
        
        total_tests = query.count()
        positive_tests = query.filter(TestLog.positive_count > 0).count()
        negative_tests = total_tests - positive_tests
        
        # Query for status breakdown
        immediate_matches = query.filter(TestLog.status == 'immediate_match').count()
        unmatched = query.filter(TestLog.status == 'unmatched').count()
        multiple_matches = query.filter(TestLog.status == 'multiple_matches').count()
        resolved = query.filter(TestLog.status == 'resolved').count()
        
        # Query for substance breakdown
        substance_breakdown = {}
        for substance in SubstanceService.get_substance_list():
            # This is a more complex query that would require parsing JSON
            # For simplicity, we'll estimate based on existing counts
            substance_breakdown[substance] = {'positive': 0, 'negative': 0}
        
        # Loop through tests to count substances by parsing JSON
        tests = query.all()
        for test in tests:
            results = SubstanceService.parse_test_results(test.test_results)
            for substance, result in results.items():
                if substance in substance_breakdown:
                    if result:
                        substance_breakdown[substance]['positive'] += 1
                    else:
                        substance_breakdown[substance]['negative'] += 1
        
        return {
            'total_tests': total_tests,
            'positive_tests': positive_tests,
            'negative_tests': negative_tests,
            'status_breakdown': {
                'immediate_matches': immediate_matches,
                'unmatched': unmatched,
                'multiple_matches': multiple_matches,
                'resolved': resolved
            },
            'substance_breakdown': substance_breakdown,
            'date_range': {
                'start_date': start_date,
                'end_date': end_date
            }
        }
