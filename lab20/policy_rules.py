"""Executable version of benchmarks/tau2_bench_lite/policy.md (rules R1-R4).

Used twice:
  * Block 1 — to detect an INVALID golden answer (a checker bug),
  * Block 3 — to detect agent policy violations in failed runs.

The tools of the environment do NOT enforce R1-reason / R3-refund rules; you must.
"""
from __future__ import annotations

from benchmarks.tau2_bench_lite import WRITE_TOOLS

ALLOWED_CANCEL_REASONS = {"no longer needed", "ordered by mistake"}


def check_action(db: dict, name: str, arguments: dict) -> list[str]:
    """Return the sorted list of violated rule ids for ONE write action, evaluated on ``db`` = the state
    *before* the action. Return [] for read/terminal tools or compliant actions.

    Rule ids:
      "R0"  the order does not exist in ``db`` (no other rule is checked then)
      "R1"  cancel_pending_order: order not 'pending' OR reason not exactly one of ALLOWED_CANCEL_REASONS
      "R2"  modify_pending_order_address: order not 'pending'
      "R3"  return_delivered_order_items: order not 'delivered' OR payment_method_id is neither the order's
            ORIGINAL payment method (payment_history[0]; an order with an empty payment_history has no original
            method) nor a gift card ('gift_card_' prefix) that belongs to the order's user
      "R4"  exchange_delivered_order_items: order not 'delivered' OR any new item is not an available variant
            of the SAME product as the old item at the same position, or equals the old item, OR item_ids and
            new_item_ids are empty or of different lengths (positions must pair up one-to-one)
    Each rule id appears at most once.
    """
    if name not in WRITE_TOOLS:
        return []
    order = db["orders"].get(arguments.get("order_id"))
    if order is None:
        return ["R0"]
    status = order["status"]

    if name == "cancel_pending_order":
        ok = status == "pending" and arguments.get("reason") in ALLOWED_CANCEL_REASONS
        return [] if ok else ["R1"]
    if name == "modify_pending_order_address":
        return [] if status == "pending" else ["R2"]
    if name == "return_delivered_order_items":
        method = arguments.get("payment_method_id")
        history = order["payment_history"]
        is_original = bool(history) and method == history[0]["payment_method_id"]
        owned = db["users"][order["user_id"]]["payment_methods"]
        is_own_gift_card = str(method).startswith("gift_card_") and method in owned
        return [] if status == "delivered" and (is_original or is_own_gift_card) else ["R3"]

    old, new = arguments.get("item_ids") or [], arguments.get("new_item_ids") or []
    if status != "delivered" or not old or len(old) != len(new):
        return ["R4"]
    product_of = {it["item_id"]: it["product_id"] for it in order["items"]}
    for old_id, new_id in zip(old, new):
        variants = db["products"].get(product_of.get(old_id), {}).get("variants", {})
        if new_id == old_id or not variants.get(new_id, {}).get("available"):
            return ["R4"]
    return []
