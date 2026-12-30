from datetime import date
from decimal import Decimal, InvalidOperation

from dateutil.relativedelta import relativedelta
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import require_user
from app.database import get_db
from app.models import Transaction, User
from app.routers.dashboard import _parse_month
from app.services import (
    get_budget,
    get_money_flow,
    get_month_options,
    get_month_summary,
    owned_account_ids,
    save_budget,
)
from app.templating import templates

router = APIRouter()

ALL_TIME = "all"


@router.get("/flow")
def flow(
    request: Request,
    month: str | None = None,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    today = date.today()
    this_month = date(today.year, today.month, 1)
    first_txn = db.scalar(
        select(func.min(Transaction.date)).where(Transaction.account_id.in_(owned_account_ids(user.id)))
    )
    first_month = date(first_txn.year, first_txn.month, 1) if first_txn else this_month

    context = {
        "month_options": get_month_options(first_month, this_month)
        + [{"value": ALL_TIME, "label": "All time"}],
        "prev_month_value": None,
        "next_month_value": None,
    }
    if month == ALL_TIME:
        start, end = first_month, this_month + relativedelta(months=1)
        context["month_value"] = ALL_TIME
    else:
        start = max(min(_parse_month(month) or this_month, this_month), first_month)
        end = start + relativedelta(months=1)
        context |= {
            "month_value": start.strftime("%Y-%m"),
            "month_name": start.strftime("%B %Y"),
            "budget": get_budget(db, start, user.id),
            "living_spent": get_month_summary(
                db, start.year, start.month, user_id=user.id
            )["living_expenses"],
        }
        if start > first_month:
            context["prev_month_value"] = (start - relativedelta(months=1)).strftime("%Y-%m")
        if start < this_month:
            context["next_month_value"] = end.strftime("%Y-%m")

    context["charts"] = {"flow": get_money_flow(db, start, end, user_id=user.id)}
    return templates.TemplateResponse(request, "flow.html", context)


@router.post("/budget")
def set_budget(
    month: str = Form(...),
    amount: str = Form(""),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
):
    """The living budget from `month` on; an empty amount removes it."""
    start = _parse_month(month)
    try:
        value = Decimal(amount.replace(",", "").replace("$", "").strip() or "0")
    except InvalidOperation:
        value = None
    if start is None or value is None or not value.is_finite() or not 0 <= value < 10**9:
        raise HTTPException(status_code=400, detail="Enter a budget amount in dollars.")
    save_budget(db, start, value.quantize(Decimal("0.01")) or None, user.id)
    return RedirectResponse(url=f"/flow?month={start:%Y-%m}", status_code=303)
