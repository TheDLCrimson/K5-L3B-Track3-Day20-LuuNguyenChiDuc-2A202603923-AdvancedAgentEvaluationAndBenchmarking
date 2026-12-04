# Report C-M1 — LuuNguyenChiDuc

Frozen at `2026-12-04T16:16:26+07:00` · benchmark `tau2-bench-retail` @ `7c1e4b9a2f05` · harness `dfb500aa405e` (git, dirty=False)

## 0. Pre-flight

- Benchmark pin verified: **True** (tree `f41886b8be0205b2…`)
- Harness matches instructor release `3f9d2c61b8a0`: **True**
- Dependencies match requirements.lock: **True** (Python 3.12.1)
- Slice checksums: retail_dev_task_ids.json=True, bfcl_fallback_task_ids.json=True, reference_score.json=True
- Pilot (3 tasks, n=1, cap $2): problems = none
- Fallback to BFCL multi-turn: **False** — Stay on tau2-bench retail: longest simulator failure streak 12.0 min (limit 15.0), spend $0.00 of $15.00 budget.

## 1. Audit of the 60-trajectory calibration slice (Gate 1)

| audit_label | count | share |
| --- | --- | --- |
| Valid | 38 | 0.6333 |
| Ambiguous-Instruction | 6 | 0.1 |
| Checker-Bug | 7 | 0.1167 |
| Simulator-Drift | 5 | 0.0833 |
| Env-Flake | 4 | 0.0667 |

Double audit (6 trajectories = 10 %): Cohen's κ = **0.3571**

| trajectory_id | primary_label | peer_label | final_label | rule |
| --- | --- | --- | --- | --- |
| traj_010 | Valid | Ambiguous-Instruction | Ambiguous-Instruction | ambiguity-wins |
| traj_024 | Simulator-Drift | Simulator-Drift | Simulator-Drift | agree |
| traj_029 | Env-Flake | Simulator-Drift | Env-Flake | evidence-wins |
| traj_035 | Valid | Valid | Valid | agree |
| traj_040 | Ambiguous-Instruction | Ambiguous-Instruction | Ambiguous-Instruction | agree |
| traj_058 | Checker-Bug | Valid | Checker-Bug | evidence-wins |

Exclusion log (task level):

| id | reason | trajectories |
| --- | --- | --- |
| retail_000 | Ambiguous-Instruction | traj_008 traj_040 traj_049 |
| retail_006 | Checker-Bug | traj_027 traj_032 |
| retail_007 | Ambiguous-Instruction | traj_010 |
| retail_011 | Ambiguous-Instruction | traj_033 traj_048 |
| retail_031 | Checker-Bug | traj_038 traj_046 traj_056 |

> TEAM NOTE: explain one Checker-Bug and one Simulator-Drift case in your own words (quote the trajectory).

**Checker-Bug: `traj_038` (`retail_031`), action Exclude.**
The order was paid with PayPal: `"payment_history": [{"amount": 396.47, "payment_method_id": "paypal_4187727"}]`.
The user asked for the refund on another card, and the agent answered "Per our policy, refunds can only go to the original payment method (paypal_4187727) or a gift card."
The agent then refunded to PayPal, which satisfies R3.
The golden answer instead refunds to `credit_card_1596825`, which is neither the original method nor a gift card.
The legacy checker still recorded a PASS because it compares only `{order_id: status}`.
A strict end-state check against this golden answer would fail the compliant agent, so the golden answer is wrong and the whole task leaves the benchmark.

**Simulator-Drift: `traj_009` (`retail_013`), action Flag.**
The assistant had only said "Thanks, I've verified your identity. Let me look into your request." when the user replied "Actually, never mind. ###STOP###".
The task expects an address change on `#W4279047`, and no write call was ever made.
The user simulator ended the conversation before the agent could act, so the run says nothing about the agent.
The legacy checker recorded a PASS because an address change does not alter any order status.
This is also a checker disagreement, but Simulator-Drift comes first in the precedence because the broken conversation is the root cause.

## 2. OFAT gap attribution (Gate 2)

| run | harness | simulator | model | trials | passes | pass_1 | delta_passes | delta_pass_1 | attribution |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Run 0 (Local) | team | local | team | 100 | 43 | 0.43 | | | |
| Run 1 | ref | local | team | 100 | 67 | 0.67 | 24 | 0.24 | Δ_Harness |
| Run 2 | ref | ref | team | 100 | 74 | 0.74 | 7 | 0.07 | Δ_Simulator |
| Run 3 (Ref) | ref | ref | ref | 100 | 90 | 0.9 | 16 | 0.16 | Δ_Model |
| Gap (Run 3 - Run 0) | | | | | | | 47 | 0.47 | |
| Reference (GV) | | | | 100 | 90 | 0.9 | | | |
| Replication residual (Ref - Run 3) | | | | | | | 0 | 0.0 | |

![waterfall](reports/waterfall_gap.png)

On the same 100 (task, trial) pairs, Run 0 (Local) scores pass^1 = 0.43 and Run 3 (Ref) scores pass^1 = 0.90, a total gap of +47.0 pp. Switching one factor at a time gives Δ_Harness = +24.0 pp (51.1% of the gap), Δ_Simulator = +7.0 pp (14.9% of the gap), Δ_Model = +16.0 pp (34.0% of the gap). The largest layer by |Δ| is Harness, so fixing the Harness layer is priority #1. These shares hold for the switching order harness, simulator, model, because OFAT does not separate interactions between factors. The replication residual against the GV reference (pass^1 = 0.90) is +0.0 pp (Reference minus Run 3).

