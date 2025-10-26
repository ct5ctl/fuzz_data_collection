#!/usr/bin/env python3
"""
Test script for AFLNet data collection functionality.
This script helps verify that the training data is being collected correctly.
"""

import json
import os
import sys
from pathlib import Path

def analyze_training_data(output_dir):
    """Analyze collected training data entries."""
    training_dir = Path(output_dir) / "training_data"
    
    if not training_dir.exists():
        print(f"❌ Training data directory not found: {training_dir}")
        return False
    
    json_files = list(training_dir.glob("entry_*.json"))
    
    if not json_files:
        print(f"❌ No training data entries found in {training_dir}")
        return False
    
    print(f"✅ Found {len(json_files)} training data entries")
    
    # Analyze a few sample entries
    for i, json_file in enumerate(json_files[:3]):  # Analyze first 3 entries
        print(f"\n📄 Analyzing {json_file.name}:")
        
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            print(f"  Entry ID: {data.get('entry_id', 'N/A')}")
            print(f"  Timestamp: {data.get('timestamp', 'N/A')}")
            print(f"  State Count: {data.get('state_count', 'N/A')}")
            print(f"  State Sequence: {data.get('state_sequence', [])}")
            
            # Check interesting seed
            interesting_seed = data.get('interesting_seed', {})
            print(f"  Interesting Seed Length: {interesting_seed.get('length', 0)}")
            print(f"  Interesting Seed Data: {interesting_seed.get('data', '')[:50]}...")
            
            # Check selected seed
            selected_seed = data.get('selected_seed', {})
            print(f"  Selected Seed Length: {selected_seed.get('length', 0)}")
            print(f"  Selected Seed Data: {selected_seed.get('data', '')[:50]}...")
            
            # Check responses
            interesting_response = data.get('interesting_response', {})
            print(f"  Interesting Response Length: {interesting_response.get('length', 0)}")
            print(f"  Interesting Response Data: {interesting_response.get('data', '')[:50]}...")
            
            selected_response = data.get('selected_response', {})
            print(f"  Selected Response Length: {selected_response.get('length', 0)}")
            print(f"  Selected Response Data: {selected_response.get('data', '')[:50]}...")
            
        except Exception as e:
            print(f"  ❌ Error reading {json_file}: {e}")
    
    return True

def create_sample_usage_script():
    """Create a sample script showing how to use the collected data."""
    script_content = '''#!/usr/bin/env python3
"""
Sample script to process AFLNet training data for ML model training.
"""

import json
import numpy as np
from pathlib import Path

def load_training_data(data_dir):
    """Load all training data entries from the directory."""
    training_dir = Path(data_dir) / "training_data"
    entries = []
    
    for json_file in training_dir.glob("entry_*.json"):
        with open(json_file, 'r') as f:
            data = json.load(f)
            entries.append(data)
    
    return entries

def process_for_ml(entries):
    """Process training data for machine learning model training."""
    processed_data = []
    
    for entry in entries:
        # Extract features
        state_sequence = np.array(entry['state_sequence'])
        state_count = entry['state_count']
        
        # Convert hex data to bytes
        interesting_seed = bytes.fromhex(entry['interesting_seed']['data'])
        selected_seed = bytes.fromhex(entry['selected_seed']['data'])
        interesting_response = bytes.fromhex(entry['interesting_response']['data'])
        selected_response = bytes.fromhex(entry['selected_response']['data'])
        
        # Create training sample
        sample = {
            'state_sequence': state_sequence,
            'state_count': state_count,
            'interesting_seed': interesting_seed,
            'selected_seed': selected_seed,
            'interesting_response': interesting_response,
            'selected_response': selected_response,
            'timestamp': entry['timestamp']
        }
        
        processed_data.append(sample)
    
    return processed_data

def main():
    """Main function to demonstrate data processing."""
    if len(sys.argv) != 2:
        print("Usage: python3 process_training_data.py <aflnet_output_dir>")
        sys.exit(1)
    
    output_dir = sys.argv[1]
    entries = load_training_data(output_dir)
    
    print(f"Loaded {len(entries)} training entries")
    
    processed_data = process_for_ml(entries)
    
    print(f"Processed {len(processed_data)} samples for ML training")
    
    # Example: Print statistics
    state_counts = [entry['state_count'] for entry in entries]
    print(f"State count statistics:")
    print(f"  Min: {min(state_counts)}")
    print(f"  Max: {max(state_counts)}")
    print(f"  Mean: {np.mean(state_counts):.2f}")

if __name__ == "__main__":
    main()
'''
    
    with open("process_training_data.py", "w") as f:
        f.write(script_content)
    
    print("✅ Created sample data processing script: process_training_data.py")

def main():
    """Main function."""
    if len(sys.argv) != 2:
        print("Usage: python3 test_data_collection.py <aflnet_output_dir>")
        print("Example: python3 test_data_collection.py /path/to/aflnet/output")
        sys.exit(1)
    
    output_dir = sys.argv[1]
    
    print("🔍 AFLNet Data Collection Test")
    print("=" * 40)
    
    if not os.path.exists(output_dir):
        print(f"❌ Output directory does not exist: {output_dir}")
        sys.exit(1)
    
    success = analyze_training_data(output_dir)
    
    if success:
        print("\n✅ Data collection appears to be working correctly!")
        create_sample_usage_script()
    else:
        print("\n❌ Data collection may not be working properly.")
        print("Make sure AFLNet is running and generating interesting seeds.")
    
    print("\n📝 Next steps:")
    print("1. Run AFLNet with your target server")
    print("2. Wait for interesting seeds to be discovered")
    print("3. Check the training_data directory for collected entries")
    print("4. Use process_training_data.py to process the data for ML training")

if __name__ == "__main__":
    main()
