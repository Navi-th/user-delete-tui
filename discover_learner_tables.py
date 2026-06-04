#!/usr/bin/env python3
"""
Discover tables that specifically reference learner_id or user_id
"""
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

def get_client():
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    return create_client(url, key)

def main():
    client = get_client()
    
    # Get the OpenAPI spec
    import httpx
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    
    response = httpx.get(
        f"{url}/rest/v1/",
        headers={"apikey": key}
    )
    
    spec = response.json()
    definitions = spec.get("definitions", {})
    
    learner_tables = {}
    user_tables = {}
    
    for table_name, schema in definitions.items():
        properties = schema.get("properties", {})
        col_names = list(properties.keys())
        
        # Check for learner_id
        if "learner_id" in col_names:
            learner_tables[table_name] = "learner_id"
        # Check for user_id  
        elif "user_id" in col_names:
            user_tables[table_name] = "user_id"
        # Check if id column and table is users or learners
        elif "id" in col_names and table_name in ["users", "learners"]:
            if table_name == "users":
                user_tables[table_name] = "id"
            else:
                learner_tables[table_name] = "id"
    
    print("# Tables with learner_id column:")
    print("LEARNER_TABLES = {")
    for table in sorted(learner_tables.keys()):
        print(f'    "{table}": "{learner_tables[table]}",')
    print("}")
    
    print(f"\n# Total learner tables: {len(learner_tables)}")
    
    print("\n# Tables with user_id column:")
    print("USER_TABLES = {")
    for table in sorted(user_tables.keys()):
        print(f'    "{table}": "{user_tables[table]}",')
    print("}")
    
    print(f"\n# Total user tables: {len(user_tables)}")
    
    # Combined mapping
    print("\n# Combined TABLE_USER_COL mapping:")
    print("TABLE_USER_COL = {")
    all_tables = {**learner_tables, **user_tables}
    for table in sorted(all_tables.keys()):
        print(f'    "{table}": "{all_tables[table]}",')
    print("}")
    print(f"\n# Total tables: {len(all_tables)}")

if __name__ == "__main__":
    main()
