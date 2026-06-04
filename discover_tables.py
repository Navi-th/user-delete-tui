#!/usr/bin/env python3
"""
Discover all tables and columns that might contain user/learner references
"""
import os
import json
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

def get_client():
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    return create_client(url, key)

def main():
    client = get_client()
    
    # Get the OpenAPI spec to discover tables
    import httpx
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    
    response = httpx.get(
        f"{url}/rest/v1/",
        headers={"apikey": key}
    )
    
    spec = response.json()
    definitions = spec.get("definitions", {})
    
    # Look for columns that might reference users/learners
    user_columns = ["user_id", "learner_id", "id", "student_id", "candidate_id", 
                    "recipient_id", "sender_id", "creator_id", "created_by",
                    "educator_id", "teacher_id", "faculty_id", "recruiter_id"]
    
    table_mappings = {}
    
    for table_name, schema in definitions.items():
        properties = schema.get("properties", {})
        
        for col_name in properties.keys():
            # Check if this column might reference a user
            if any(keyword in col_name.lower() for keyword in user_columns):
                if table_name not in table_mappings:
                    table_mappings[table_name] = []
                table_mappings[table_name].append(col_name)
    
    print("# Discovered tables with potential user references:")
    print("TABLE_USER_COL = {")
    
    # Sort by table name and prioritize common columns
    priority_cols = {"id": 0, "learner_id": 1, "user_id": 2, "student_id": 3}
    
    for table in sorted(table_mappings.keys()):
        cols = table_mappings[table]
        # Pick the best column (prioritize id, learner_id, user_id)
        best_col = min(cols, key=lambda c: priority_cols.get(c, 99))
        print(f'    "{table}": "{best_col}",')
    
    print("}")
    print(f"\n# Total tables found: {len(table_mappings)}")

if __name__ == "__main__":
    main()
