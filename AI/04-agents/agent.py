"""An agent loop with real limits. The model is a stand-in, so the control logic can be tested."""


class NeedsApproval(Exception):
    pass


# @@ loop
def run_agent(model, tools, goal, max_steps=6, approve=lambda call: False, dangerous=()):
    """model(history) returns {"tool": name, "args": {...}} or {"answer": text}. Returns (outcome, history)."""
    history, seen = [("goal", goal)], set()
    for _ in range(max_steps):
        step = model(history)
        if "answer" in step:
            return step["answer"], history
        name, args = step["tool"], step["args"]
        call = (name, tuple(sorted(args.items())))
        if name not in tools:                                  # invented tool: tell it, do not crash
            history.append(("error", f"no tool '{name}'. Available: {', '.join(tools)}"))
        elif call in seen:
            return "stopped: repeating itself", history
        elif name in dangerous and not approve(call):          # enforced here, not in the prompt
            return f"stopped: {name} needs approval", history
        else:
            seen.add(call)
            try:
                history.append((name, tools[name](**args)))
            except Exception as e:
                history.append(("error", f"{name} failed: {e}"))
    return "stopped: step limit", history
# @@ end


if __name__ == "__main__":
    orders = {"17": {"total": 900, "status": "paid"}}

    def refund(order_id):
        orders[order_id]["status"] = "refunded"
        return "done"

    tools = {"get_order": lambda order_id: orders[order_id], "refund": refund}

    def script(*steps):
        it = iter(steps)
        return lambda history: next(it)

    look, pay = {"tool": "get_order", "args": {"order_id": "17"}}, {"tool": "refund", "args": {"order_id": "17"}}
    out, _ = run_agent(script(look, pay), tools, "refund 17", dangerous=["refund"])
    assert out == "stopped: refund needs approval" and orders["17"]["status"] == "paid"      # nothing happened
    out, h = run_agent(script(look, pay, {"answer": "Refunded"}), tools, "refund 17", dangerous=["refund"], approve=lambda c: True)
    assert out == "Refunded" and orders["17"]["status"] == "refunded" and [x[0] for x in h] == ["goal", "get_order", "refund"]
    assert run_agent(lambda h: look, tools, "x")[0] == "stopped: repeating itself"
    n = iter(range(99))
    assert run_agent(lambda h: {"tool": "get_order", "args": {"order_id": str(next(n))}}, tools, "x")[0] == "stopped: step limit"
    out, h = run_agent(script({"tool": "drop_db", "args": {}}, {"answer": "ok"}), tools, "x")
    assert out == "ok" and "no tool 'drop_db'" in h[1][1]
