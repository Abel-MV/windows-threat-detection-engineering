# Windows Threat Detection Engineering

## Overview

This project is an independent cybersecurity lab focused on developing, testing and investigating Windows security detections.

I wanted to understand how suspicious behaviour can be translated into detection rules, how those rules can be tested and how the resulting alerts can be investigated within a SIEM.

The lab combines Sigma, Wazuh, Splunk SPL and automated Python testing, running within a containerised Kali Linux environment.

The idea for the project followed my investigation of ransomware-related activity in the TryHackMe Conti lab, where I worked with Windows security logs, suspicious processes and account modifications.

| Field | Details |
|---|---|
| Project Type | Independent Cybersecurity Project |
| Focus | Detection Engineering & Security Operations |
| Completion Date | 29 November 2026 |
| Environment | Kali Linux |
| SIEM | Wazuh 4.14.11 |
| Detection Formats | Sigma, Wazuh XML |
| Query Languages | Splunk SPL, DQL |
| Testing | Python Unittest, Wazuh Logtest |
| Telemetry | Synthetic Windows Events |
| Status | Core implementation completed and validated |

## Objectives

- Develop detections for suspicious Windows activity.
- Understand how detection logic can be represented across different platforms.
- Implement custom security rules within Wazuh.
- Test both positive and negative detection scenarios.
- Build and secure a local SIEM environment.
- Investigate alerts using Threat Hunting.
- Understand detection limitations and potential false positives.

## Key Results

| Deliverable | Result |
|---|---|
| Sigma Rules | 2 developed |
| Splunk SPL Queries | 2 generated |
| Wazuh Custom Rules | 2 implemented |
| Synthetic Test Events | 12 |
| Python Unit Tests | 6/6 passed |
| Wazuh Logtest Scenarios | 5/5 passed |
| Positive SIEM Validation | Passed |
| Negative SIEM Validation | Passed |
| Regression Testing | Passed |
| Custom SIEM Alerts | 3 generated and investigated |

All results relate to controlled laboratory testing using synthetic events.

## Architecture

The architecture separates detection development, automated testing and SIEM event processing.

```mermaid
flowchart TD
    A[Sigma Detection Rules] --> B[Generated Splunk SPL]
    A --> C[Wazuh XML Rules]
    A -. Detection logic .-> D[Python Unit Tests]
    E[Synthetic Test Fixtures] --> D
    C --> F[Wazuh Logtest]
    C --> H[Wazuh Manager]
    G[Synthetic Windows JSON Events] --> H
    H --> I[Filebeat]
    I --> J[Wazuh Indexer]
    J --> K[Wazuh Dashboard]
    K --> L[Threat Hunting]

    classDef blue fill:#2563eb,stroke:#60a5fa,color:#ffffff;
    classDef purple fill:#7c3aed,stroke:#a78bfa,color:#ffffff;
    classDef grey fill:#404040,stroke:#737373,color:#ffffff;

    class A,C,H,I blue;
    class B,D,F,J,K purple;
    class E,G,L grey;
```

Python tests independently evaluate the detection logic against synthetic fixtures, while Wazuh Logtest checks the behaviour of the actual XML rules.

The Splunk queries demonstrate rule portability. A separate Splunk instance was not deployed as part of this project.

## Technologies

| Technology | Application |
|---|---|
| Kali Linux | Development environment |
| Docker & Docker Compose | SIEM infrastructure |
| Wazuh | Event processing, detection and investigation |
| Filebeat | Alert transport |
| Sigma | Portable detection rules |
| pySigma | Rule parsing and conversion |
| Splunk SPL | Alternative detection queries |
| Python Unittest | Automated testing |
| JSON | Synthetic events and test fixtures |
| PCRE2 | Pattern matching in Wazuh rules |
| DQL | Alert searching and filtering |
| MITRE ATT&CK | Threat behaviour classification |

## Detection Catalogue

