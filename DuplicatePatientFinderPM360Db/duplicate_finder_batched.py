from dataclasses import dataclass
from typing import Dict, List, Set, Tuple
import pyodbc
import numpy as np
from concurrent.futures import ProcessPoolExecutor
import time
from datetime import datetime
import pandas as pd
from jellyfish import jaro_winkler_similarity
from ConnectionLoader import ConnectionLoader

conn = ConnectionLoader()
connection_string = pyodbc.connect(conn.get_connection_string())

query = '''
SELECT PatientId, FirstName, MiddleInitial, LastName, PrimaryPhone, Email
FROM Patient
WHERE RowStatus = 'A'
'''

@dataclass
class Patient:
    id: int
    first_name: str
    middle_initial: str
    last_name: str
    phone: str
    email: str
    
    def __post_init__(self):
        self.clean_first = clean_string(self.first_name)
        self.clean_last = clean_string(self.last_name)
        self.clean_middle = clean_string(self.middle_initial)
        self.clean_email = clean_string(self.email)
        self.clean_phone = ''.join(filter(str.isdigit, str(self.phone)))

def clean_string(s: str) -> str:
    return str(s).lower().strip() if s else ""

def compare_batch(args):
    start_idx, end_idx, patient_array, batch_num, total_batches = args
    batch_start_time = time.time()
    results = []
    comparisons = 0
    matches = 0
    
    print(f"\nStarting batch {batch_num}/{total_batches} (patients {start_idx} to {end_idx})")
    
    for i in range(start_idx, end_idx):
        p1 = patient_array[i]
        if (i - start_idx) % 100 == 0:  # Progress every 100 patients
            progress = (i - start_idx) / (end_idx - start_idx) * 100
            elapsed = time.time() - batch_start_time
            print(f"Batch {batch_num}: {progress:.1f}% complete, {comparisons} comparisons, {matches} matches found ({elapsed:.1f}s)")
            
        for j in range(i + 1, len(patient_array)):
            p2 = patient_array[j]
            comparisons += 1
            score = 0
            match_reasons = []
            
            # Quick rejection tests - we'll keep these to improve performance
            # but make them more lenient since we're using a different scoring system
            if not (p1[4] == p2[4] or p1[5] == p2[5] or
                   jaro_winkler_similarity(p1[1], p2[1]) > 0.8):
                continue
            
            # Store similarity checks to avoid recalculating
            first_name_similar = jaro_winkler_similarity(p1[1], p2[1]) > 0.8
            last_name_similar = jaro_winkler_similarity(p1[3], p2[3]) > 0.8
            middle_initial_match = p1[2] and p2[2] and p1[2].lower() == p2[2].lower()
            phone_match = p1[4] and p1[4] == p2[4]
            email_match = p1[5] and p1[5] == p2[5]
            
            # First Name and Last Name similarity (3 points)
            if first_name_similar and last_name_similar:
                score += 3
                match_reasons.append("first_last_name")
            
            # First Name and Middle Initial (1 point)
            if first_name_similar and middle_initial_match:
                score += 1
                match_reasons.append("first_name_middle")
            
            # First Name and Phone Number (2 points)
            if first_name_similar and phone_match:
                score += 2
                match_reasons.append("first_name_phone")
            
            # First Name and Email Address (2 points)
            if first_name_similar and email_match:
                score += 2
                match_reasons.append("first_name_email")
            
            # Last Name and Middle Initial (1 point)
            if last_name_similar and middle_initial_match:
                score += 1
                match_reasons.append("last_name_middle")
            
            # Last Name and Email Address (1 point)
            if last_name_similar and email_match:
                score += 1
                match_reasons.append("last_name_email")
            
            # Last Name and Phone Number (1 point)
            if last_name_similar and phone_match:
                score += 1
                match_reasons.append("last_name_phone")
            
            # Middle Initial and Phone Number (1 point)
            if middle_initial_match and phone_match:
                score += 1
                match_reasons.append("middle_phone")
            
            # Middle Initial and Email Address (1 point)
            if middle_initial_match and email_match:
                score += 1
                match_reasons.append("middle_email")
            
            # Phone Number and Email Address (4 points)
            if phone_match and email_match:
                score += 4
                match_reasons.append("phone_email")
                
            # Keep the same threshold of 2 points for considering a match
            if score >= 2:
                matches += 1
                results.append((p1[0], p2[0], score))
                if score >= 6:  # Adjusted threshold for high-confidence matches
                    print(f"High confidence match found (score {score}): {p1[0]} - {p2[0]} ({', '.join(match_reasons)})")
    
    batch_time = time.time() - batch_start_time
    print(f"\nBatch {batch_num} complete in {batch_time:.1f}s")
    print(f"Processed {comparisons} comparisons")
    print(f"Found {matches} matches")
    return results

