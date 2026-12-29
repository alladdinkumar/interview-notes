---
title: Test data and test environments
priority: 2
jd: Test data management, Docker / containers
---
## Keywords to say
synthetic data · data masking · seeding · data builder · ephemeral environment · environment parity · infrastructure as code · service virtualisation · data isolation · referential integrity

## 30-second answer
Tests are only as reliable as their data and environment. I create data **through the API or builders inside each test**, so tests are independent and can run in parallel. Production data is used only when masked and approved. Environments are defined as code, ideally created for each pull request and destroyed after, with third parties stubbed. For performance, the **size and shape** of the data matter as much as the number of users.

## Learn
### Ways to get test data
| Approach | Good for | Watch out for |
|---|---|---|
| Builder or factory in the test | Functional tests | Slow if created through the UI |
| Seed script or database snapshot | Reference data, large sets | Goes stale when the schema changes |
| Masked production copy | Realistic volume and odd cases | Privacy law, size, re-identification |
| Synthetic generator | Load tests, rare cases, no privacy risk | Too tidy, misses real distribution |
| Shared accounts | Almost nothing | Tests break each other |

### Masking rules
- Mask **before** data leaves production, not after it arrives.
- Keep the format and the relations: the same customer gets the same fake ID in every table.
- Keep the distribution, or performance results change.
- Free-text fields hide personal data. Replace them completely.

### Data for performance tests
1. **Volume:** a query that is instant on 10,000 rows can scan 100 million in production.
2. **Skew:** a few customers own most of the orders. Uniform random data hides hot rows.
3. **Variety:** one search term repeated is served from cache and flatters the result.
4. **Consumption:** a load test uses up data such as unpaid orders. Generate enough, and reset between runs.

### Environments
| Environment | Purpose | Lifetime |
|---|---|---|
| Local | Developer with containers and stubs | Minutes |
| Pull request | Isolated copy of the changed service | Hours |
| Integration | Real services together | Permanent, reset nightly |
| Performance | Production-like size, nothing else running | Created for the test |
| Production | Canary, synthetic checks | Permanent |

**Parity** means the same versions, configuration, topology and data shape. The size may be smaller, but state the scale and do not multiply results blindly.

## Interview questions
### How do you manage test data?
Each test creates what it needs through the API with a builder, with unique identifiers. Read-only reference data is seeded with the environment. Large sets for performance come from a generator in the repository. Nothing depends on data another test left behind.

### How do you handle sensitive data in test environments?
Synthetic by default. When real data is truly needed: approval, masking at the source, access control, expiry, and an audit trail. Test environments usually have weaker security, so personal data there is a breach waiting to happen.

### How do you test microservices that each have their own database?
Never write into another service's tables. Create data through each service's public API or events, so its rules apply. For a single service, seed its own database in a container and stub the neighbours. For journeys, a small set-up library creates a consistent customer across services.

### Several teams share one unstable staging environment. How do you fix it?
Short term: an owner, a booking rule, a health check that runs before suites, and automatic redeploy each night. Long term: remove the need. Most tests move to ephemeral environments with only the changed service real. Staging is left for the few journeys that need everything.

### How do you make an environment ready for CI?
Containers defined in the repository, a readiness check instead of a fixed wait, migrations and seed as part of start-up, and removal at the end even after failure. Testcontainers does this well for databases and queues.

### Our test environment is a quarter of the size of production. Are the performance results useful?
Yes for **comparison**: this build against the last. Not for predicting capacity by multiplying by four, because locks, caches, connection limits and networks do not scale linearly. For capacity, test at two or three sizes, fit the trend, and validate once at full size, or measure in production with a controlled ramp.

### How do you clean up data?
I prefer isolation to cleaning: unique data that does no harm if left behind, and an environment that is reset. If cleaning is needed, it runs in a fixture's teardown and is safe to repeat. Cleaning only at the end of a test fails when the test crashes.

### What is service virtualisation?
A stand-in for a dependency that behaves realistically: responses, delays, errors, sometimes state. Use it when the real one is costly, limited, unstable or not built yet. The risk is drift from reality, so contract tests or a scheduled run against the real sandbox must keep it honest.

### How do you test date-dependent features, such as monthly billing?
Make the clock an input. In unit and component tests, inject a fixed time. In integrated environments, offer a protected test hook, or create data dated in the past. Then test month ends, leap days, daylight saving changes, and two time zones.

## Traps
- "We copy production to staging" without the word masking.
- Performance results from an almost empty database.
- Tests that need to run in order because they pass data to each other.
- Assuming a smaller environment scales linearly.

## Lead angle
Treat environment availability as a measured service: uptime, time to create, failures caused by environment. If 20% of red builds are environment problems, that is a better investment than another hundred tests.
