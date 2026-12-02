"""Toy invoice API for a security-review exercise. All data is fictional.
create_app(fixed=False) builds the vulnerable version; fixed=True builds the remediated one."""
from flask import Flask, abort, g, jsonify, request

def create_app(fixed: bool) -> Flask:
    app = Flask(__name__)
    TOKENS = {"tok-a": "a", "tok-b": "b", "tok-root": "root"}
    PROFILES = {"a": {"name": "Alice", "role": "user"}, "b": {"name": "Bob", "role": "user"}, "root": {"name": "Root", "role": "admin"}}
    INVOICES = {1: {"id": 1, "owner": "a", "amount_cents": 120000, "customer": "Customer-A Ltd"},
                2: {"id": 2, "owner": "b", "amount_cents": 4500, "customer": "Customer-B Ltd"}}
    POLICY = {}                                           # endpoint -> declared rule (deny by default)

    def rule(kind):
        def deco(f):
            POLICY[f.__name__] = kind
            return f
        return deco

    @app.before_request
    def authenticate():
        uid = TOKENS.get((request.headers.get("Authorization") or "").removeprefix("Bearer "))
        if uid is None: abort(401)
        g.uid, g.profile = uid, PROFILES[uid]

    def load_owned_invoice(inv_id):                       # the one place ownership is decided
        inv = INVOICES.get(inv_id)
        if not inv or inv["owner"] != g.uid: abort(404)   # same answer for "missing" and "not yours"
        return inv

    @app.get("/api/invoices/<int:inv_id>")
    @rule("owner")
    def get_invoice(inv_id):
        return jsonify(load_owned_invoice(inv_id))

    @app.get("/api/invoices/<int:inv_id>/export")
    @rule("owner")
    def export_invoice(inv_id):
        inv = load_owned_invoice(inv_id) if fixed else INVOICES.get(inv_id) or abort(404)   # BUG when not fixed
        return jsonify({"invoice": inv, "format": "csv"})

    @app.patch("/api/profile")
    @rule("user")
    def update_profile():
        body = request.get_json(force=True)
        if fixed:
            body = {k: v for k, v in body.items() if k in {"name"}}                       # allowlist writable fields
        g.profile.update(body)                                                           # BUG when not fixed: role is writable
        return jsonify(g.profile)

    @app.get("/api/admin/stats")
    @rule("admin")
    def admin_stats():
        if g.profile["role"] != "admin": abort(403)
        return jsonify({"invoices": len(INVOICES), "total_cents": sum(i["amount_cents"] for i in INVOICES.values())})

    app.policy = POLICY
    return app
