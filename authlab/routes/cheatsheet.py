from __future__ import annotations

from flask import Blueprint,redirect,render_template,request,url_for

from ..db import execute,query_one
from ..security import current_user,now,require_login

bp=Blueprint("cheatsheet",__name__)


@bp.get("/cheatsheet")
@require_login
def cheatsheet():
    user=current_user()
    row=query_one(
        "SELECT body FROM cheatsheets WHERE user_id = ?",(user["user_id"],)
    )
    return render_template(
        "cheatsheet.html",
        body=row["body"] if row else "",
        saved=request.args.get("saved")=="1",
    )


@bp.post("/cheatsheet")
@require_login
def save():
    body=request.form.get("body") or ""
    execute(
        "INSERT INTO cheatsheets(user_id,body,updated_at) VALUES (?,?,?)"
        " ON CONFLICT(user_id) DO UPDATE SET body=excluded.body,"
        " updated_at=excluded.updated_at",
        (current_user()["user_id"],body,now()),
    )
    return redirect(url_for("cheatsheet.cheatsheet",saved="1"))