| ID | Detection | Severity | Wazuh Rule ID | MITRE ATT&CK |
|---|---|---|---|---|
| DE-001 | Suspicious IIS Child Process | High | 100101 | T1505.003, T1059 |
| DE-002 | Privileged Group Membership | Medium | 100102 | T1098 |

Both detections are experimental and were developed for a controlled laboratory environment.

### DE-001 — Suspicious IIS Child Process

The first detection identifies situations where the Microsoft IIS worker process launches a command interpreter.

| Field | Detection Criteria |
|---|---|
| Parent Process | w3wp.exe |
| Child Process | cmd.exe, powershell.exe or pwsh.exe |
| Synthetic EventCode | 1 |
| Wazuh Level | 12 |

This behaviour may indicate unauthorised command execution or activity associated with a web shell.

However, some legitimate applications and administrative scripts may also produce similar process relationships.

**Detection files:**

- [Sigma Rule](rules/sigma/de001-suspicious-iis-child-process.yml)
- [Wazuh XML Rule](rules/wazuh/de001-suspicious-iis-child-process.xml)
- [Splunk SPL Query](rules/splunk/de001-suspicious-iis-child-process.spl)

### DE-002 — Privileged Group Membership

The second detection identifies accounts being added to sensitive local Windows security groups.

| Field | Detection Criteria |
|---|---|
| Windows Event ID | 4732 |
| Administrators SID | S-1-5-32-544 |
| Remote Desktop Users SID | S-1-5-32-555 |
| Wazuh Level | 10 |

Security identifiers are used rather than relying entirely on group names, which may vary depending on the operating system language.

Unexpected additions to these groups may indicate privilege escalation or an attempt to maintain access.

Legitimate account provisioning and authorised administrative changes must also be considered.

**Detection files:**

- [Sigma Rule](rules/sigma/de002-privileged-group-membership.yml)
- [Wazuh XML Rule](rules/wazuh/de002-privileged-group-membership.xml)
- [Splunk SPL Query](rules/splunk/de002-privileged-group-membership.spl)

## Sigma and Detection Portability

Both detections were initially represented using Sigma before being implemented manually as Wazuh XML rules.

The Sigma Splunk backend was installed to generate equivalent SPL queries.

```bash
sigma plugin list --plugin-type backend | grep -E 'Identifier|splunk'
```

**Evidence E01 — Sigma Splunk Backend Verification**

![Sigma Splunk backend verification](evidence/E01-windows-threat-detection-sigma-splunk-backend-verification.png)

The backend was recognised as compatible and stable.

Full validation through Sigma CLI could not be completed because the MITRE ATT&CK database download returned an `http.client.IncompleteRead` error.

As an alternative check, both Sigma rules were successfully parsed using pySigma.

This confirmed that the rules could be loaded, but it does not replace full Sigma CLI validation.

## SIEM Infrastructure

Wazuh was deployed using its single-node Docker Compose configuration.

The environment included:

- Wazuh Manager.
- Wazuh Indexer.
- Wazuh Dashboard.
- Filebeat.

**Evidence E05 — Wazuh Dashboard Deployment**

![Wazuh dashboard deployment](evidence/E05-windows-threat-detection-wazuh-dashboard-deployment.png)

The dashboard was operational before the custom detections were integrated.

No Windows agents were registered because the laboratory used synthetic JSON events collected directly by the Manager.

The alerts visible in this initial dashboard are not included in the final custom detection results.

## Infrastructure Security

The original Docker Compose configuration was modified to reduce unnecessary network exposure.

| Port | Service | Exposure |
|---|---|---|
| 1514/TCP | Agent communication | Localhost |
| 1515/TCP | Agent enrolment | Localhost |
| 514/UDP | Syslog | Localhost |
| 9200/TCP | Indexer | Localhost |
| 443/TCP | Dashboard | Localhost |
| 55000/TCP | Manager API | Not published |

Additional security considerations included:

- TLS certificates for Wazuh communications.
- Separate Python virtual environment.
- Exclusion of credentials and private keys from the repository.
- Temporary event archiving enabled only when required for testing.

The Docker modifications are available in:

