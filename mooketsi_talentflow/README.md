# TalentFlow

A recruiter pipeline tracker built with **Flet** (frontend) and **MockAPI** (REST backend).

## Set up MockAPI

1. Sign in at [mockapi.io](https://mockapi.io) and click **New Project**. Give it a name. The API prefix is optional (for example `/api/v1`).
2. Open the project and click **New Resource** to create `candidates`. Resource names are case sensitive.
   Edit its fields so it has:

   | Field    | Type             |
   |----------|------------------|
   | name     | String           |
   | email    | String           |
   | role     | String           |
   | location | String           |
   | skills   | String           |
   | stage    | String           |
   | rating   | Number           |
   | notes    | String           |

3. Create a second resource called `jobs` with:

   | Field      | Type   |
   |------------|--------|
   | title      | String |
   | department | String |
   | location   | String |
   | openings   | Number |
   | status     | String |

4. If MockAPI generated placeholder records for either resource, delete them so you start with a clean list.
5. Copy your project URL (shown at the top of the project page, like `https://xxxx.mockapi.io`). If you used an API prefix, add it to the end of the URL.
6. Set that URL as `API_BASE_URL` in `config.py`, or set the `TALENTFLOW_API_URL` environment variable.

`id` is added by MockAPI automatically. `skills` is stored as comma-separated text, `stage` is one of Applied, Screening, Interview, Offer, Hired or Rejected, and `status` is `open` or `closed`.

## Run

```
pip install -r requirements.txt
python main.py
```

## Structure

- `main.py`: app entry, theme, wiring
- `config.py`: API URL and settings
- `talentflow/models.py`: `Candidate` and `Job` classes
- `talentflow/api_client.py`: async httpx client for GET, POST, PUT, DELETE
- `talentflow/service.py`: caching, search/filtering, dashboard stats
- `talentflow/ui/`: dashboard, candidates and jobs views, shared widgets, app shell
