"""Notify the bot owner about transitions, without modifying panel accounts."""

from html import escape

from Function import db

ALERT_STATUSES = ("expired", "limited")


def alerting_users(api):
    """Only expired / limited users: the panel filters them, not the bot."""
    users = {}
    for status in ALERT_STATUSES:
        for user in api.users(status=status):
            if user["status"] in ALERT_STATUSES:
                users[user["id"]] = user
    return users


def pending_notices(chatid):
    if not db.alerts_enabled(chatid):
        return []
    current = alerting_users(db.client_for(chatid))
    known = db.alert_states(chatid)
    # A user who left expired / limited (renewed or deleted) alerts again next time.
    db.forget_statuses(chatid, [user_id for user_id in known if user_id not in current])
    return [
        (user["id"], user["status"], f"<b>{escape(user['username'])}</b> is now {escape(user['status'])}.")
        for user in sorted(current.values(), key=lambda item: item["username"])
        if known.get(user["id"]) != user["status"]
    ]
