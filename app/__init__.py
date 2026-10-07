# Local edition: set up the data folder and secrets before anything else in
# the app (the database in particular) is imported. See app/local.py.
from app.local import is_local, prepare_environment

if is_local():
    prepare_environment()
