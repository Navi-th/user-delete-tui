"""
db.py — all Supabase interactions in one place.
Swap this file to support MySQL / Postgres directly without touching the UI.
"""

import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# Tables to scan and their user foreign key column
# This mapping includes all tables with learner_id, user_id, or id (for users/learners table)
# Auto-discovered from database schema
TABLE_USER_COL: dict[str, str] = {
    # Learner-related tables (84 tables)
    "adaptive_aptitude_results": "learner_id",
    "adaptive_aptitude_sessions": "learner_id",
    "ai_evaluations": "learner_id",
    "applied_jobs": "learner_id",
    "applied_jobs_backup_migration": "learner_id",
    "attendance_alerts": "learner_id",
    "attendance_records": "learner_id",
    "career_ai_conversations": "learner_id",
    "career_assessment_ai_questions": "learner_id",
    "certificates": "learner_id",
    "college_attendance_records": "learner_id",
    "college_event_registrations": "learner_id",
    "college_learner_assignments": "learner_id",
    "college_learner_attendance_stats": "learner_id",
    "college_mentor_learner_allocations": "learner_id",
    "college_mentor_notes": "learner_id",
    "conversations": "learner_id",
    "conversations_backup_20251106": "learner_id",
    "conversations_detailed": "learner_id",
    "course_enrollments": "learner_id",
    "education": "learner_id",
    "enrolled_learners_view": "learner_id",
    "exam_registrations": "learner_id",
    "exam_seating_arrangements": "learner_id",
    "experience": "learner_id",
    "external_assessment_attempts": "learner_id",
    "external_courses": "learner_id",
    "fee_payments": "learner_id",
    "internships": "learner_id",
    "interviews": "learner_id",
    "learner_applications_with_pipeline": "learner_id",
    "learner_assignments": "learner_id",
    "learner_course_progress": "learner_id",
    "learner_course_recommendations": "learner_id",
    "learner_enrollments": "learner_id",
    "learner_job_matches": "learner_id",
    "learner_ledgers": "learner_id",
    "learner_management_records": "learner_id",
    "learner_promotions": "learner_id",
    "learner_quiz_progress": "learner_id",
    "learner_reports": "learner_id",
    "learner_streaks": "learner_id",
    "learners": "id",  # Primary learners table - uses 'id' as primary key
    "library_book_issues": "learner_id",
    "library_book_issues_college": "learner_id",
    "library_book_issues_school": "learner_id",
    "library_history": "learner_id",
    "library_issued_books": "learner_id",
    "library_reservations": "learner_id",
    "library_reviews": "learner_id",
    "mark_entries": "learner_id",
    "mark_moderation_log": "learner_id",
    "mentor_notes": "learner_id",
    "opportunity_interactions": "learner_id",
    "opportunity_interactions_backup_uuid_migration": "learner_id",
    "overdue_books": "learner_id",
    "overdue_books_college": "learner_id",
    "overdue_books_school": "learner_id",
    "pending_scorecards": "learner_id",
    "personal_assessment_attempts": "learner_id",
    "personal_assessment_restrictions": "learner_id",
    "personal_assessment_results": "learner_id",
    "pipeline_activities": "learner_id",
    "pipeline_candidates": "learner_id",
    "pipeline_candidates_backup_migration": "learner_id",
    "pipeline_candidates_detailed": "learner_id",
    "profile_views": "learner_id",
    "profile_views_backup_20251106": "learner_id",
    "projects": "learner_id",
    "recent_updates": "learner_id",
    "saved_jobs": "learner_id",
    "saved_jobs_backup_migration": "learner_id",
    "search_history": "learner_id",
    "shortlist_candidates": "learner_id",
    "skill_assessments": "learner_id",
    "skill_verification_requests": "learner_id",
    "skills": "learner_id",
    "streak_notification_log": "learner_id",
    "stream_recommendation_reports": "learner_id",
    "trainings": "learner_id",
    "transcript_requests": "learner_id",
    "transcripts": "learner_id",
    "tutor_conversations": "learner_id",
    "upcoming_interviews": "learner_id",
    
    # User-related tables (18 tables)
    "addon_events": "user_id",
    "college_lecturers": "user_id",
    "college_lecturers_backup": "user_id",
    "document_access_history": "user_id",
    "event_registrations": "user_id",
    "faculty_with_user_data": "user_id",
    "license_assignments": "user_id",
    "recruiters": "user_id",
    "school_educators": "user_id",
    "subscription_cache": "user_id",
    "subscription_migrations": "user_id",
    "user_entitlements": "user_id",
    "user_login_history": "user_id",
    "user_profiles": "user_id",
    "user_sessions": "user_id",
    "user_settings": "user_id",
    "user_state_history": "user_id",
    "users": "id",  # Primary users table
}


def get_client(url: str = None, key: str = None) -> Client:
    """
    Create Supabase client with provided credentials or from environment variables.
    """
    if url is None:
        url = os.environ.get("SUPABASE_URL", "")
    if key is None:
        key = os.environ.get("SUPABASE_SERVICE_KEY", "")
    
    if not url or not key:
        raise EnvironmentError(
            "SUPABASE_URL and SUPABASE_SERVICE_KEY must be set in your .env file"
        )
    return create_client(url, key)


def lookup_user(client: Client, user_id: str) -> dict:
    """
    Scan every table in TABLE_USER_COL.
    Returns:
        {
          "table_name": {
              "col":     "driver_id",
              "rows":    [...],
              "columns": ["col1", "col2", ...]
          },
          ...
        }
    """
    result = {}
    for table, col in TABLE_USER_COL.items():
        try:
            resp = (
                client.table(table)
                .select("*")
                .eq(col, user_id)
                .limit(200)
                .execute()
            )
            rows = resp.data or []
            result[table] = {
                "col":     col,
                "rows":    rows,
                "columns": list(rows[0].keys()) if rows else [],
            }
        except Exception as e:
            result[table] = {"col": col, "rows": [], "columns": [], "error": str(e)}
    return result


def delete_rows_by_ids(
    client: Client, table: str, pk_col: str, ids: list[str]
) -> int:
    """Delete specific rows by primary key. Returns deleted count."""
    deleted = 0
    for pk in ids:
        client.table(table).delete().eq(pk_col, pk).execute()
        deleted += 1
    return deleted


def delete_whole_table_for_user(
    client: Client, table: str, user_col: str, user_id: str
) -> int:
    """Delete all rows in a table for a given user. Returns deleted count."""
    resp = (
        client.table(table)
        .delete()
        .eq(user_col, user_id)
        .execute()
    )
    return len(resp.data or [])
