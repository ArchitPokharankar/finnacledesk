"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (which accepts no fields)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get your expense claims.
    
    No input required.
    
    Returns: a JSON list of your expense claims, newest first (by expense_date). Each claim has:
    - claim_id (string, e.g., EXP-0031)
    - employee_id (string, e.g., E012)
    - expense_date (YYYY-MM-DD string)
    - vendor (string)
    - category (string, e.g., meal, local_conveyance, client_entertainment)
    - amount (number in rupees, whole number)
    - status (string, e.g., approved, pending)
    - decided_by (string, may be empty)
    - submitted_on (YYYY-MM-DD string)
    """
    # Step 4: Get and validate the asker ID
    asker_id = asker_id_from(ctx)
    if not asker_id:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Set up CSV file path
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    # Step 6: Read and filter the CSV
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        claims = [row for row in reader if row["employee_id"] == asker_id]
    
    # Step 7: Sort claims by expense_date descending
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Step 8: Convert amounts to integers
    for claim in claims:
        claim["amount"] = int(claim["amount"])
    
    # Step 9: Return as JSON
    return json.dumps(claims, ensure_ascii=False)
