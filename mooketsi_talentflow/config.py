import os

# Your MockAPI project URL (include the API prefix if you set one, e.g. /api/v1)
API_BASE_URL = os.getenv(
    "TALENTFLOW_API_URL", "https://6b084eac58419b87a4397934.mockapi.io"
)

CANDIDATES_RESOURCE = "candidates"
JOBS_RESOURCE = "jobs"
REQUEST_TIMEOUT = 10.0
