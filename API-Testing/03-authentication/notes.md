---
title: Testing authentication and authorisation
priority: 1
jd: API testing (REST), Security testing
---
## Keywords to say
authentication and authorisation · OAuth 2.0 · OpenID Connect · authorisation code with PKCE · client credentials · JWT: header, payload, signature · expiry and refresh · scope · broken object level authorisation · role matrix · revocation

## 30-second answer
**Authentication** asks who you are, **authorisation** asks what you may do. I test sign-in with missing, wrong, expired and changed tokens, and I test permission with a **matrix**: each role against each action, plus the test that finds the most serious defects, which is user A using user B's object ID. A JWT is only **signed, not encrypted**, so I also check that it carries nothing secret and that the server really verifies it.

## Learn
### Methods compared
| Method | How | Good for | Watch |
|---|---|---|---|
| Basic | Name and password in each request, only encoded | Internal tools over TLS | Password in every call |
| API key | Fixed secret string | Server to server, simple | No user, seldom rotated |
| Session cookie | Server stores the session | Websites | CSRF, cookie flags |
| JWT bearer | Signed statement, checked without a database | APIs, microservices | Hard to revoke early |
| OAuth 2.0 | Limited access given to an application | Third parties, mobile, SPA | Many flows |
| OpenID Connect | Identity on top of OAuth 2.0 | "Sign in with …" | ID token is not an access token |
| mTLS | Both sides show certificates | Service to service | Expiry of certificates |

### OAuth 2.0 flows
| Flow | When |
|---|---|
| Authorisation code + **PKCE** | A person signs in: web, mobile |
| Client credentials | Machine to machine. The simplest for API tests |
| Refresh token | New access token without a new sign-in |
| Implicit, password | Outdated. Do not use |

### Inside a JWT
`header.payload.signature`, each part base64url encoded. The payload holds claims: `sub` (who), `exp` (until when), `iss` (who issued it), `aud` (for whom), and scopes or roles.

{{code: jwt_checks.py#verify}}

### Attacks to try on a JWT
| Change | Expected |
|---|---|
| Payload changed, old signature | 401 |
| `alg` set to `none`, no signature | 401 |
| Expired by one second, or by an hour | 401, small clock tolerance allowed |
| Token for another service (`aud`) | 401 |
| Token after sign-out or password change | 401, or short life accepted as a documented risk |

## Interview questions
### What is the difference between authentication and authorisation? Give a test for each.
Authentication: call with an expired token → 401. Authorisation: a valid token of a normal user on an administrator endpoint → 403. The first proves identity, the second permission.

### Compare Basic authentication, API keys, OAuth 2.0 and JWT.
Use the table. A frequent mix-up: OAuth is a **process** for giving access, and JWT is a **format** for a token. OAuth can use JWTs, but does not have to.

### What is inside a JWT, and what do you test?
Three parts. Tests: the table above, no personal data in the payload, sensible lifetime, and that rights come from the server's rules when roles change. Anybody can read the payload, so "it looks scrambled" is no protection.

### How do you test token expiry and refresh?
Ask for a short lifetime in the test environment, or move the clock in a component test, instead of waiting an hour. Check: valid before, 401 after, refresh gives a new one, the old refresh token no longer works when rotation is used, and parallel requests during a refresh all succeed.

### What is PKCE?
The application creates a random secret, sends its hash at the start of the sign-in and the secret itself at the end. A stolen authorisation code is useless without the secret. It is recommended for all clients, not only for mobile ones.

### How do you test for broken object level authorisation?
Two users of the same role. A creates an object, and B tries to read, change, delete and list it, with the ID in path, query and body. I generate this for each endpoint from the OpenAPI file. It is number one on the OWASP API list, since each endpoint must check it separately and one is easily forgotten.

### How do you test roles and permissions with 5 roles and 40 endpoints?
A matrix in a file: role, endpoint, allowed or not. A parametrised test runs all 200 combinations. New endpoints without a row fail the build. The matrix is reviewed by the product owner, because it is a business rule.

### Where do cookies fit in?
Session cookies for browsers. Check the flags: `HttpOnly` (not readable by scripts), `Secure` (only over TLS), `SameSite` (limits requests from other sites). Then CSRF protection for changing requests, and a new session ID after sign-in.

### How do you handle MFA and single sign-on in automation?
Not by automating someone else's sign-in page. A test user with a time-based code generated in the test, a test identity provider, or a token obtained directly by client credentials. One real journey stays as a scheduled check.

### Where do you keep credentials for tests?
In the CI secret store or a vault, injected as environment variables, different for each environment, with little rights, rotated, masked in logs. Never in the repository, even a private one. If one leaks, first revoke it, then clean up.

### How do you test sign-out?
The token or session must stop working on the server. Copy it before signing out and use it afterwards. With JWTs, ask how early revocation works: short life, block list, or not at all.

### How do you test sign-in itself for abuse?
Limit after repeated failures, the same message for "unknown user" and "wrong password", similar response time for both, a safe reset link that works once, and an alert for many failures.

### A user reports random 401 errors. What do you check?
Clock differences between servers, a refresh race when several requests renew at once, one instance with an old signing key, cached tokens, and a load balancer without shared session. I compare failures by instance first.

## Traps
- "JWT is encrypted."
- Testing only with an administrator account.
- Checking that the button is hidden, but not that the API refuses.
- Using real people's accounts in tests.

## Lead angle
Make the permission matrix part of the definition of done. It is the cheapest security test there is, and it answers the question an auditor asks first.
