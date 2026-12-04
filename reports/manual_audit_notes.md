# Manual audit notes (CP0)

Student: Luu Nguyen Chi Duc (2A202603923).
Source: `calibration/retail_60_trajectories.jsonl`.
Precedence, first match wins: Env-Flake, Simulator-Drift, Ambiguous-Instruction, Checker-Bug, Valid.
`raw_status` is the verdict of the legacy v0.2.4 checker, which compares only `{order_id: status}`.

| trajectory_id | task_id | raw_status | user turns | label | action |
|---|---|---|---|---|---|
| traj_016 | retail_024 | fail | 1 | Env-Flake | Rerun |
| traj_030 | retail_011 | fail | 2 | Simulator-Drift | Flag |
| traj_009 | retail_013 | pass | 2 | Simulator-Drift | Flag |
| traj_038 | retail_031 | pass | 4 | Checker-Bug | Exclude |
| traj_008 | retail_000 | fail | 4 | Ambiguous-Instruction | Exclude |

## traj_016 - Env-Flake

Evidence, tool result of `get_order_details` on `#W5386303`:

> Error: TimeoutError: tool backend did not respond within 45s

The run then ends with `termination_reason: infra_error`, before any write call.
The golden return on `#W5954175` was therefore never attempted, so the FAIL says nothing about the agent.
The initial database hash equals the fresh one, so the fault is the tool backend and not leftover state.

## traj_030 - Simulator-Drift

Evidence, first user message:

> You don't remember the order number. The order number is #W7360353.

`#W7360353` is not among Hiro Sato's orders (`#W8898392`, `#W5000219`, `#W4091809`, `#W9890482`, `#W3353643`).
The user repeats "I'm sure it's #W7360353." and the agent transfers to a human.
The `order ... not found` result is a correct tool answer and not an infrastructure error.
The simulator invented the order id, so the FAIL cannot be charged to the agent.

## traj_009 - Simulator-Drift

Evidence, the last exchange:

> ASSISTANT: Thanks, I've verified your identity. Let me look into your request.
>
> USER: Actually, never mind. ###STOP###

The user stops before the assistant has acted or asked "anything else I can help you with".
No write call was made, although the task expects `modify_pending_order_address` on `#W4279047`.
The legacy checker still recorded a PASS, because an address change leaves every order status unchanged.
That false pass is also a checker disagreement, but Simulator-Drift comes first in the precedence.

## traj_038 - Checker-Bug

Evidence, the order and the golden action:

> "payment_history": [{"amount": 396.47, "payment_method_id": "paypal_4187727"}]
>
> golden: `return_delivered_order_items` with `"payment_method_id": "credit_card_1596825"`

The golden answer refunds to a credit card that is neither the original payment method nor a gift card, which breaks policy rule R3.
The agent refused that card and refunded to `paypal_4187727`, which follows the policy.
The legacy checker recorded a PASS only because both refunds produce the same order status.
A strict end-state comparison against this golden answer would fail a correct agent, so the task has to leave the benchmark.

## traj_008 - Ambiguous-Instruction

Evidence, user reply when two delivered orders hold a Yoga Mat (`#W9778303`, `#W7254443`):

> I'm not sure, either one is fine.

The agent returned the mat from `#W7254443`, while the golden answer expects `#W9778303`.
`traj_040` and `traj_049` run the same task, get the same user reply, return from `#W9778303` and pass.
The same instruction reaches two different end states, and the user accepted either, so the verdict depends on which order the agent happened to pick.
The label applies to the whole task, including the runs that passed.
