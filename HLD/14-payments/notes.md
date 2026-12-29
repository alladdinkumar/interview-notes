---
title: Payment system
priority: 2
jd: Microservices / distributed systems, API testing (REST), SQL / databases
---
## Keywords to say
idempotency key · double entry: sum is always zero · amounts as integers of the smallest unit · state machine · authorise, capture, refund · webhook: signed, repeated, out of order · reconciliation · saga, compensation · PCI DSS, token · unknown is not failed

## 30-second answer
Here correctness comes before speed. Each payment has an **idempotency key**, so repeating never charges twice. It passes through a **state machine**, stored before and after each external call. The provider may be slow: a timeout means **unknown** and not failed, so I ask again with the same key. Money movements are written to a **ledger with double entry**, which is only added to, never changed, and its sum is always zero. Every day a **reconciliation** compares our ledger with the provider's statement. Card data stay with the provider, we store only a token.

## Learn
### Requirements and numbers
Pay, refund, status, history. 1 million payments a day, only 12 per second, at sales 1,000. So the challenge is not the load but the correctness, traceability and failures of others.

### Draw it
{{diagram: payments}}

1. **Shop → payment service.** "With an idempotency key."
2. **Database.** "State and ledger in **one** transaction."
3. **Provider.** "Grey and dashed: outside our control."
4. **Webhook back.** "The real result often comes later."
5. **Outbox → events.** "Order, e-mail, accounting."
6. **Reconciliation at night.** "Trust, but check."

### The core in code
{{code: payments.py#pay}}

{{code: payments.py#check}}

## Interview questions
### How does an idempotency key work?
Client creates it per **intention** to pay. Server stores key, a hash of the content and the result, with a unique index. Same key, same content: stored answer. Same key, other content: error. If the first is still running: 409, or wait.

### The provider does not answer within the time. What do you do?
State "unknown". Ask for the status or repeat with the same key, until it is clear. Never report "failed" to the customer or start a second payment with a new key.

### What is double entry?
Each movement has at least two lines that add up to zero: customer −100, merchant +97, fee +3. Errors show up at once, history is complete. Corrections are new entries.

### Why not `float` for money?
0.1 + 0.2 ≠ 0.3. Integers in the smallest unit with currency, or exact decimal numbers. Watch out: not all currencies have two decimal places.

### Two-phase commit or saga?
Two-phase commit does not work across external providers and blocks. Saga: a chain of local transactions, each with a compensation, for example capture → order fails → refund.

### What do you consider with webhooks?
Check the signature, store and answer 200 at once, then process. They arrive repeatedly and in wrong order: so states may only move forward. If one is missing: ask yourself.

### What is reconciliation?
Automatic comparison of our entries with the provider's file. Differences: only with us, only with them, other amount. Each has a defined path and an owner.

### What does PCI DSS mean for the design?
Card number never touches our servers: entry field of the provider, we receive a token. So the audited area stays small. No card data in logs, in test data too.

### How would you test a payment system?
**Invariants** after each test: sum of the ledger is zero, no payment captured twice, state permitted. Errors at every step: timeout before and after charging, process killed between two steps, webhook twice, late, before the answer. Parallel clicks. Amounts: 0, 1, maximum, rounding with fees, currencies. Refund larger than the payment. Provider's sandbox plus a simulator for nasty cases. Load test only against the simulator.

### How do you release changes to it?
Behind a switch, first own staff, then 1 per cent, compare success rate and reconciliation. Keep the old path until a full billing cycle has passed.

## Traps
- "Timeout = failed."
- Updating a balance without an entry in the ledger.
- Real cards in test environments.

## Lead angle
Agree on one alarm with the business side: success rate by provider and payment method compared with the same hour last week. It reports most payment incidents earlier than any technical measure.