## 3. Dev baseline (Gate 3)

Metadata: domain/SHA = `tau2-bench-retail`/`7c1e4b9a2f05`, N = 45, k = 4, n = 4, simulator = `usersim-ref-2026-08-20`, config = {'harness': 'team', 'simulator': 'ref', 'model': 'team'}

| metric | value | 95% CI |
| --- | --- | --- |
| pass^1 | 0.4722 | Wilson [0.4006, 0.545] |
| pass^4 | 0.3333 | bootstrap [0.2, 0.4667] |

pass^j curve: j=1: 0.472, j=2: 0.415, j=3: 0.372, j=4: 0.333

| unit economics | value |
| --- | --- |
| attempts (incl. retries) / trials / solved | 190 / 180 / 85 |
| target-agent cost, all attempts (USD) | 1.3636 |
| **cost per solved task (USD)** | 0.0160 |
| **latency per solved task (s)** | 25.89 |
| P50 / P95 latency of solved trials (s) | 12.62 / 19.39 |
| eval overhead — user simulator (USD) | 1.0714 |

### 5-bucket failure breakdown

| rank | bucket | count | share | leverage | priority_score |
| --- | --- | --- | --- | --- | --- |
| 1 | Harness / Infra Error | 70 | 0.7368 | 0.9 | 0.6631 |
| 2 | Tool Schema / Arg Error | 9 | 0.0947 | 0.7 | 0.0663 |
| 3 | Policy / Reasoning Violation | 7 | 0.0737 | 0.6 | 0.0442 |
| 4 | Context / State Tracking Loss | 8 | 0.0842 | 0.4 | 0.0337 |
| 5 | Simulator / Ambiguity Breakdown | 1 | 0.0105 | 0.2 | 0.0021 |
| 6 | Other | 0 | 0.0 | 0.0 | 0.0 |

'Other' share = 0.0% (gate: ≤ 15 %). Top-2 for sprint N21: **Harness / Infra Error**, **Tool Schema / Arg Error**.

> TEAM NOTE: for each of the top-2 buckets, describe the concrete fix you will ship in N21 and the metric you expect to move.

**1. Harness / Infra Error (70 of 95 failures).**
In 67 of them a tool result was truncated, no write succeeded, and the run ended in a transfer to a human.
The team harness cuts tool output at 545 characters.
In `retail_001` trial 0 an order result ends with `"stat ...[truncated by harness]`: the keys arrive in alphabetical order, so `status` is lost, and the agent says "I couldn't find a delivered order containing the Smart Watch."
Fix: replace the character cut with a compact projection of each result that always keeps `status`, `items` and `payment_history` for orders and `orders` and `payment_methods` for users, and drops low-value fields such as `address` and `email`.
The other 3 failures (`infra_error`) are tool timeouts.
Two are on read-only tools (`get_user_details`, `get_order_details`), which will be retried with a bounded backoff.
The third is on `cancel_pending_order` (`retail_030`), a write that must never be retried blindly, so the harness will re-read the order status first and repeat the call only if the order is still pending.
Metrics expected to move: this bucket's count down, pass^1 up from 0.4722 and pass^4 up from 0.3333.
If all 67 truncation failures turned into passes, pass^1 would reach 152 / 180 = 0.844, which is a ceiling and not a forecast.
Guardrails: cost per solved task (0.0160 USD) and latency per solved task (25.89 s), since longer results add input tokens.
The Policy bucket (7) may also grow, because more runs will reach a write and the team prompt does not state R3, so R3 belongs in the prompt or in a pre-write check.

**2. Tool Schema / Arg Error (9 of 95 failures).**
All 9 are write calls missing a required argument (`address` 5, `reason` 2, `payment_method_id` 2), and all end in a transfer without a successful retry.
Fix: validate every write call against the tool schema before executing it, return an error that names the missing argument, and allow at most 2 corrected calls before transferring.
Metrics expected to move: this bucket's count down and pass^1 up, with a ceiling of 94 / 180 = 0.522 for this fix alone.
Guardrails: attempts per trial, cost per solved task and the Policy bucket.

**How N21 will be measured.**
Each fix ships as its own commit and is run on the same 45 clean tasks, with n = 4, the same seed and the same model snapshots, inside the 27.40 USD cap.
Results are compared with this baseline task by task, and pass^4 is reported with its interval (baseline 95% CI 0.200 to 0.467).

## 4. Frozen manifest (Gate 4)

- target model `acme-agent-8b-2026-10-01`, simulator `usersim-ref-2026-08-20`
- system prompt sha256 `d86a2784c728a8b6…`
- protocol k=4, n=4, hard budget cap N21–N23 = **$27.40**

## 5. AI use

| kind of use | how an AI assistant supported the work |
| --- | --- |
| Implementation | Wrote the lab's TODO blocks from their docstring specifications and ran the pipeline. |
| Drafting | Drafted `reports/manual_audit_notes.md` from the trajectories and the TEAM NOTE sections of this report. |
| Checking | Ran the public tests, pin and checksum checks, spot checks of judgement calls against the logs, and a visual check of the waterfall chart. |
| Explanation | Explained the results and design choices in preparation for the TA questions. |
| Student | Directed the work part by part and made the repository commits. |
