import re

FORBIDDEN_KEYWORDS = [
    r"\bDROP\b",
    r"\bDELETE\b",
    r"\bUPDATE\b",
    r"\bINSERT\b",
    r"\bALTER\b",
    r"\bTRUNCATE\b",
    r"\bEXEC\b",
    r"\bEXECUTE\b",
    r"\bCREATE\b",
    r"\bGRANT\b",
    r"\bREVOKE\b",
    r"\bMERGE\b",
    r"\bCALL\b",
    r"\bSP_\w+",
    r"\bXP_\w+",
    r"--",
    r"/\*",
    r"\bINTO\b\s+\b\w+",
]

FORBIDDEN_PATTERN = re.compile(
    "|".join(FORBIDDEN_KEYWORDS),
    flags=re.IGNORECASE
)


def validate_sql(sql: str) -> tuple[bool, str]:
    sql = sql.strip()

    if not re.match(r"^\s*SELECT\b", sql, re.IGNORECASE):
        return False, "Solo se permiten consultas SELECT."

    match = FORBIDDEN_PATTERN.search(sql)
    if match:
        return False, f"Consulta bloqueada: contiene operación no permitida '{match.group()}'."

    if ";" in sql:
        return False, "Consulta bloqueada: no se permiten múltiples sentencias."

    return True, sql


def clean_sql_from_response(raw_text: str) -> str:
    raw_text = re.sub(r"```sql\s*", "", raw_text, flags=re.IGNORECASE)
    raw_text = re.sub(r"```\s*",    "", raw_text)

    match = re.search(r"(SELECT\b.*)", raw_text, re.IGNORECASE | re.DOTALL)
    if match:
        sql = match.group(1).strip()
        sql = sql.rstrip(";").strip()
        return sql

    return raw_text.strip().rstrip(";")