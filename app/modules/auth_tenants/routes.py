"""Tenant registration, listing, and approval endpoints."""

from flask import Blueprint, jsonify, request

from app.db.store import approve_tenant, create_tenant, list_tenants

tenants_bp = Blueprint("tenants", __name__, url_prefix="/api/tenants")


@tenants_bp.get("")
def get_tenants():
    return jsonify({"tenants": list_tenants()}), 200


@tenants_bp.post("")
def register_tenant():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Institution 'name' is required."}), 400
    tenant = create_tenant(payload)
    return jsonify({"tenant": tenant}), 201


@tenants_bp.patch("/<int:tenant_id>/approve")
def approve_tenant_route(tenant_id: int):
    tenant = approve_tenant(tenant_id)
    if not tenant:
        return jsonify({"error": "Tenant not found."}), 404
    return jsonify({"tenant": tenant}), 200
