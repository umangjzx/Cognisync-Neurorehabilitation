"""Security helpers: CSRF protection, login throttling, safe cookies and response headers."""

from __future__ import annotations

import hmac
import logging
import secrets
import time
from collections import defaultdict, deque

from flask import Flask, jsonify, redirect, request, session, url_for, flash

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def csrf_token() -> str:
    """Per-session CSRF token (created on first use)."""
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


class LoginThrottle:
    """Lock a (client, username) pair after repeated failures. In-memory, per process.

    For multi-worker deployments put this in Redis or use a reverse-proxy limiter.
    """

    def __init__(self, max_attempts: int = 5, window_seconds: int = 900):
        self.max_attempts = max_attempts
        self.window = window_seconds
        self._failures: dict[str, deque] = defaultdict(deque)

    def _prune(self, key: str, now: float) -> deque:
        q = self._failures[key]
        while q and now - q[0] > self.window:
            q.popleft()
        return q

    def is_locked(self, key: str, now: float | None = None) -> bool:
        return len(self._prune(key, now or time.time())) >= self.max_attempts

    def record_failure(self, key: str, now: float | None = None) -> None:
        now = now or time.time()
        self._prune(key, now).append(now)

    def reset(self, key: str) -> None:
        self._failures.pop(key, None)

    def retry_after(self, key: str, now: float | None = None) -> int:
        now = now or time.time()
        q = self._prune(key, now)
        return int(self.window - (now - q[0])) if q else 0


def init_security(app: Flask) -> LoginThrottle:
    app.config.setdefault("CSRF_ENABLED", True)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        # Set COOKIE_SECURE=1 when serving over HTTPS (production).
    )
    app.jinja_env.globals["csrf_token"] = csrf_token
    throttle = LoginThrottle()

    @app.before_request
    def _csrf_protect():
        if not app.config["CSRF_ENABLED"] or request.method in SAFE_METHODS:
            return None
        sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
        expected = session.get("_csrf", "")
        if expected and hmac.compare_digest(str(sent), expected):
            return None
        logging.warning("CSRF check failed for %s %s", request.method, request.path)
        if request.is_json or request.path.startswith(("/api/", "/session/")):
            return jsonify({"error": "CSRF token missing or invalid"}), 400
        flash("Your session expired. Please try again.", "error")
        return redirect(url_for("index"))

    @app.after_request
    def _headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if request.path.startswith(("/api/", "/session/")):
            resp.headers.setdefault("Cache-Control", "no-store")  # health data must not be cached
        return resp

    return throttle
