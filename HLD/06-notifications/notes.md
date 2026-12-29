---
title: Notification system
priority: 1
jd: Microservices / distributed systems, Kafka / messaging
---
## Keywords to say
one API, many channels · queue per channel and priority · preferences, quiet hours · template · idempotency key · retry with backoff, dead letter queue · provider limits, second provider · delivery status by webhook · fan-out for campaigns · one-time codes first

## 30-second answer
Services report an **event**, and the notification service decides who receives what on which channel. It checks preferences and duplicates, fills the template and puts a job into a **queue per channel and priority**. Workers send through providers for e-mail, SMS and push. So a slow SMS provider does not hold up e-mails, and a one-time code overtakes a campaign with a million recipients. Errors that pass are **repeated with growing distance**, permanent ones go to the **dead letter queue**. An **idempotency key** ensures that repetition does not send twice.

## Learn
### Requirements and numbers
E-mail, SMS, push, in the app. 10 million a day are 100 per second, but a campaign brings 1 million within minutes. One-time codes within 10 seconds, campaigns within an hour. Nothing important may be lost, duplicates rare.

### Draw it
{{diagram: notify}}

1. **Services → API.** "One entry for all, with an idempotency key."
2. **Preferences and templates.** "May we, in which language, at this hour?"
3. **Queues.** "Separate per channel, urgent and campaign apart."
4. **Workers → providers.** "At the pace that the provider allows."
5. **Status and dead letter queue.** "So we know what arrived."

### The core in code
{{code: notify.py#accept}}

{{code: notify.py#worker}}

## Interview questions
### Why separate queues?
Isolation. Otherwise one slow provider or one campaign blocks everything. Different numbers of workers per queue, too.

### How do you prevent a user from getting the same message twice?
Idempotency key from the caller, for example `order-123-shipped`, with a unique index. One gap remains: the provider has sent, but its answer was lost. If the provider supports a key as well, pass it on. Otherwise decide per type: rather twice, or rather not at all.

### Which errors do you repeat?
Time limit, 429, 5xx: yes, with exponential distance and jitter. Invalid number, unsubscribed: no, mark the address as invalid.

### The SMS provider fails. What now?
Circuit breaker, switch to the second provider, for urgent messages another channel. Afterwards do not send everything at once, and drop expired codes.

### How do you send to 10 million users?
Divide: a job per 1,000 recipients, produced from the list step by step. Limit the rate so that the shop survives the visitors who click.

### How do you handle quiet hours and time zones?
Time zone per user, check just before sending. Security messages ignore quiet hours.

### How do you know that something arrived?
Providers report by webhook: delivered, opened, bounced. Store as events, check the signature, and accept duplicates and wrong order.

### What do you measure?
Time from event to handover at p99 per type, age of the oldest job in each queue, error rate per provider, share of dead letters, unsubscriptions.

### How would you test it?
Provider replaced by a stand-in that can be slow, answer 429, fail, answer twice. Worker killed after sending and before confirming. Campaign and codes at the same time: do codes stay under 10 seconds? Templates in all languages, long names, missing fields. **Never** real recipients in test environments: a list of permitted addresses enforced in the code.

## Traps
- Sending directly from the order service.
- One queue for everything.
- Repeating without expiry: a login code that arrives after an hour.

## Lead angle
The worst incident here is not a failure but a **mistake sent to everybody**. Ask for an approval step, a test group, a rate limit and a stop button for campaigns, and test the stop button.
