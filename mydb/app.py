import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from psycopg.rows import dict_row
from waitress import serve

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

app = Flask(__name__)


class ConcurrentUpdateError(Exception):
    pass


def connect_to_database() -> psycopg.Connection:
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise RuntimeError("Set the DATABASE_URL environment variable.")
    return psycopg.connect(database_url, row_factory=dict_row)


def is_valid_row(row: object, *, original: bool = False) -> bool:
    if not isinstance(row, dict):
        return False

    text_fields = ("Grade", "Section", "ClassTeacher")
    for field in text_fields:
        value = row.get(field)
        if not isinstance(value, str) or not value.strip():
            return False

    count = row.get("Count")
    if type(count) is not int:
        return False
    return original or count >= 0


@app.get("/")
@app.get("/school.html")
def school_page():
    return render_template("school.html")


@app.get("/api/school")
def get_school_rows():
    try:
        with connect_to_database() as connection:
            rows = connection.execute(
                'SELECT "Grade", "Section", "ClassTeacher", "Count" '
                'FROM public."School" ORDER BY "Grade"'
            ).fetchall()
    except RuntimeError as error:
        return jsonify(error=str(error)), 503
    except psycopg.Error:
        app.logger.exception("Could not read the School table.")
        return jsonify(error="Could not read the School table."), 500

    return jsonify(rows=rows)


@app.post("/api/school")
def update_school_rows():
    if not request.is_json:
        return jsonify(error="Send the updates as JSON."), 400

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not isinstance(payload.get("rows"), list):
        return jsonify(error="Expected a JSON object containing a rows list."), 400

    rows = payload["rows"]
    if not rows:
        return jsonify(error="There are no rows to update."), 400

    for row in rows:
        if (
            not isinstance(row, dict)
            or not is_valid_row(row.get("original"), original=True)
            or not is_valid_row(row.get("updated"))
        ):
            return jsonify(error="Each row must contain valid original and updated values."), 400

    try:
        with connect_to_database() as connection:
            for row in rows:
                original = row["original"]
                updated = row["updated"]
                result = connection.execute(
                    'UPDATE public."School" '
                    'SET "Grade" = %s, "Section" = %s, '
                    '"ClassTeacher" = %s, "Count" = %s '
                    'WHERE "Grade" IS NOT DISTINCT FROM %s '
                    'AND "Section" IS NOT DISTINCT FROM %s '
                    'AND "ClassTeacher" IS NOT DISTINCT FROM %s '
                    'AND "Count" IS NOT DISTINCT FROM %s',
                    (
                        updated["Grade"].strip(),
                        updated["Section"].strip(),
                        updated["ClassTeacher"].strip(),
                        updated["Count"],
                        original["Grade"],
                        original["Section"],
                        original["ClassTeacher"],
                        original["Count"],
                    ),
                )
                if result.rowcount != 1:
                    raise ConcurrentUpdateError

            updated_rows = connection.execute(
                'SELECT "Grade", "Section", "ClassTeacher", "Count" '
                'FROM public."School" ORDER BY "Grade"'
            ).fetchall()
    except ConcurrentUpdateError:
        return (
            jsonify(
                error=(
                    "A row changed or could not be uniquely identified. "
                    "Refresh the page and try again."
                )
            ),
            409,
        )
    except RuntimeError as error:
        return jsonify(error=str(error)), 503
    except psycopg.Error:
        app.logger.exception("Could not update the School table.")
        return jsonify(error="Could not update the School table."), 500

    return jsonify(rows=updated_rows)


if __name__ == "__main__":
    serve(app, host="127.0.0.1", port=5000)
