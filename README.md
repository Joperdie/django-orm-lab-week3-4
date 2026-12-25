# Lab 3-4: Database Design, Django ORM, and Query Optimization

DTI412 Special Topic in Application Development

## Setup

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py shell < seed_data.py
```

In PowerShell, `<` is not supported: use `Get-Content seed_data.py | python manage.py shell`.

## Run

| Command | What it does |
| --- | --- |
| `python manage.py shell < part4_practice.py` | Part 4: Q objects, F expressions, N+1 fixes |
| `python manage.py shell < challenges_demo.py` | Part 6: challenges 1-4 |
| `python manage.py test` | Tests for the challenge queries |
| `python manage.py runserver` | Admin at http://127.0.0.1:8000/admin/ |

`core/` holds the training models. `inventory/` holds the Part 6 schema and solutions (`inventory/queries.py`).
