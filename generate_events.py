
import duckdb # Keep it if we need it for something else, or remove if unused. User said "without going through duckdb".
# Actually, I'll remove duckdb import if not used, but wait, the prompt says "without going through duckdb to insert".
# I'll keep duckdb import only if I need it for verification or other parts, but for generation I'll drop it.
# Wait, `db.py` uses duckdb, removing it here is fine.
import pyarrow as pa
import pyarrow.parquet as pq
from pathlib import Path
import random
import json
import datetime
import multiprocessing
import time

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
EVENTS_PATH = DATA_DIR / "events.parquet"

CITIES = [
    'Berlin', 'London', 'New York', 'Tokyo', 'Paris', 
    'Singapore', 'San Francisco', 'Toronto', 'Sydney', 'Mumbai'
]

EVENT_IDS = [f"evt_{i}" for i in range(1, 51)]

def generate_chunk(num_rows):
    """
    Generates a list of dictionaries for a chunk of rows.
    """
    # Re-seed random avoids identical chunks if processes start same time/state
    random.seed(time.time_ns() % 10000000 + multiprocessing.current_process().pid)
    
    data = {
        'user_id': [],
        'event_time': [],
        'event_name': [],
        'event_id': [],
        'location': [],
        'source': [],
        'status': [],
        'details': []
    }
    
    start_date = datetime.datetime(2023, 1, 1)
    
    # Pre-generate some constants to avoid lookups
    # Actually, for 100k rows, straightforward loop is fine.
    
    for _ in range(num_rows):
        data['user_id'].append(random.randint(1, 100))
        data['event_time'].append(start_date + datetime.timedelta(days=random.random() * 30))
        data['event_name'].append('payment_processed')
        data['event_id'].append(random.choice(EVENT_IDS))
        data['location'].append(random.choice(CITIES))
        data['source'].append('checkout-service')
        data['status'].append(200)
        data['details'].append(json.dumps({
            "amount": round(random.uniform(10.0, 500.0), 2), 
            "currency": "USD", 
            "card_last_4": f"{random.randint(1000, 9999)}", 
            "order_id": f"ord_{random.randint(100, 999)}"
        }))
        
    return data

def generate_data():
    total_rows = 100_000
    num_processes = multiprocessing.cpu_count() or 4
    chunk_size = total_rows // num_processes
    
    chunks = [chunk_size] * num_processes
    remainder = total_rows - sum(chunks)
    if remainder:
        chunks[-1] += remainder
    
    print(f"Generating {total_rows} rows using {num_processes} processes...")
    start_time = time.time()
    
    with multiprocessing.Pool(processes=num_processes) as pool:
        results = pool.map(generate_chunk, chunks)
    
    generation_time = time.time() - start_time
    print(f"Generation took {generation_time:.2f} seconds.")

    print(f"Combining results and writing to {EVENTS_PATH}...")
    
    # Combine columnar data from chunks
    final_data = {
        'user_id': [],
        'event_time': [],
        'event_name': [],
        'event_id': [],
        'location': [],
        'source': [],
        'status': [],
        'details': []
    }
    
    # Inefficient to copy lists, but for 100k it's negligible. 
    # Better: Create a Table from each chunk and concatenate Tables.
    
    tables = []
    schema = pa.schema([
        ('user_id', pa.int32()),
        ('event_time', pa.timestamp('us')),
        ('event_name', pa.string()),
        ('event_id', pa.string()),
        ('location', pa.string()),
        ('source', pa.string()),
        ('status', pa.int32()),
        ('details', pa.string())
    ])

    for chunk in results:
        table = pa.Table.from_pydict(chunk, schema=schema)
        tables.append(table)
        
    final_table = pa.concat_tables(tables)
    
    write_start = time.time()
    pq.write_table(final_table, EVENTS_PATH)
    write_time = time.time() - write_start
    
    print(f"Writing took {write_time:.2f} seconds.")
    print("Done!")

if __name__ == "__main__":
    start = time.time()
    generate_data()
    print(f"Total time: {time.time() - start:.2f} seconds.")