[Docker Compose Hardening Patch](infrastructure/wazuh/docker-compose-hardening.patch)

Restricting published ports reduces host network exposure but does not provide complete isolation between containers.

## Automated Testing

Python Unittest was used to evaluate the detection logic against positive and negative synthetic events.

The test fixtures contain 12 events covering both detections.

To run the combined test suite from the project directory:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

**Evidence E04 — Combined Automated Test Suite**

![Combined Python test suite](evidence/E04-windows-threat-detection-combined-test-suite.png)

| Detection | Unit Tests | Result |
|---|---:|---|
| DE-001 | 3 | Passed |
| DE-002 | 3 | Passed |
| Total | 6 | Passed |

The tests check fixture counts, expected detection behaviour and the presence of positive and negative cases.

These tests evaluate the detection logic implemented in Python. They do not directly execute the Wazuh XML rules.

**Supporting files:**

- [DE-001 Python Tests](tests/test_de001.py)
- [DE-002 Python Tests](tests/test_de002.py)
- [DE-001 Test Fixtures](tests/fixtures/de001-process-events.json)
- [DE-002 Test Fixtures](tests/fixtures/de002-group-events.json)
- [Combined Test Results](tests/results/combined-test-results.txt)

## Wazuh Rule Validation

After automated testing, the custom XML rules were evaluated using Wazuh Logtest.

```bash
sudo docker exec -it single-node-wazuh.manager-1 /var/ossec/bin/wazuh-logtest
```

This allowed me to inspect decoded event fields and confirm whether the expected rule was triggered.

### Positive Detection

An event representing an account being added to the local Administrators group was submitted to Logtest.

**Evidence E07 — DE-002 Positive Detection**

![Wazuh privileged group positive detection](evidence/E07-de002-positive-detection.png)

The event triggered rule 100102 at level 10, as expected.

### Negative Detection

A separate event represented an account being added to the standard Users group.

This group is outside the scope of DE-002.

**Evidence E08 — DE-002 Negative Detection**

![Wazuh privileged group negative detection](evidence/E08-de002-negative-detection.png)

The event was decoded without triggering the custom rule.

### Additional Positive Detection

The second sensitive group, Remote Desktop Users, was also tested.

**Evidence E09 — Remote Desktop Users Detection**

![Wazuh Remote Desktop Users detection](evidence/E09-de002-remote-desktop-users-detection.png)

Rule 100102 triggered successfully, confirming that the detection covered both intended group identifiers.

### Logtest Results

| Detection | Scenario | Expected Behaviour | Result |
|---|---|---|---|
| DE-001 | IIS launching a command interpreter | Custom alert | Passed |
| DE-001 | Explorer launching a command interpreter | No custom alert | Passed |
| DE-002 | Administrators membership | Custom alert | Passed |
| DE-002 | Users membership | No custom alert | Passed |
| DE-002 | Remote Desktop Users membership | Custom alert | Passed |

## SIEM Integration

Once the rules had been tested individually, I wanted to check whether they would also work through the normal Wazuh event-processing pipeline.

A JSON log file was created inside the Wazuh Manager container:

```text
/var/ossec/logs/windows-threat-detection.json
```

Logcollector was configured to monitor this file using the JSON log format.

```xml
<localfile>
  <log_format>json</log_format>
  <location>/var/ossec/logs/windows-threat-detection.json</location>
</localfile>
```

[View Synthetic Log Collection Configuration](infrastructure/wazuh/synthetic-log-collection.xml)

Synthetic events were then appended to the monitored file.

The events were collected, decoded and evaluated against the custom rules. Matching events generated alerts that were transported to the Indexer and became available in Wazuh Dashboard.

## End-to-End Negative Validation

One important part of detection testing is confirming that negative events are actually received by the SIEM.

Simply observing that no alert was generated is not enough, as the event might never have reached the detection engine.

I temporarily enabled JSON event archiving and replayed two negative scenarios:

- A command interpreter launched from Explorer rather than IIS.
- An account added to the standard Users group.

