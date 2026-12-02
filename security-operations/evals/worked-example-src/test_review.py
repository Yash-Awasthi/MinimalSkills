import hashlib, json, unittest
from app_core import create_app

A, B, ROOT = {"Authorization": "Bearer tok-a"}, {"Authorization": "Bearer tok-b"}, {"Authorization": "Bearer tok-root"}

def evidence(label, method, path, resp, who):
    body = resp.get_data()
    return f"{label}: {who} {method} {path} -> {resp.status_code} sha256={hashlib.sha256(body).hexdigest()[:12]} body={body.decode().strip()[:90]}"

class Findings(unittest.TestCase):
    """Reproduce each finding with the minimum number of requests, from a clean app."""
    def setUp(self): self.c = create_app(fixed=False).test_client()
    def test_F1_export_skips_the_ownership_check_its_sibling_has(self):
        sibling = self.c.get("/api/invoices/1", headers=B)           # control: the sibling route denies
        export = self.c.get("/api/invoices/1/export", headers=B)
        print("\n" + evidence("F1 control", "GET", "/api/invoices/1", sibling, "user B"))
        print(evidence("F1 finding", "GET", "/api/invoices/1/export", export, "user B"))
        self.assertEqual(sibling.status_code, 404); self.assertEqual(export.status_code, 200)
    def test_F2_mass_assignment_chains_into_admin_access(self):
        before = self.c.get("/api/admin/stats", headers=A)
        patch = self.c.patch("/api/profile", headers=A, json={"role": "admin"})
        after = self.c.get("/api/admin/stats", headers=A)
        print("\n" + evidence("F2 before", "GET", "/api/admin/stats", before, "user A"))
        print(evidence("F2 step  ", "PATCH", "/api/profile", patch, "user A"))
        print(evidence("F2 after ", "GET", "/api/admin/stats", after, "user A"))
        self.assertEqual((before.status_code, after.status_code), (403, 200))

class Retest(unittest.TestCase):
    """Fixed means the original request now fails AND the legitimate path still works AND the class is closed."""
    def setUp(self): self.c = create_app(fixed=True).test_client()
    def test_F1_original_request_now_denied_and_owner_still_works(self):
        self.assertEqual(self.c.get("/api/invoices/1/export", headers=B).status_code, 404)
        self.assertEqual(self.c.get("/api/invoices/999/export", headers=B).status_code, 404)    # indistinguishable from "not yours"
        self.assertEqual(self.c.get("/api/invoices/1/export", headers=A).status_code, 200)       # legitimate path intact
    def test_F2_role_is_no_longer_writable_and_name_still_is(self):
        self.c.patch("/api/profile", headers=A, json={"role": "admin", "name": "Alice2"})
        self.assertEqual(self.c.get("/api/admin/stats", headers=A).status_code, 403)
        self.assertEqual(self.c.patch("/api/profile", headers=A, json={"name": "Alice3"}).get_json()["name"], "Alice3")
    def test_variation_other_privileged_field_names_also_rejected(self):                       # one variation, to show the class is closed
        for field in ["role", "Role", "is_admin", "owner"]:
            self.c.patch("/api/profile", headers=A, json={field: "admin"})
        self.assertEqual(self.c.get("/api/admin/stats", headers=A).status_code, 403)

class AuthorizationMatrix(unittest.TestCase):
    """Every route x {no token, wrong user, owner/admin}. A route without a declared rule fails (deny by default)."""
    def run_matrix(self, fixed):
        app = create_app(fixed); c = app.test_client(); failures = []
        routes = [r for r in app.url_map.iter_rules() if r.endpoint != "static"]
        for r in routes:
            if r.endpoint not in app.policy: failures.append(f"{r.endpoint}: no declared policy"); continue
            kind = app.policy[r.endpoint]
            path = r.rule.replace("<int:inv_id>", "1")
            method = "PATCH" if "PATCH" in r.methods else "GET"
            kw = {"json": {"name": "x"}} if method == "PATCH" else {}
            call = lambda h: c.open(path, method=method, headers=h, **kw).status_code
            if call({}) != 401: failures.append(f"{r.rule}: unauthenticated not 401")
            if kind == "owner" and call(B) != 404: failures.append(f"{r.rule}: another user's token is not denied")
            if kind == "admin" and call(B) != 403: failures.append(f"{r.rule}: non-admin not 403")
            if kind == "owner" and call(A) != 200: failures.append(f"{r.rule}: owner locked out")
            if kind == "admin" and call(ROOT) != 200: failures.append(f"{r.rule}: admin locked out")
        return len(routes), failures
    def test_matrix_finds_the_bug_in_the_vulnerable_build(self):
        n, failures = self.run_matrix(fixed=False)
        print(f"\nmatrix, vulnerable build: {n} routes, {len(failures)} failure(s): {failures}")
        self.assertTrue(any("export" in f for f in failures))
    def test_matrix_is_clean_on_the_fixed_build(self):
        n, failures = self.run_matrix(fixed=True)
        print(f"matrix, fixed build:      {n} routes, {len(failures)} failure(s)")
        self.assertEqual(failures, [])

if __name__ == "__main__":
    unittest.main(verbosity=1)
