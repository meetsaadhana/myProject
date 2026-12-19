# School table web app

This local Flask app displays rows from `public."School"`, refreshes them every
five seconds, and saves edited values back to PostgreSQL.

## Run on Windows

1. Install the dependencies:

   ```powershell
   python -m pip install -r mydb\requirements.txt
   ```

2. Create a local `.env` file from the example:

   ```powershell
   Copy-Item .env.example .env
   ```

   Edit `.env` and replace the placeholder with your PostgreSQL connection
   string. The `.env` file is ignored by Git; do not commit it. An existing
   `DATABASE_URL` environment variable takes precedence over the `.env` value.

3. Install the dependencies:

   ```powershell
   python -m pip install -r mydb\requirements.txt
   ```

4. Start the app from the repository root:

   ```powershell
   python mydb\app.py
   ```

5. Open <http://127.0.0.1:5000/school.html> in your browser. You can also
   open `mydb\templates\school.html` directly; it redirects to the Flask page.
   Keep the app running while using the page.

Waitress listens only on localhost. Add authentication and review the deployment
configuration before exposing the app publicly.