The archived events were inspected using:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep -E 'explorer.exe|S-1-5-32-545' \
  /var/ossec/logs/archives/archives.json
```

The number of custom alerts was checked using:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep -Ec '"id":"10010[12]"' \
  /var/ossec/logs/alerts/alerts.json
```

**Evidence E13 — SIEM Negative Validation**

![Wazuh negative event validation](evidence/E13-wazuh-siem-negative-validation.png)

| Verification | Result |
|---|---|
| Negative Events Received | Confirmed |
| Negative Events Archived | Confirmed |
| Custom Alerts Before Replay | 2 |
| Custom Alerts After Replay | 2 |
| Unexpected Custom Alerts | 0 |

Both events reached Wazuh without triggering the custom detections.

JSON archiving was disabled again after testing.

## Threat Hunting and Alert Investigation

After confirming that the alerts were generated and indexed correctly, I investigated them through Wazuh Dashboard.

### DE-002 — Account Manipulation

The following DQL query was used to locate the account manipulation alert:

```text
rule.id: "100102"
```

**Evidence E11 — DE-002 Alert Investigation**

![Wazuh account manipulation alert details](evidence/E11-de002-wazuh-alert-investigation.png)

The alert contained the synthetic account details, security group identifier, Windows Event ID, rule level and MITRE ATT&CK classification.

In a real SOC environment, the next step would be to establish whether the group membership change was authorised and correlate it with other account activity.

### DE-001 — Suspicious IIS Child Process

The following query was used to locate the IIS-related detection:

```text
rule.id: "100101"
```

**Evidence E12 — DE-001 Alert Investigation**

![Wazuh suspicious IIS child process alert details](evidence/E12-de001-wazuh-alert-investigation.png)

The alert confirmed that the custom rule had identified the expected parent-child process relationship.

This screenshot was captured before the final MITRE ATT&CK mapping correction. It therefore contains T1059.001 rather than the broader T1059 classification used in the final rule.

In a real investigation, additional context would be required, including command-line arguments, process ancestry, IIS access logs and network activity.

## Troubleshooting and Improvements

The project also involved resolving several issues during development and validation.

### Wazuh Field Mapping

The initial DE-002 rule did not trigger even though Wazuh successfully decoded the JSON event.

The problem was caused by differences between the expected field names and the actual decoded JSON structure.

| Initial Field | Corrected Field |
|---|---|
| EventID | win.system.eventID |
| TargetSid | win.eventdata.targetSid |

After correcting the field names, the expected alerts were generated successfully.

This reinforced the importance of inspecting decoded fields before changing detection logic.

### MITRE ATT&CK Mapping

DE-001 was initially mapped to T1059.001, which specifically represents PowerShell.

Because the detection also covers CMD, the mapping was changed to T1059 — Command and Scripting Interpreter.

The updated rule was deployed and the positive event was replayed.

A new alert was generated successfully, confirming that the correction did not prevent the detection from working.

### Sigma Validation

The full Sigma CLI check could not finish due to a database download error.

Both rules were successfully parsed through pySigma, and the remaining validation limitation was documented rather than treating the incomplete check as a successful result.

## Final Results

The combined custom detections were investigated using:

```text
rule.id: "100101" OR rule.id: "100102"
```

**Evidence E14 — Final Wazuh Threat Hunting Dashboard**

![Final Wazuh custom detection dashboard](evidence/E14-wazuh-custom-detections-dashboard.png)

| Detection | Severity | Alerts |
|---|---|---:|
| DE-001 | High | 2 |
| DE-002 | Medium | 1 |
| Total | — | 3 |

The second DE-001 alert was generated during regression testing.

The dashboard retains historical alerts, which explains why both the original PowerShell classification and the corrected Command and Scripting Interpreter classification appear in the MITRE ATT&CK chart.

These three alerts represent controlled detection tests, not three separate security incidents.

## Repository Structure

