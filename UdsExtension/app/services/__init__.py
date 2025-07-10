# Comment out any circular imports until all modules are properly defined
# Import service classes one by one to avoid circular imports
from app.services.substance_service import SubstanceService
# Other imports can be uncommented once the basic app is running
# from app.services.patient_service import PatientService
# from app.services.results_service import ResultsService