"""Count which topics the saved job descriptions ask for.

Reads a private folder of job descriptions (one sub-folder per role, holding jd.txt / jd.md /
jd-notes.txt / keywords.json) and writes _data/jd-priority.json with totals only.
No company, role title or JD sentence is ever written: this repository is public.

    python tools/jd_topics.py "<folder of role folders>"
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# topic -> (section folder, regex). Matching is case-insensitive.
TOPICS = {
    "Python": ("Python-Language", r"\bpython\b"),
    "Java": ("Selenium", r"\bjava\b(?!\s*script)"),
    "JavaScript / TypeScript": ("Playwright", r"javascript|typescript|\bnode\.?js\b"),
    "C / C++": ("C++-Language", r"\bc\+\+|\bc/c\+\+|\bC programming\b|\bembedded c\b|\bin C\b"),
    "Go": ("CI-CD-Cloud", r"\bgolang\b|\bgo\b(?=\s*(,|/|or|programming|lang))"),
    "Bash / shell scripting": ("Linux-Commands", r"\bbash\b|shell script|\bshell\b"),
    "Data structures and algorithms": ("Python-Coding", r"data structures?|algorithms?\b|problem.solving"),
    "OOP and design patterns": ("LLD-C++", r"object.oriented|\boop[s]?\b|design patterns?|\bsolid\b principles"),
    "Selenium": ("Selenium", r"selenium|webdriver"),
    "Playwright": ("Playwright", r"playwright"),
    "Cypress": ("Playwright", r"cypress"),
    "Appium / mobile": ("Selenium", r"appium|mobile (app|test|automation)|\bandroid\b|\bios\b"),
    "pytest": ("Python-Language", r"pytest|py\.test"),
    "Robot Framework": ("QA-Lead", r"robot ?framework"),
    "TestNG / JUnit": ("Selenium", r"testng|junit"),
    "BDD / Cucumber": ("QA-Lead", r"\bbdd\b|cucumber|gherkin|behaviou?r.driven|specflow"),
    "Automation framework design": ("QA-Lead", r"(automation|test(ing)?) frameworks?|framework (design|development|architecture)|frameworks? from scratch"),
    "API testing (REST)": ("API-Testing", r"\bapis?\b|\brest(ful)?\b|postman|rest.?assured"),
    "GraphQL / gRPC": ("API-Testing", r"graphql|grpc|protobuf"),
    "Contract testing": ("API-Testing", r"contract test|\bpact\b"),
    "Microservices / distributed systems": ("HLD", r"micro.?services?|distributed systems?"),
    "Kafka / messaging": ("API-Testing", r"kafka|rabbitmq|\bsqs\b|message (queue|broker)|event.driven"),
    "Performance / load testing": ("Perf-Testing", r"performance test|load test|stress test|performance, |performance and|scalability|soak|endurance|performance engineer"),
    "JMeter": ("Perf-Testing", r"jmeter"),
    "k6 / Locust / Gatling": ("Perf-Testing", r"\bk6\b|locust|gatling|loadrunner"),
    "Benchmarking and profiling": ("Benchmarking", r"benchmark|profil(ing|er)\b|perfmon|\bperf\b|latency|throughput|bottleneck"),
    "Monitoring / observability": ("Perf-Testing", r"grafana|prometheus|observability|monitoring|splunk|datadog|\belk\b|kibana|new relic|dynatrace|opentelemetry"),
    "CI/CD": ("CI-CD-Cloud", r"\bci ?/ ?cd\b|continuous (integration|delivery|testing)|jenkins|github actions|gitlab|azure devops|pipelines?\b"),
    "Git": ("CI-CD-Cloud", r"\bgit\b|github|gitlab|bitbucket|version control"),
    "Docker / containers": ("CI-CD-Cloud", r"docker|container"),
    "Kubernetes": ("CI-CD-Cloud", r"kubernetes|\bk8s\b|openshift|helm"),
    "AWS": ("CI-CD-Cloud", r"\baws\b|amazon web services|\bec2\b|\bs3\b"),
    "Azure / GCP": ("CI-CD-Cloud", r"\bazure\b|\bgcp\b|google cloud"),
    "Terraform / Ansible (IaC)": ("CI-CD-Cloud", r"terraform|ansible|infrastructure.as.code|cloudformation"),
    "SQL / databases": ("SQL-Databases", r"\bsql\b|databases?\b|mysql|postgres|oracle|nosql|mongodb|dynamodb"),
    "ETL / data pipelines": ("SQL-Databases", r"\betl\b|data (pipeline|warehouse|quality|validation|lake)|spark|snowflake|databricks"),
    "Linux / Unix": ("Linux-Commands", r"\blinux\b|\bunix\b|ubuntu|rhel"),
    "OS / kernel internals": ("OS", r"\bkernel\b|operating systems?|device drivers?|memory management|multi.?threading|concurren"),
    "Networking / TCP-IP": ("Networking", r"tcp ?/? ?ip|network(ing|s)? (protocol|security|concept|fundamental|test|device|engineer)|\bdns\b|\bdhcp\b|\bbgp\b|\bvlan\b|\brouting\b|\bnetworking\b|\bvpn\b|wireshark|\bhttps?\b(?!:)"),
    "Computer architecture / hardware": ("Computer-Architecture", r"\bcpu\b|\bgpu\b|\barm(64|v8|v9)?\b|\bx86\b|\bpcie\b|firmware|\bsoc\b|silicon|embedded"),
    "Security testing": ("QA-Lead", r"security test|penetration|vulnerabilit|owasp|\bsast\b|\bdast\b|cyber.?security|network security|zero trust|\bsase\b|firewall"),
    "Test strategy / planning": ("QA-Lead", r"test (strateg|plan)|quality strateg|testing strateg"),
    "Test case design": ("QA-Lead", r"test (cases?|scenarios?|design|coverage)"),
    "Defect management / RCA": ("QA-Lead", r"defects?\b|\bbugs?\b|root.?cause|\brca\b|triage|jira"),
    "Leadership / mentoring": ("QA-Lead", r"mentor|\blead(ing|ership)?\b|coach|guide junior|people manage"),
    "Agile / Scrum": ("QA-Lead", r"\bagile\b|scrum|kanban|sprint"),
    "Quality metrics / release gates": ("QA-Lead", r"quality (metrics|gates?)|\bkpis?\b|release (readiness|quality|criteria)|test metrics|dashboards?"),
    "Shift-left / shift-right": ("QA-Lead", r"shift.?left|shift.?right|in production"),
    "Flaky tests / reliability of suites": ("QA-Lead", r"flak(y|iness)|test (stability|reliability)"),
    "Test data management": ("QA-Lead", r"test data"),
    "Chaos / resilience testing": ("Perf-Testing", r"chaos|resilien|fault.?(injection|tolerance)|failover|high availability|disaster recovery"),
    "Accessibility": ("QA-Lead", r"accessib|wcag|\ba11y\b"),
    "GenAI / LLM": ("AI", r"\bllms?\b|large language|gen(erative)?.?ai|\bgpt\b|foundation models?"),
    "AI coding assistants": ("AI", r"copilot|claude code|\bcursor\b|ai.(assisted|powered|enabled|driven)|coding assistants?|ai tools?"),
    "Agentic AI / agents": ("AI", r"agentic|ai agents?|multi.?agent|autonomous agents?|langgraph|crewai|autogen"),
    "RAG / vector databases": ("AI", r"\brag\b|retrieval.augmented|vector (db|database|store|search)|embeddings?|pinecone|faiss"),
    "MCP / tool calling": ("AI", r"\bmcp\b|model context protocol|tool.?calling|function.?calling"),
    "Prompt / context engineering": ("AI", r"prompt(ing|s| engineering| design)?\b|context engineering"),
    "LLM evaluation / testing AI": ("AI", r"(llm|model|ai|agent)[ /-]*(output )?(eval|validat|quality|test)|hallucinat|\bevals?\b|deepeval|ragas|langsmith|guardrails?|groundedness"),
    "Responsible AI / AI security": ("AI", r"responsible ai|prompt injection|jailbreak|\bbias\b|red.?team|ai (safety|governance|security)|toxicity"),
    "Classic ML basics": ("AI", r"machine learning|\bml\b|\bmlops\b|pytorch|tensorflow|deep learning"),
}
SKIP = re.compile(r"^_")


def role_text(folder):
    """All saved text for one role, and whether the full description is there."""
    parts, has_jd = [], False
    for name in ("jd.txt", "jd.md", "jd-notes.txt"):
        f = folder / name
        if f.exists():
            parts.append(f.read_text(encoding="utf-8", errors="replace"))
            has_jd = has_jd or name != "jd-notes.txt"
    kw = folder / "keywords.json"
    if kw.exists():
        data = json.loads(kw.read_text(encoding="utf-8"))
        parts += [s for group in data.values() if isinstance(group, list)
                  for item in group for s in ([item] if isinstance(item, str) else item) if isinstance(s, str)]
    return "\n".join(parts), has_jd


def main():
    src = Path(sys.argv[1])
    texts, full = [], 0
    for folder in sorted(p for p in src.iterdir() if p.is_dir() and not SKIP.match(p.name)):
        text, has_jd = role_text(folder)
        if text.strip():
            texts.append(text)
            full += has_jd
    rows = []
    for topic, (section, pattern) in TOPICS.items():
        rx = re.compile(pattern, re.I)
        n = sum(bool(rx.search(t)) for t in texts)
        rows.append({"topic": topic, "section": section, "roles": n, "percent": round(100 * n / len(texts))})
    rows.sort(key=lambda r: -r["roles"])
    out = {"roles": len(texts), "fullDescriptions": full, "topics": rows}
    (ROOT / "_data" / "jd-priority.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(texts)} roles, {full} with the full description")
    for r in rows:
        print(f"{r['roles']:3d} {r['percent']:3d}%  {r['topic']}  [{r['section']}]")


if __name__ == "__main__":
    main()