```text
windows-threat-detection-engineering/
├── evidence/
├── infrastructure/
│   └── wazuh/
│       ├── docker-compose-hardening.patch
│       └── synthetic-log-collection.xml
├── rules/
│   ├── sigma/
│   ├── splunk/
│   └── wazuh/
├── tests/
│   ├── fixtures/
│   ├── results/
│   ├── test_de001.py
│   └── test_de002.py
├── .gitignore
├── environment.txt
├── requirements.txt
└── README.md
```

The repository contains the original detection rules, test scripts, synthetic fixtures, test results and infrastructure configuration files developed during the project.

## Environment and Reproducibility

The original development environment used the following versions:

| Component | Version |
|---|---|
| Operating System | Kali Linux |
| Python | 3.14.10 |
| Sigma CLI | 4.0.1 |
| pySigma | 2.1.2 |
| Splunk Backend | 3.0.1 |
| Docker | 28.5.2 |
| Docker Compose | 2.40.3-3 |
| Wazuh | 4.14.11 |

Additional information is available in:

- [Environment Details](environment.txt)
- [Python Dependencies](requirements.txt)
- [Infrastructure Configuration](infrastructure/wazuh/)
- [Detection Rules](rules/)
- [Tests and Results](tests/)

The project files have been preserved to support future deployment and testing.

A complete reconstruction from a second clean installation has not yet been validated.

### Installation Guide

A detailed installation and reproduction guide is available for anyone interested in recreating the laboratory, deploying the detection rules and repeating the validation procedures.

[Installation and Reproduction Guide](docs/installation-guide.md)

## Limitations

- All Windows telemetry used in the project was synthetic.
- No Windows endpoint or Wazuh Agent was deployed.
- No live malware execution was performed.
- Detection coverage is limited to the two selected behaviours.
- False positive and false negative rates have not been measured against production telemetry.
- Splunk SPL queries were generated but not executed.
- Full Sigma CLI validation remains incomplete.
- Performance and scalability testing were outside the project scope.
- Persistence of configuration changes following complete container recreation has not been validated.

The rules should therefore be considered experimental rather than production-ready detections.

## Lessons Learned

This project helped me understand the different stages involved in developing a security detection.

Some of the main lessons were:

- Detection rules need to match the actual telemetry schema.
- A successful unit test does not guarantee successful SIEM integration.
- Positive and negative testing are equally important.
- Event collection must be confirmed when investigating missing alerts.
- MITRE ATT&CK mappings should accurately reflect the behaviour being detected.
- Alert investigation requires context beyond the rule description.
- Infrastructure security and reproducibility are important parts of detection engineering.

The most useful part of the project was connecting detection development with actual SIEM behaviour, rather than stopping after writing the rules.

## Future Improvements

- Deploy a Windows endpoint with Wazuh Agent.
- Collect real Windows Security and Sysmon telemetry.
- Expand the detection catalogue.
- Add further positive and negative test cases.
- Validate the generated queries in Splunk.
- Automate rule deployment and validation.
- Investigate false positives using legitimate endpoint activity.
- Test infrastructure recovery from a clean installation.
- Develop SOC investigation and response procedures.

## Related Investigation

[Conti Ransomware Investigation — TryHackMe](https://github.com/Abel-MV/cybersecurity-labs/tree/main/tryhackme/conti)

The Conti investigation provided context for the two detection behaviours implemented in this project, connecting practical incident investigation with independent detection development.

## References

- [Wazuh Documentation](https://documentation.wazuh.com/)
- [Wazuh Docker Repository](https://github.com/wazuh/wazuh-docker)
- [Sigma](https://sigmahq.io/)
- [Sigma CLI](https://github.com/SigmaHQ/sigma-cli)
- [pySigma](https://github.com/SigmaHQ/pySigma)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [Microsoft Sysmon](https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon)
- [Windows Security Event 4732](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4732)
- [Docker Documentation](https://docs.docker.com/)
- [Python Unittest](https://docs.python.org/3/library/unittest.html)

---

*Part of my independent [Cybersecurity Portfolio](https://github.com/Abel-MV), developed alongside my BSc Cyber Security studies.*
