---
title: AWS for test leads
priority: 2
jd: AWS, Azure / GCP, SQL / databases
---
## Keywords to say
region and availability zone · VPC, subnet, security group · IAM role, least privilege · EC2, ECS, EKS, Lambda · S3 · SQS, SNS, EventBridge · RDS Multi-AZ · CloudWatch, X-Ray · cost tags · LocalStack, moto

## 30-second answer
I know the services from the tester's side: where the application runs (EC2, containers, Lambda), where data is (S3, RDS, DynamoDB), how parts talk (SQS, SNS), who may do what (**IAM**), and where I see what happened (**CloudWatch**, X-Ray). In the cloud I additionally test permissions, configuration, retries, limits, failure of a zone, and **cost**. Fast tests use emulators such as moto or LocalStack, but IAM and limits are only proved in a real account.

## Learn
### Services in one line, and the test idea
| Service | What it is | Test idea |
|---|---|---|
| EC2 | Virtual servers | Ends suddenly: does the group replace it? |
| Lambda | Functions on demand | Cold start, time limit of 15 minutes, called twice |
| ECS / EKS | Containers / Kubernetes | Rollout under load |
| S3 | Object storage | Public access blocked, version, life cycle |
| RDS / Aurora | Managed SQL | Failover time, restore from backup |
| DynamoDB | Key-value store | Hot key, throttling |
| SQS | Queue | Duplicate, dead-letter queue, visibility timeout |
| SNS / EventBridge | Send to many / rules for events | Filters, retry |
| API Gateway | Entrance for APIs | Limits, sign-in, 29 s default timeout |
| CloudFront | CDN | Cache rules, old content |
| IAM | Rights | Forbidden action is refused |
| CloudWatch / X-Ray | Metrics, logs / traces | Does the alarm really fire? |

### How IAM decides
Everything is denied at the start. An **explicit deny** always wins. Otherwise one matching **allow** is enough.

{{code: iam.py#decide}}

### SQS visibility timeout
A consumer takes a message, and it becomes invisible for, say, 30 s. If it is not deleted in that time, it appears **again** for another consumer. So: the timeout must be longer than the processing, and processing must be idempotent.

### Names in other clouds
| AWS | Azure | Google Cloud |
|---|---|---|
| EC2 | Virtual Machines | Compute Engine |
| S3 | Blob Storage | Cloud Storage |
| Lambda | Functions | Cloud Run functions |
| EKS | AKS | GKE |
| SQS / SNS | Service Bus | Pub/Sub |
| RDS | Azure SQL Database | Cloud SQL |
| CloudWatch | Monitor | Cloud Monitoring |
| IAM role | Managed identity | Service account |

## Interview questions
### What does a tester do differently in the cloud?
Infrastructure is part of the product, so its configuration is tested: rights, networks, limits, alarms. Environments can be created for an hour. Failure of parts is normal and must be tested. And each test has a price.

### What is the difference between a region and an availability zone?
A region is a geographical area with several zones. A zone is one or more data centres with their own power and network. Spreading over zones protects against the failure of a data centre, and a second region against the failure of a region.

### When would you choose EC2 and when Lambda?
Lambda for short, irregular work: no servers, pay per call, but cold starts and a 15-minute limit. EC2 or containers for constant load, long jobs or special software. Constant high load is often cheaper without Lambda.

### How do you test a Lambda function?
The logic as a normal unit test. The handler with sample events, including broken ones. Integration in a real account: rights, trigger, timeout. Then: the same event twice, cold start time, concurrency limit, and what happens after failed retries.

### How do you test S3 usage?
Upload, download, checksum. Without rights it must fail. No public access. Large files in parts, broken upload, same name twice (versioning), life cycle rules, and expired signed addresses.

### What is IAM, and how do you test it?
Users, groups, roles and policies decide who may do what on which resource. Applications use **roles** with temporary credentials, never fixed keys. Tests: the role can do what it needs, and **cannot** do three things that it must not. The policy simulator and Access Analyzer help.

### Security group or network ACL?
A security group belongs to a resource, is **stateful** (answers are allowed automatically) and has only allow rules. A network ACL belongs to a subnet, is stateless and has allow and deny rules. When a connection times out, I check the security group first.

### How do you test failover in RDS Multi-AZ?
Force it with "reboot with failover" under load. Measure the interruption, count lost and repeated transactions, and check that the application reconnects by DNS name and does not keep the old address.

### How do you test applications with SQS?
Send, poll for the effect. Then: the same message twice, processing slower than the visibility timeout, poison message to the dead-letter queue, order only with a FIFO queue, and queue age as a monitored metric.

### LocalStack or moto, or a real account?
moto replaces AWS calls inside Python tests, and LocalStack runs a local copy of many services. Both are quick and free for logic. Neither proves rights, limits, network or real timing. So a small suite in a real test account runs at night.

### How do you control the cost of tests?
Tags with owner and end date, automatic deletion at night, budget alarms, small sizes, spot instances for load generators, and a cost line in the performance report.

### How do you load test in AWS?
Generators in another region or account, realistic and allow-listed, limits raised beforehand, attention to burst credits on small instances (fast for ten minutes, then slow), and AWS's testing policy for very large or DDoS-like tests.

### Where do you look when something fails in AWS?
CloudWatch metrics and logs, X-Ray for the slow part, CloudTrail for **who changed what**, target health at the load balancer, service quotas, and the AWS health page.

### What is the shared responsibility model?
AWS secures the cloud: buildings, hardware, managed services. We secure what is **in** the cloud: data, rights, configuration, our code. Most cloud incidents are configuration mistakes on our side, which means that they can be tested.

## Traps
- Access keys in code or in test configuration.
- `"Action": "*"` "only for testing".
- Believing in an emulator for security tests.
- Forgetting to delete the environment.

## Lead angle
Add a configuration test to the pipeline: no public storage, no open database port, encryption on, alarms exist. It is ten checks, runs in a minute, and prevents the incidents that reach the newspapers.