def find_duplicates(patients: List[tuple]) -> List[tuple]:
    start_time = time.time()
    print(f"\n[{datetime.now()}] Starting optimized duplicate analysis...")
    
    print("Converting patient data to numpy array...")
    patient_array = np.array([(
        p[0],  # id (not used for comparison)
        clean_string(p[1]),  # first_name
        p[2],   # middle_initial (kept as-is for case-sensitive comparison)
        clean_string(p[3]),  # last_name
        ''.join(filter(str.isdigit, str(p[4]))),  # phone
        clean_string(p[5])   # email
    ) for p in patients], dtype=object)
    
    num_cpus = 8
    batch_size = len(patient_array) // (num_cpus * 4)
    total_batches = (len(patient_array) + batch_size - 1) // batch_size
    
    print(f"\nCreating {total_batches} batches for parallel processing...")
    print(f"Using {num_cpus} CPU cores")
    print(f"Batch size: {batch_size} patients")
    
    batches = [(i, min(i + batch_size, len(patient_array)), 
                patient_array, batch_num + 1, total_batches)
               for batch_num, i in enumerate(range(0, len(patient_array), batch_size))]
    
    with ProcessPoolExecutor(max_workers=num_cpus) as executor:
        batch_results = list(executor.map(compare_batch, batches))
    
    print("\nMerging results from all batches...")
    results = []
    total_matches = 0
    for batch in batch_results:
        batch_matches = len(batch)
        total_matches += batch_matches
        print(f"Adding {batch_matches} matches from batch")
        results.extend(batch)
    
    results.sort(key=lambda x: x[2], reverse=True)
    
    total_time = time.time() - start_time
    print(f"\nAnalysis complete in {total_time:.1f} seconds")
    print(f"Total matches found: {len(results)}")
    
    # Print score distribution
    scores = [r[2] for r in results]
    for score in range(2, 17):
        count = sum(1 for s in scores if s == score)
        print(f"Matches with score {score}: {count}")
    
    return results

if __name__ == '__main__':
    print(f"\n[{datetime.now()}] Connecting to database...")
    connection = pyodbc.connect(connection_string)
    
    print(f"[{datetime.now()}] Loading patient data...")
    df = pd.read_sql(query, connection)
    patients = df.values.tolist()
    print(f"Retrieved {len(patients)} patient records")
    
    duplicates = find_duplicates(patients)
    
    print(f"\n[{datetime.now()}] Writing results to file...")
    with open("duplicate_results.txt", "w") as f:
        f.write(f"Analysis completed at: {datetime.now()}\n")
        f.write(f"Total patients processed: {len(patients)}\n")
        f.write("-" * 50 + "\n")
        f.write("Patient ID | Potential Duplicate ID | Similarity Score\n")
        f.write("-" * 50 + "\n")
        for patient_id, other_id, score in duplicates:
            f.write(f"{patient_id} | {other_id} | {score}\n")
    
    print("Results written to duplicate_results.txt")