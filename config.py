import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Blast Motion API Configuration
BLAST_USERNAME = os.getenv('BLAST_USERNAME')
BLAST_PASSWORD = os.getenv('BLAST_PASSWORD')
BLAST_API_BASE_URL = os.getenv('BLAST_API_BASE_URL', 'https://api.blastconnect.com')

# API Endpoints
AUTH_ENDPOINT = f"{BLAST_API_BASE_URL}/auth"
INSIGHTS_TEAM_ENDPOINT = f"{BLAST_API_BASE_URL}/api/v3/insights/external"
INSIGHTS_INDIVIDUAL_ENDPOINT = f"{BLAST_API_BASE_URL}/api/v3/insights/external"

# Default API Parameters
DEFAULT_PER_PAGE = 25
DEFAULT_PAGE = 1
