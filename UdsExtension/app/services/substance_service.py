import json
from flask import current_app

class SubstanceService:
    """
    Service for handling substance-related operations, including
    retrieving the list of substances and formatting test results.
    """
    
    @staticmethod
    def get_substance_list():
        """
        Get the list of substances for UDS testing.
        Returns the default list from configuration or a customized list if available.
        """
        return current_app.config.get('DEFAULT_SUBSTANCES', [
            'MET', 'MOP', 'MTD', 'OXY', 'PCP', 'THC', 
            'AMP', 'BAR', 'BUP', 'BZO', 'COC', 'MDMA'
        ])
    
    @staticmethod
    def format_test_results(substance_results):
        """
        Format the test results into a JSON string for storage.
        
        Args:
            substance_results: Dictionary with substance codes as keys and boolean results as values
                               e.g., {'MET': True, 'MOP': False, ...}
        
        Returns:
            JSON string representation of the results
        """
        return json.dumps(substance_results)
    
    @staticmethod
    def parse_test_results(results_json):
        """
        Parse the JSON string of test results back into a dictionary.
        
        Args:
            results_json: JSON string representation of the results
            
        Returns:
            Dictionary with substance codes as keys and boolean results as values
        """
        if not results_json:
            return {}
        
        try:
            return json.loads(results_json)
        except json.JSONDecodeError:
            current_app.logger.error(f"Failed to parse test results JSON: {results_json}")
            return {}
    
    @staticmethod
    def count_positive_results(substance_results):
        """
        Count the number of positive test results.
        
        Args:
            substance_results: Dictionary with substance codes as keys and boolean results as values
                              or a JSON string representation of such a dictionary
                              
        Returns:
            Number of positive results (substances that tested positive)
        """
        if isinstance(substance_results, str):
            substance_results = SubstanceService.parse_test_results(substance_results)
            
        return sum(1 for result in substance_results.values() if result)
    
    @staticmethod
    def format_for_patient_note(substance_results):
        """
        Format the test results for storage in the PatientNote table.
        
        Args:
            substance_results: Dictionary with substance codes as keys and boolean results as values
                              or a JSON string representation of such a dictionary
                              
        Returns:
            Formatted string listing positive substances, e.g., "Positive: MET, THC, COC"
        """
        if isinstance(substance_results, str):
            substance_results = SubstanceService.parse_test_results(substance_results)
            
        positive_substances = [substance for substance, result in substance_results.items() if result]
        
        if not positive_substances:
            return "All tests negative"
        
        return f"Positive: {', '.join(positive_substances)}"
        
    @staticmethod
    def get_positive_substances(substance_results):
        """
        Get a list of substances that tested positive.
        
        Args:
            substance_results: Dictionary with substance codes as keys and boolean results as values
                              or a JSON string representation of such a dictionary
        
        Returns:
            List of substance codes that tested positive
        """
        if isinstance(substance_results, str):
            substance_results = SubstanceService.parse_test_results(substance_results)
            
        return [substance for substance, result in substance_results.items() if result]
        
    @staticmethod
    def get_substance_model_from_results(result_dict):
        """
        Convert the dictionary of substance results into a model update dictionary
        that includes the positive_count value.
        
        Args:
            result_dict: Dictionary with substance codes as keys and boolean results as values
                       
        Returns:
            Dictionary with 'test_results' and 'positive_count' keys for updating models
        """
        formatted_results = SubstanceService.format_test_results(result_dict)
        positive_count = SubstanceService.count_positive_results(result_dict)
        
        return {
            'test_results': formatted_results,
            'positive_count': positive_count
        }