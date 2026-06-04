#!/usr/bin/env python3
"""
Complete user deletion script - handles both users and learners tables
Finds related records by email and deletes from all tables
"""
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

def get_client():
    url = os.environ.get("SUPABASE_URL", "")
    key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    return create_client(url, key)

def find_user_by_email(client, email):
    """Find both user and learner IDs for an email"""
    user = None
    learner = None
    
    # Check users table
    try:
        result = client.table("users").select("id,email").eq("email", email).execute()
        if result.data:
            user = result.data[0]
    except Exception as e:
        print(f"Error checking users: {e}")
    
    # Check learners table
    try:
        result = client.table("learners").select("id,email").eq("email", email).execute()
        if result.data:
            learner = result.data[0]
    except Exception as e:
        print(f"Error checking learners: {e}")
    
    return user, learner

def count_records(client, table, column, id_value):
    """Count records in a table for a given ID"""
    try:
        result = client.table(table).select("*", count="exact").eq(column, id_value).execute()
        return result.count or 0
    except:
        return 0

def delete_records(client, table, column, id_value):
    """Delete all records from a table for a given ID"""
    try:
        result = client.table(table).delete().eq(column, id_value).execute()
        return len(result.data) if result.data else 0
    except Exception as e:
        print(f"  ✗ Error deleting from {table}: {e}")
        return 0

def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python delete_complete_user.py <email>")
        print("Example: python delete_complete_user.py foyef28951@fixscal.com")
        sys.exit(1)
    
    email = sys.argv[1]
    client = get_client()
    
    print(f"🔍 Searching for user: {email}")
    user, learner = find_user_by_email(client, email)
    
    if not user and not learner:
        print(f"❌ No user or learner found with email: {email}")
        sys.exit(1)
    
    if user:
        print(f"✓ Found user record: {user['id']}")
    if learner:
        print(f"✓ Found learner record: {learner['id']}")
    
    # Tables with user_id
    user_tables = [
        "addon_events", "college_lecturers", "college_lecturers_backup",
        "document_access_history", "event_registrations", "faculty_with_user_data",
        "license_assignments", "recruiters", "school_educators",
        "subscription_cache", "subscription_migrations", "user_entitlements",
        "user_login_history", "user_profiles", "user_sessions",
        "user_settings", "user_state_history"
    ]
    
    # Tables with learner_id
    learner_tables = [
        "adaptive_aptitude_results", "adaptive_aptitude_sessions", "ai_evaluations",
        "applied_jobs", "attendance_alerts", "attendance_records",
        "career_ai_conversations", "certificates", "college_attendance_records",
        "college_event_registrations", "college_learner_assignments",
        "college_mentor_learner_allocations", "college_mentor_notes",
        "conversations", "course_enrollments", "education", "exam_registrations",
        "exam_seating_arrangements", "experience", "external_assessment_attempts",
        "external_courses", "fee_payments", "internships", "interviews",
        "learner_assignments", "learner_course_progress", "learner_enrollments",
        "learner_promotions", "learner_quiz_progress", "learner_reports",
        "learner_streaks", "library_book_issues", "mark_entries",
        "mentor_notes", "opportunity_interactions", "personal_assessment_attempts",
        "projects", "recent_updates", "saved_jobs", "skills", "trainings"
    ]
    
    total_deleted = 0
    
    # Delete learner data
    if learner:
        print(f"\n🗑️  Deleting learner data (ID: {learner['id']})...")
        for table in learner_tables:
            count = count_records(client, table, "learner_id", learner['id'])
            if count > 0:
                deleted = delete_records(client, table, "learner_id", learner['id'])
                print(f"  ✓ {table}: deleted {deleted} record(s)")
                total_deleted += deleted
        
        # Delete from learners table itself
        deleted = delete_records(client, "learners", "id", learner['id'])
        if deleted > 0:
            print(f"  ✓ learners: deleted {deleted} record(s)")
            total_deleted += deleted
    
    # Delete user data
    if user:
        print(f"\n🗑️  Deleting user data (ID: {user['id']})...")
        for table in user_tables:
            count = count_records(client, table, "user_id", user['id'])
            if count > 0:
                deleted = delete_records(client, table, "user_id", user['id'])
                print(f"  ✓ {table}: deleted {deleted} record(s)")
                total_deleted += deleted
        
        # Delete from users table itself
        deleted = delete_records(client, "users", "id", user['id'])
        if deleted > 0:
            print(f"  ✓ users: deleted {deleted} record(s)")
            total_deleted += deleted
    
    print(f"\n✅ Complete! Deleted {total_deleted} total records for {email}")
    
    # Audit log
    with open("audit.log", "a") as f:
        import json
        from datetime import datetime
        f.write(json.dumps({
            "timestamp": datetime.now().isoformat(),
            "email": email,
            "user_id": user['id'] if user else None,
            "learner_id": learner['id'] if learner else None,
            "total_deleted": total_deleted
        }) + "\n")

if __name__ == "__main__":
    main()
