"""The AI agent: translates a natural-language request into one SELECT query.

It only produces text. It never executes anything; queries run only when the
user clicks Run (see server.py).
"""
import time
from pathlib import Path

from openai import (OpenAI, APIConnectionError, APIStatusError, APITimeoutError,
                    AuthenticationError, NotFoundError, PermissionDeniedError,
                    RateLimitError, BadRequestError)

from database import DatabaseError
from sql_guard import check_select, clean_sql

PROMPT_FILE = Path(__file__).parent / "prompts" / "system_prompt.txt"
OPENROUTER_URL = "https://openrouter.ai/api/v1"


class AgentError(Exception):
    """Error with a message that can be shown to the user."""


class SqlAgent:
    def __init__(self, api_key, model, db):
        self.api_key = api_key
        self.model = model
        self.db = db
        self._schema = None
        self.client = OpenAI(base_url=OPENROUTER_URL, api_key=api_key or "missing",
                             timeout=60, max_retries=1)

    # ------------------------------------------------------------ prompt
    def schema(self):
        """Schema read from the database once (with the read-only account), then cached."""
        if self._schema is None:
            self._schema = self.db.read_schema()
        return self._schema

    def system_prompt(self):
        template = PROMPT_FILE.read_text(encoding="utf-8")
        return template.replace("{schema}", self.schema())

    # ------------------------------------------------------------ main
    def generate(self, question):
        """Return a dict with exactly one of: {"sql": ...} or {"message": ...}.

        Raises AgentError (API problem / unusable reply) or DatabaseError (schema).
        Also returns "seconds" and "model" for the model comparison.
        """
        question = (question or "").strip()
        if not question:
            raise AgentError("Type a question first.")
        if not self.api_key or self.api_key.startswith("PASTE_"):
            raise AgentError("No OpenRouter API key is set. Add it in the settings section of main.py.")

        system_prompt = self.system_prompt()   # may raise DatabaseError
        started = time.perf_counter()
        reply = self._ask(system_prompt, question)
        seconds = round(time.perf_counter() - started, 2)

        result = self._interpret(reply)
        result.update(seconds=seconds, model=self.model)
        return result

    def _ask(self, system_prompt, question):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                temperature=0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question},
                ],
            )
        except AuthenticationError as err:
            raise AgentError("OpenRouter rejected the API key. Check the key in main.py.") from err
        except PermissionDeniedError as err:
            raise AgentError("OpenRouter refused this request (no permission or no credits for this model).") from err
        except NotFoundError as err:
            raise AgentError(f"Model '{self.model}' was not found on OpenRouter. Check MODEL_NAME in main.py.") from err
        except RateLimitError as err:
            raise AgentError("The AI model is busy or the free usage limit was reached. Wait a moment and try again.") from err
        except APITimeoutError as err:
            raise AgentError("The AI model took too long to answer. Try again.") from err
        except APIConnectionError as err:
            raise AgentError("Could not reach OpenRouter. Check your internet connection.") from err
        except BadRequestError as err:
            raise AgentError(f"OpenRouter could not process the request: {_api_message(err)}") from err
        except APIStatusError as err:
            raise AgentError(f"The AI service returned an error ({err.status_code}): {_api_message(err)}") from err
        except Exception as err:   # unexpected reply shape, network library errors, ...
            raise AgentError(f"Unexpected error while contacting the AI model: {err}") from err

        try:
            content = response.choices[0].message.content
        except (AttributeError, IndexError, TypeError):
            content = None
        if not content or not content.strip():
            raise AgentError("The AI model returned an empty answer. Try again or use another model.")
        return content

    @staticmethod
    def _interpret(reply):
        """Turn the model's text into {"sql": ...} or {"message": ...}."""
        text = clean_sql(reply)
        # some models add a word like "SQL:" before the query
        for prefix in ("SQL:", "sql:", "Query:", "SQL Query:"):
            if text.startswith(prefix):
                text = text[len(prefix):].strip()
        if text.upper().startswith("MESSAGE:"):
            message = text[len("MESSAGE:"):].strip().rstrip(";").strip()
            return {"message": message or "The agent could not write a query for this request."}

        ok, why = check_select(text)
        if ok:
            return {"sql": text}

        # A modifying statement: never show it as runnable SQL
        first = text.lstrip("( \n\t").split(None, 1)[0].upper() if text.strip() else ""
        if first in {"INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "TRUNCATE", "REPLACE"}:
            return {"message": "This application is read-only. The request would change data, so no query was generated."}
        raise AgentError("The AI model's reply is not a valid SELECT query, so it was not put in the editor. "
                         f"Try again or rephrase the question. The reply was: {reply.strip()[:300]}")


def _api_message(err):
    body = getattr(err, "body", None)
    if isinstance(body, dict):
        inner = body.get("error", body)
        if isinstance(inner, dict) and inner.get("message"):
            return str(inner["message"])[:200]
    return str(err)[:200]


__all__ = ["SqlAgent", "AgentError", "DatabaseError"]
