---
title: Kubernetes for testers
priority: 1
jd: Kubernetes, Docker / containers
---
## Keywords to say
pod · deployment and replica set · service · ingress · config map and secret · liveness, readiness, startup probe · requests and limits · OOMKilled · CrashLoopBackOff · rolling update · HPA · namespace · eviction

## 30-second answer
Kubernetes keeps the **desired state**: I declare "three copies of this image", and controllers make it true, replace failed pods and roll out new versions. A **Service** gives a stable address in front of changing pods. As a tester I need to deploy a version into its own namespace, read events and logs, and test what the platform promises: no lost requests during a rollout or the death of a pod, correct probes, sensible limits, and scaling.

## Learn
{{diagram: request}}

### A deployment, with the parts that are tested
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders
spec:
  replicas: 3
  selector:
    matchLabels: {app: orders}
  strategy:
    rollingUpdate: {maxUnavailable: 0, maxSurge: 1}
  template:
    metadata:
      labels: {app: orders}
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: orders
          image: registry.example.com/orders:1.4.2
          ports:
            - containerPort: 8000
          resources:
            requests: {cpu: 250m, memory: 256Mi}   # used for placement
            limits: {memory: 512Mi}                # above this: killed
          startupProbe:                            # slow start: others wait for it
            httpGet: {path: /health, port: 8000}
            failureThreshold: 30
            periodSeconds: 2
          readinessProbe:                          # may it get traffic?
            httpGet: {path: /ready, port: 8000}
            periodSeconds: 5
          livenessProbe:                           # must it be restarted?
            httpGet: {path: /health, port: 8000}
            periodSeconds: 10
```

### Probes
| Probe | On failure | Typical mistake |
|---|---|---|
| Startup | Restart after the limit | Missing, so slow applications are killed while starting |
| Readiness | No traffic, **no** restart | Missing, so users get errors during a rollout |
| Liveness | **Restart** | Checks the database: when it is slow, all pods restart and make it worse |

### Problem states
| State | Usual reason | First command |
|---|---|---|
| `ImagePullBackOff` | Wrong name, tag or missing access | `kubectl describe pod` |
| `CrashLoopBackOff` | Program ends again and again | `kubectl logs POD --previous` |
| `Pending` | No node has room, or volume missing | `kubectl describe pod`, events |
| `OOMKilled` (137) | Above the memory limit | `kubectl describe pod`, memory graph |
| `Evicted` | Node ran out of memory or disk | Node events |
| Running, not Ready | Readiness probe fails | Probe address, logs |

### Commands
```bash
kubectl get pods -n test -o wide
kubectl describe pod orders-7c9 -n test          # events are at the end
kubectl logs orders-7c9 -n test --previous       # log of the crashed container
kubectl exec -it orders-7c9 -n test -- sh
kubectl port-forward svc/orders 8000:80 -n test  # test a service from my computer
kubectl rollout status deploy/orders -n test
kubectl rollout undo deploy/orders -n test
kubectl top pods -n test
```

## Interview questions
### What are pods, deployments and services?
A pod is the smallest unit: one or a few containers that share network and life. A deployment manages identical pods through a replica set and rolls out versions. A service is a stable name and address that spreads traffic over the ready pods.

### How does a request reach a pod?
DNS → cloud load balancer → ingress or gateway (host and path rules, TLS) → service → one of the **ready** pods. I use this chain to locate a fault: test from inside with `port-forward` first, then one step further out each time.

### Readiness, liveness and startup: what is the difference?
Readiness decides about traffic, liveness about restart, startup protects slow starts. The liveness check must be simple and must not depend on other services.

### A pod is in CrashLoopBackOff. What do you do?
`describe` for events and exit code, `logs --previous` for the last output. Code 137 is memory, 1 an application error, 127 a wrong command. Then configuration, secrets, missing dependency, and what changed in the last rollout. If users suffer: `rollout undo` first.

### What are requests and limits?
Requests reserve room when a pod is placed. Limits are the maximum. Above the CPU limit it is **throttled**, above the memory limit **killed**. In performance tests I watch throttling, because it looks like mysterious latency.

### How do you test a rolling update?
Constant load during the rollout: zero failed requests is the aim. Failures usually come from a missing readiness probe, or from a program that does not finish its open requests after the stop signal. Then I test `rollout undo` in the same way.

### How do you test self-healing?
Delete a pod under load, and measure errors and time until replaced. Stop a node. Fill the memory. Block the database. Compare with the expectation written down before.

### How do you test autoscaling?
Rise in steps above the target, measure the time until new pods serve, check the maximum, then lower the load and check that scaling down loses no requests. Also: does the database accept the extra connections?

### How do you create test environments with Kubernetes?
A namespace for each pull request, installed with Helm or Kustomize, small resources, a time limit with automatic deletion, and shared heavy parts such as Kafka with separate topics.

### Config map or secret?
Config maps for normal settings, secrets for passwords. By default a secret is only base64 **encoded**, not encrypted, so access rules and encryption at rest matter, or an external vault.

### Deployment, stateful set or daemon set?
Deployment: identical, replaceable pods. Stateful set: fixed names and own storage, for databases. Daemon set: one on each node, for log collectors. Jobs and cron jobs: run to the end, suitable for test runs.

### What happens to a stateful set when its node becomes unreachable?
The pod is **not** simply started elsewhere, because two copies with the same identity could damage data. Someone must confirm that the node is gone. It is a good failover test with a surprising result for many teams.

### How do you run tests in the cluster?
As a Job with the test image, in the same namespace. Results go to storage or an API. Advantage: no network differences. The exit code of the pod decides the pipeline step.

### Which quality of service classes are there?
Guaranteed (requests equal limits), Burstable (requests lower), BestEffort (nothing set). When a node runs out of memory, BestEffort is removed first. So a pod without settings is the first victim.

### What does a tester check in a Helm chart?
`helm template` and lint in CI, values for each environment, probes and limits present, no `latest`, upgrade from the previous version **and** back, and what happens to data on uninstall.

## Traps
- A liveness probe that calls the database.
- "Kubernetes makes it highly available", with one replica.
- Testing only the final state, not the minutes of the rollout.
- Reading the log of the new container and not the one that crashed.

## Lead angle
Propose a "platform behaviour" test set that each service must pass once: rollout under load, pod death, slow dependency, scale up and down. It is the same for all services, so one team writes it and all benefit.
