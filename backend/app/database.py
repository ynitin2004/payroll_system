"""
Database Configuration and Supabase Client
Centralized database connection management
"""

import os
from functools import lru_cache
from supabase import create_client, Client
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")


class DatabaseError(Exception):
    """Custom exception for database errors"""
    pass


@lru_cache()
def get_supabase_client() -> Client:
    """
    Get Supabase client instance (cached)
    Uses service role key for full database access
    """
    if not SUPABASE_URL or not SUPABASE_SERVICE_KEY:
        raise DatabaseError(
            "Supabase configuration missing. Please set SUPABASE_URL and SUPABASE_SERVICE_KEY environment variables."
        )
    
    try:
        client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
        logger.info("Supabase client initialized successfully")
        return client
    except Exception as e:
        logger.error(f"Failed to initialize Supabase client: {e}")
        raise DatabaseError(f"Failed to connect to Supabase: {e}")


def get_anon_client() -> Client:
    """
    Get Supabase client with anon key (for RLS-restricted operations)
    """
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        raise DatabaseError(
            "Supabase configuration missing. Please set SUPABASE_URL and SUPABASE_ANON_KEY environment variables."
        )
    
    return create_client(SUPABASE_URL, SUPABASE_ANON_KEY)


async def check_database_connection() -> dict:
    """
    Check database connectivity
    Returns connection status and basic info
    """
    try:
        client = get_supabase_client()
        
        # Try to query company_settings to verify connection
        result = client.table('company_settings').select('id, company_name').limit(1).execute()
        
        return {
            "connected": True,
            "supabase_url": SUPABASE_URL,
            "company_name": result.data[0].get('company_name') if result.data else "Not configured",
            "message": "Database connection successful"
        }
    except Exception as e:
        logger.error(f"Database connection check failed: {e}")
        return {
            "connected": False,
            "supabase_url": SUPABASE_URL,
            "message": f"Connection failed: {str(e)}"
        }


# Dependency for FastAPI routes
def get_db() -> Client:
    """FastAPI dependency for getting database client"""
    return get_supabase_client()
