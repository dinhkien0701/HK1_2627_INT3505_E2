# Pricing and usage API

Run the API from this directory:

```bash
python -m pip install -r requirements.txt
export FLASK_APP=app.py
flask run --port 5000
```

`GET /api/v1/pricing` returns the three pricing tiers and is cacheable for 60
seconds. `GET /api/v1/usage/<cid>` accepts an optional `tier` query parameter
(`free` by default) and is never cached. The demo reads call totals from the
in-memory `CALL_COUNTS` mapping; replace `_call_count` in `app.py` with the
Redis or database lookup used by a deployed service.

Run the tests with:

```bash
python -m pytest -q tests/
```
