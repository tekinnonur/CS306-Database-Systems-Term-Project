"""Read-only check: decides whether a piece of SQL may be executed.

Every query (written by the agent or by hand) goes through check_select()
before it reaches MySQL. Only ONE read-only SELECT statement is accepted.
This is the first safety layer; the second is the read-only MySQL account,
and the third is that each query runs inside a READ ONLY transaction.
"""
import re

# Words that must never appear (outside strings/comments) in an executed query.
FORBIDDEN_WORDS = {
    "insert", "update", "delete", "merge", "upsert",
    "drop", "alter", "create", "truncate", "rename",
    "grant", "revoke", "lock", "unlock", "kill", "shutdown",
    "call", "execute", "prepare", "deallocate", "handler", "do",
    "set", "load", "import", "install", "uninstall",
    "commit", "rollback", "savepoint", "start", "begin", "transaction",
    "flush", "reset", "purge", "optimize", "repair", "analyze", "use",
    "into", "outfile", "dumpfile", "load_file", "sleep", "benchmark",
}

_COMMENT_OR_STRING = re.compile(
    r"""
      /\*.*?\*/                  # /* block comment */
    | --[ \t][^\n]*              # -- line comment
    | --$                        # -- at end of line
    | \#[^\n]*                   # # line comment
    | '(?:[^'\\]|\\.|'')*'       # 'string'
    | "(?:[^"\\]|\\.|"")*"       # "string"
    | `(?:[^`]|``)*`             # `identifier`
    """,
    re.VERBOSE | re.DOTALL | re.MULTILINE,
)


def _strip(sql: str) -> str:
    """Replace comments, strings and quoted identifiers with a space."""
    return _COMMENT_OR_STRING.sub(" ", sql)


def clean_sql(sql: str) -> str:
    """Remove Markdown code fences and surrounding whitespace."""
    sql = (sql or "").strip()
    fence = re.match(r"^```[a-zA-Z]*\s*(.*?)\s*```$", sql, re.DOTALL)
    if fence:
        sql = fence.group(1).strip()
    return sql


def check_select(sql: str):
    """Return (ok, message). ok is True only for a single read-only SELECT."""
    sql = clean_sql(sql)
    if not sql:
        return False, "The SQL editor is empty. Write a query or generate one first."

    # MySQL runs the code inside /*! ... */ instead of ignoring it, so it is never allowed
    if "/*!" in sql:
        return False, "MySQL /*! ... */ comments are not allowed."

    if "/*" in sql and "*/" not in sql:
        return False, "The query has an unfinished /* comment."

    code = _strip(sql).strip()
    # quotes left over after stripping mean a string or identifier was never closed
    if any(q in code for q in ("'", '"', "`")):
        return False, "The query has an unclosed quote."

    # allow one trailing semicolon, nothing after it
    code = code.rstrip()
    if code.endswith(";"):
        code = code[:-1].rstrip()
    if ";" in code:
        return False, "Only one SQL statement can be run at a time."

    if not code:
        return False, "The query contains only comments."

    first = re.match(r"[\s(]*([A-Za-z]+)", code)
    first_word = first.group(1).lower() if first else ""
    if first_word not in ("select", "with"):
        return False, ("Only SELECT queries can be run. This application is read-only and "
                       "cannot add, change or delete data.")

    words = {w.lower() for w in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", code)}
    if "select" not in words:
        return False, "Only SELECT queries can be run."
    bad = sorted(words & FORBIDDEN_WORDS)
    if bad:
        return False, (f"The query contains a forbidden keyword ({bad[0].upper()}). "
                       "Only read-only SELECT queries can be run.")
    return True, "OK"
