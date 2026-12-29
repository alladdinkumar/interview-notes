---
title: Infrastructure as code
priority: 3
jd: Terraform / Ansible (IaC)
---
## Keywords to say
declarative · desired state · plan and apply · state file, remote and locked · idempotent · drift · module · provider · playbook, inventory, role · immutable infrastructure · policy as code · destroy

## 30-second answer
Infrastructure as code describes servers, networks and rights in files that are reviewed, versioned and repeatable. **Terraform** is declarative and mainly **creates** cloud resources: it compares the files with its state and shows a **plan** before changing anything. **Ansible** mainly **configures** machines over SSH, without an agent. For testing it means identical environments on demand, and that infrastructure itself can be tested: static checks, plan review, a real temporary deployment, and drift detection.

## Learn
### Terraform in one look
```hcl
terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
  backend "s3" {                       # shared state, locked, encrypted
    bucket       = "example-tf-state"
    key          = "test-env/terraform.tfstate"
    region       = "ap-south-1"
    use_lockfile = true
  }
}

variable "run_id" { type = string }

resource "aws_s3_bucket" "reports" {
  bucket = "test-reports-${var.run_id}"
  tags   = { owner = "qa", delete_after = "24h" }
}

output "bucket" { value = aws_s3_bucket.reports.bucket }
```
`init` → `validate` → `plan` → `apply` → tests → `destroy`.

### Ansible in one look
```yaml
- name: Prepare load generators
  hosts: generators
  become: true
  tasks:
    - name: k6 is installed (its package source was added before)
      ansible.builtin.package:
        name: k6
        state: present
    - name: Many connections are allowed
      ansible.posix.sysctl:
        name: net.ipv4.ip_local_port_range
        value: "1024 65535"
```
A second run must report `changed=0`. That is the simplest idempotence test.

### The idea behind both
{{code: desired_state.py#plan}}

## Interview questions
### What is infrastructure as code, and why does QA care?
Files describe the environment, so it can be reviewed, repeated and deleted. QA gets environments that equal production, no more "somebody changed something by hand", and a history of each change.

### Terraform or Ansible?
Terraform creates and changes cloud resources and remembers them in a state. Ansible configures systems and runs steps in order, with no state of its own. Often together: Terraform makes the servers, Ansible sets them up. With containers, Ansible is needed less.

### What is the Terraform state, and how do you protect it?
A file that links the code to the real resources. It may contain secrets. So: remote storage, encryption, locking so that two people do not apply together, versions, and little access. Never in Git.

### What is drift, and how do you find it?
The real environment differs from the code, usually after a change by hand. A scheduled `terraform plan` must show no changes. If it does, either adopt the change in code or undo it.

### How do you test infrastructure code?
Four levels. Static: `fmt`, `validate`, tflint, security scan such as Trivy or Checkov. Plan: rules on the planned changes, for example "no public bucket" and "no deletion of a database". Real: deploy into a temporary account, check from outside, destroy (`terraform test` or Terratest). Running: drift check and alarms.

### What do you look for in a plan?
**Destroy** and **replace** first: `-/+` means delete and create again, and for a database that is data loss. Then rights, open ports, cost, and changes that nobody expected.

### What does idempotent mean here?
Running it again changes nothing when the state is already right. I test this by running twice. The second run shows no changes.

### Mutable or immutable infrastructure?
Mutable: servers are updated in place and slowly become different. Immutable: a new image replaces the old server, so each is identical and rollback is simple. Containers follow the second idea.

### How do you create test environments for each pull request?
A module with a name parameter, a separate state for each one, small sizes, an address by branch name, tests, then destroy, plus a nightly job that deletes forgotten ones by tag.

### `terraform apply` failed halfway. What now?
What was created is in the state. Read the error, fix it, and run `plan` again, which shows the rest. Do not delete by hand. If a lock is left over, make sure that nobody is running before `force-unlock`.

## Traps
- Changes by hand "just quickly".
- State file or variable files with secrets in Git.
- Applying without reading the plan.
- Provider versions not pinned.

## Lead angle
Ask how long it takes to create a complete test environment from nothing. If the answer is "days" or "nobody knows", that is also your disaster recovery time, which is an argument every manager understands.
