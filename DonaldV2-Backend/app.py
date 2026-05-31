from flask import Flask, request, jsonify
from flask_cors import CORS

from config import FLASK_PORT
from ai_service import generate_sql
from db_service import execute_query, test_connection
from security import validate_sql, clean_sql_from_response

app = Flask(__name__)

CORS(app, resources={r"/*": {"origins": "*"}})

@app.route("/query", methods=["POST"])
def query():
    body = request.get_json(silent=True)
    if not body or "question" not in body:
        return jsonify({
            "success": False,
            "error": "El campo 'question' es requerido en el body."
        }), 400

    question = body["question"].strip()
    if not question:
        return jsonify({
            "success": False,
            "error": "La pregunta no puede estar vacía."
        }), 400

    ai_result = generate_sql(question)
    if not ai_result["success"]:
        return jsonify({
            "success": False,
            "error": f"Error al generar SQL: {ai_result['error']}"
        }), 500

    sql_clean = clean_sql_from_response(ai_result["sql"])

    is_valid, validation_msg = validate_sql(sql_clean)
    if not is_valid:
        return jsonify({
            "success": False,
            "error": validation_msg,
            "sql": sql_clean
        }), 400

    db_result = execute_query(sql_clean)
    if not db_result["success"]:
        return jsonify({
            "success": False,
            "error": f"Error al ejecutar consulta: {db_result['error']}",
            "sql": sql_clean
        }), 500

    return jsonify({
        "success":   True,
        "question":  question,
        "sql":       sql_clean,
        "columns":   db_result["columns"],
        "rows":      db_result["rows"],
        "row_count": db_result["row_count"]
    })

@app.route("/health", methods=["GET"])
def health():
    db_status = test_connection()
    status_code = 200 if db_status["success"] else 503

    return jsonify({
        "status":   "ok" if db_status["success"] else "error",
        "service":  "Donald-GPT Backend",
        "database": db_status
    }), status_code

if __name__ == "__main__":
    print("=" * 50)
    print("  Donald-GPT Backend arrancando...")
    print(f"  http://localhost:{FLASK_PORT}")
    print(f"  Health: http://localhost:{FLASK_PORT}/health")
    print("=" * 50)
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=True)