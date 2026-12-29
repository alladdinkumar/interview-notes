---
title: Jenkins and GitHub Actions
priority: 1
jd: CI/CD
---
## Keywords to say
Jenkinsfile · declarative pipeline · controller and agent · stage · post · credentials binding · shared library · workflow, job, step · runner · matrix · cache and artifact · OIDC · reusable workflow

## 30-second answer
Both turn a file in the repository into a pipeline. **Jenkins** is self-hosted and very flexible: a controller plans, agents work, and a declarative `Jenkinsfile` describes stages. It costs maintenance. **GitHub Actions** is hosted and starts on events: a workflow has jobs on runners, and jobs have steps. In both I run tests in parallel, always publish reports, even after failure, keep secrets in the store, and pin versions of plugins and actions.

## Learn
### The same pipeline in both
```groovy
pipeline {
  agent { docker { image 'python:3.13' } }
  options { timeout(time: 30, unit: 'MINUTES'); disableConcurrentBuilds() }
  parameters { choice(name: 'ENV', choices: ['test', 'stage'], description: 'Where to run') }
  stages {
    stage('Install') { steps { sh 'pip install -r requirements.txt' } }
    stage('Tests') {
      parallel {
        stage('API') { steps { sh 'pytest tests/api -n 4 --junitxml=api.xml' } }
        stage('UI')  { steps { sh 'pytest tests/ui  -n 2 --junitxml=ui.xml' } }
      }
    }
    stage('Deploy') {
      when { branch 'main' }
      steps {
        withCredentials([string(credentialsId: 'deploy-token', variable: 'TOKEN')]) {
          sh './deploy.sh "$ENV"'
        }
      }
    }
  }
  post {
    always  { junit '*.xml'; archiveArtifacts artifacts: 'report/**', allowEmptyArchive: true }
    failure { echo 'Tell the team here' }
  }
}
```

```yaml
name: tests
on:
  pull_request:
  schedule:
    - cron: '30 20 * * 1-5'        # UTC: 02:00 in India
permissions:
  contents: read                   # least rights for the token
concurrency:
  group: tests-${{ github.ref }}
  cancel-in-progress: true         # a new push stops the old run
jobs:
  ui:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy:
      fail-fast: false             # let all shards finish, to see every failure
      matrix:
        shard: [1, 2, 3, 4]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: '3.13'
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest tests/ui --splits 4 --group ${{ matrix.shard }} --junitxml=ui-${{ matrix.shard }}.xml
        env:
          API_TOKEN: ${{ secrets.API_TOKEN }}
      - uses: actions/upload-artifact@v7
        if: always()               # the report matters most when tests fail
        with:
          name: report-${{ matrix.shard }}
          path: ui-*.xml
```
`--splits` and `--group` come from the pytest-split plugin. Check the newest major version of each action before you copy this.

### Words compared
| Jenkins | GitHub Actions |
|---|---|
| Jenkinsfile | `.github/workflows/*.yml` |
| Pipeline, stage, step | Workflow, job, step |
| Agent or node | Runner |
| `post { always }` | `if: always()` |
| Credentials + `withCredentials` | `secrets.NAME` |
| Shared library | Reusable workflow, composite action |
| `stash` / `archiveArtifacts` | `upload-artifact` / `download-artifact` |
| `input` step | Environment with required reviewers |

**Cache** or **artifact**? A cache speeds up the next run and may disappear. An artifact is a result that you want to keep.

## Interview questions
### What is a Jenkinsfile, and why keep it in the repository?
The pipeline as code: reviewed, versioned with the product, and reproducible. A job that is clicked together in the web page has no history, and nobody knows why it looks that way.

### Declarative or scripted pipeline?
Declarative has a fixed structure, checks and `post` blocks, and suits most cases. Scripted is full Groovy, more flexible and harder to maintain. I use declarative with small `script` blocks, and a shared library for logic.

### Explain the architecture of Jenkins.
The controller plans jobs, stores configuration and shows results. Agents run the work, with labels such as `linux` or `windows-ui`. Nothing should be built on the controller, for speed and security. Agents in containers or pods are created for each build and are therefore always clean.

### How do you store secrets in Jenkins?
In the credentials store with folder scope, used through `withCredentials` only around the step that needs them, in single quotes so that the shell and not Groovy inserts the value. For larger setups, an external vault.

### How do you run tests in parallel?
In Jenkins with `parallel` or `matrix`, in GitHub with a `matrix`. Inside the job with `pytest -n`. The condition is independent tests with their own data. Then I merge the reports at the end.

### How do you start a pipeline?
On push or pull request by webhook, on a schedule, by hand with parameters, or after another pipeline. For long suites I use `H 2 * * *` in Jenkins, where `H` spreads the start times and avoids everything starting at the same minute.

### The job works on your machine but fails in CI. What do you check?
Versions of language, browser and libraries, environment variables, time zone and language, screen size and headless mode, file name upper and lower case, number of CPUs, network access, test order. Then I run the **same container** locally.

### How do you publish test reports?
JUnit XML for trends, HTML or Allure for people, plus screenshots, traces and logs as artifacts, uploaded even on failure. A short summary goes into the pull request, since people seldom open three links.

### What is a runner? Hosted or self-hosted?
The machine that runs a job. Hosted: clean each time, no maintenance, limited size and no access to the internal network. Self-hosted: special hardware and private access, but you maintain it, and it must never run code from unknown pull requests.

### How do you secure GitHub Actions?
Least rights for the token, actions pinned to a full commit SHA, OIDC for cloud access in place of stored keys, no secrets for pull requests from forks, and care with `pull_request_target`. Never put text such as a pull request title directly into a shell script, because it can contain commands.

### How do you reuse pipeline code between 20 repositories?
A shared library in Jenkins or reusable workflows in GitHub, with versions. Changes are tested in one repository first. Otherwise 20 copies grow apart.

### A build hangs. How do you find out why?
A timeout on each job first. Then the last log line, a waiting input, a full queue or a missing agent label, a test without its own timeout, a process left open. `pytest-timeout` prints the stack of the hanging test.

### How do you keep Jenkins healthy?
Few plugins, updated regularly on a copy first, configuration as code, backups that have been restored at least once, old builds deleted, nothing on the controller, and monitoring of queue time.

### GitHub Actions or GitLab CI?
Very similar in ability. Each fits best with its own repository platform. GitLab has one file with stages and many built-in security features, and GitHub has a large marketplace. I would not move a working system just for that.

## Traps
- `pip install` without pinned versions, and tests that break on a Monday.
- Secrets printed by `set -x` or `env`.
- `catchError` everywhere, so nothing ever becomes red.
- A nightly job whose result nobody reads.

## Lead angle
Give each pipeline an owner and a rule: a red main branch is fixed or reverted within one hour. The tool matters much less than this habit.
