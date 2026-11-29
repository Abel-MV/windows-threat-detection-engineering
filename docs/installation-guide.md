# Installation and Reproduction Guide

## 1. Overview

This guide describes how to recreate the Windows Threat Detection Engineering laboratory, including the Python environment, Wazuh infrastructure, custom detection rules and synthetic event testing.

The original implementation was developed and validated on Kali Linux.

The individual components were tested during development, but a complete reconstruction from a second clean installation has not yet been validated.

## 2. Requirements

### Software

| Component | Original Version |
|---|---|
| Operating System | Kali Linux |
| Python | 3.14.10 |
| Docker | 28.5.2 |
| Docker Compose | 2.40.3-3 |
| Wazuh | 4.14.11 |
| Sigma CLI | 4.0.1 |
| pySigma | 2.1.2 |
| Splunk Backend | 3.0.1 |

### Environment

- Linux system with administrative access.
- Sufficient memory and disk space for Wazuh.
- Internet connection for dependencies and container images.
- Available local ports for the Wazuh services.

A Windows endpoint and a Splunk instance are not required for this laboratory.

## 3. Install System Dependencies

Update the package repositories:

```bash
sudo apt update
```

Install the required packages:

```bash
sudo apt install git python3 python3-venv docker.io docker-compose
```

Start Docker:

```bash
sudo systemctl enable --now docker
```

Check the installed versions:

```bash
python3 --version
git --version
docker --version
docker compose version
```

Package versions may differ depending on the Kali Linux release.

## 4. Clone the Project

Create a working directory:

```bash
mkdir -p ~/Projects
cd ~/Projects
```

Clone the project repository:

```bash
git clone https://github.com/Abel-MV/windows-threat-detection-engineering.git
```

Enter the project directory:

```bash
cd windows-threat-detection-engineering
```

Define the project path:

```bash
export PROJECT_DIR="$HOME/Projects/windows-threat-detection-engineering"
```

The following commands assume that this variable remains available in the current terminal session.

## 5. Configure the Python Environment

Create an isolated Python virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install the original project dependencies:

```bash
python -m pip install -r requirements.txt
```

The dependency versions used during development are recorded in [requirements.txt](../requirements.txt).

Verify Sigma CLI:

```bash
sigma --version
```

Check the Splunk backend:

```bash
sigma plugin list --plugin-type backend | grep -E 'Identifier|splunk'
```

The backend should be recognised as compatible.

The original requirements already include the Splunk backend package, so a separate installation should not normally be necessary.

## 6. Run the Automated Tests

From the project directory:

```bash
cd "$PROJECT_DIR"
```

Run the complete test suite:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

Expected result:

```text
Ran 6 tests

OK
```

The test suite contains six test methods covering twelve synthetic events.

| Detection | Positive Events | Negative Events | Total |
|---|---:|---:|---:|
| DE-001 | 3 | 3 | 6 |
| DE-002 | 2 | 4 | 6 |
| Total | 5 | 7 | 12 |

These tests independently evaluate the detection logic implemented in Python. They do not execute the Wazuh XML rules directly.

Original results:

[Combined Test Results](../tests/results/combined-test-results.txt)

## 7. Deploy Wazuh

Clone the Wazuh Docker repository using the original project version:

```bash
cd ~/Projects
git clone --depth 1 --branch v4.14.11 https://github.com/wazuh/wazuh-docker.git
```

Enter the single-node deployment directory:

```bash
cd ~/Projects/wazuh-docker/single-node
```

Check the kernel memory mapping limit required by the Indexer:

```bash
sysctl vm.max_map_count
```

If the value is below the required minimum of 262144, increase it:

```bash
sudo sysctl -w vm.max_map_count=262144
```

This adjustment is temporary and may need to be reapplied after restarting the host.

## 8. Restrict Network Exposure

Before starting Wazuh, apply the Docker Compose hardening configuration.

The original patch is available here:

[Docker Compose Hardening Patch](../infrastructure/wazuh/docker-compose-hardening.patch)

From the root of the cloned Wazuh repository:

```bash
cd ~/Projects/wazuh-docker
```

Check whether the patch can be applied:

```bash
git apply --check --unidiff-zero --directory=single-node \
  "$PROJECT_DIR/infrastructure/wazuh/docker-compose-hardening.patch"
```

If the check succeeds, apply it:

```bash
git apply --unidiff-zero --directory=single-node \
  "$PROJECT_DIR/infrastructure/wazuh/docker-compose-hardening.patch"
```

The resulting published ports should be:

| Port | Service | Exposure |
|---|---|---|
| 1514/TCP | Agent communication | 127.0.0.1 |
| 1515/TCP | Agent enrolment | 127.0.0.1 |
| 514/UDP | Syslog | 127.0.0.1 |
| 9200/TCP | Indexer | 127.0.0.1 |
| 443/TCP | Dashboard | 127.0.0.1 |
| 55000/TCP | Manager API | Not published |

If the patch check fails, inspect the differences and modify the port mappings manually. Do not force the patch onto an incompatible configuration.

Validate Docker Compose:

```bash
cd ~/Projects/wazuh-docker/single-node
sudo docker compose config --quiet
```

## 9. Generate Certificates and Start Wazuh

Generate the TLS certificates:

```bash
sudo docker compose -f generate-indexer-certs.yml run --rm generator
```

Start the infrastructure:

```bash
sudo docker compose up -d
```

Check the running containers:

```bash
sudo docker compose ps
```

Inspect the published ports:

```bash
sudo docker ps --format 'table {{.Names}}\t{{.Ports}}'
```

The expected containers are:

```text
single-node-wazuh.manager-1
single-node-wazuh.indexer-1
single-node-wazuh.dashboard-1
```

Once the services are ready, open the Dashboard:

```text
https://localhost
```

Use the credentials configured in the local Wazuh deployment.

Default credentials must be changed before using the infrastructure outside an isolated local laboratory.

The browser may display a certificate trust warning when using locally generated certificates.

## 10. Deploy Custom Detection Rules

Return to the project directory:

```bash
cd "$PROJECT_DIR"
```

Copy the DE-001 rule:

```bash
sudo docker cp \
  rules/wazuh/de001-suspicious-iis-child-process.xml \
  single-node-wazuh.manager-1:/var/ossec/etc/rules/
```

Copy the DE-002 rule:

```bash
sudo docker cp \
  rules/wazuh/de002-privileged-group-membership.xml \
  single-node-wazuh.manager-1:/var/ossec/etc/rules/
```

Validate the Wazuh analysis configuration:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  /var/ossec/bin/wazuh-analysisd -t
```

Check the exit code:

```bash
echo $?
```

Expected result:

```text
0
```

Resolve any configuration errors before restarting the Manager.

## 11. Configure Synthetic Event Collection

Create the synthetic log file:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  touch /var/ossec/logs/windows-threat-detection.json
```

Create a backup of the original configuration:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  cp /var/ossec/etc/ossec.conf /var/ossec/etc/ossec.conf.bak
```

Check whether the synthetic log source is already configured:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep -n 'windows-threat-detection.json' /var/ossec/etc/ossec.conf
```

If the location is already configured, do not add it again.

The supplied configuration contains:

```xml
<ossec_config>
  <localfile>
    <log_format>json</log_format>
    <location>/var/ossec/logs/windows-threat-detection.json</location>
  </localfile>
</ossec_config>
```

Append the configuration once:

```bash
cd "$PROJECT_DIR"

sudo docker exec -i single-node-wazuh.manager-1 \
  sh -c 'cat >> /var/ossec/etc/ossec.conf' \
  < infrastructure/wazuh/synthetic-log-collection.xml
```

Validate Logcollector:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  /var/ossec/bin/wazuh-logcollector -t
```

Restart the Manager:

```bash
sudo docker restart single-node-wazuh.manager-1
```

Check the Wazuh services:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  /var/ossec/bin/wazuh-control status
```

Confirm that the synthetic log file is being monitored:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep 'windows-threat-detection.json' /var/ossec/logs/ossec.log
```

## 12. Validate Rules Using Wazuh Logtest

Start an interactive Logtest session:

```bash
sudo docker exec -it single-node-wazuh.manager-1 \
  /var/ossec/bin/wazuh-logtest
```

### DE-001 — Positive Event

Submit the following JSON event:

```json
{"EventCode":1,"Computer":"LAB-WIN01","ParentImage":"C:\\Windows\\System32\\inetsrv\\w3wp.exe","Image":"C:\\Windows\\System32\\cmd.exe","User":"IIS APPPOOL\\DefaultAppPool"}
```

Expected result:

| Field | Value |
|---|---|
| Rule ID | 100101 |
| Level | 12 |
| Custom Detection | Matched |

### DE-001 — Negative Event

```json
{"EventCode":1,"Computer":"LAB-WIN01","ParentImage":"C:\\Windows\\explorer.exe","Image":"C:\\Windows\\System32\\cmd.exe","User":"LAB-WIN01\\testuser"}
```

Expected result: rule 100101 should not trigger.

### DE-002 — Positive Event

```json
{"win":{"system":{"eventID":"4732","channel":"Security","providerName":"Microsoft-Windows-Security-Auditing","computer":"LAB-WIN01"},"eventdata":{"targetUserName":"Administrators","targetSid":"S-1-5-32-544","memberName":"LAB-WIN01\\testuser","subjectUserName":"Administrator"}}}
```

Expected result:

| Field | Value |
|---|---|
| Rule ID | 100102 |
| Level | 10 |
| Custom Detection | Matched |

### DE-002 — Negative Event

```json
{"win":{"system":{"eventID":"4732","channel":"Security","providerName":"Microsoft-Windows-Security-Auditing","computer":"LAB-WIN01"},"eventdata":{"targetUserName":"Users","targetSid":"S-1-5-32-545","memberName":"LAB-WIN01\\testuser","subjectUserName":"Administrator"}}}
```

Expected result: rule 100102 should not trigger.

### DE-002 — Additional Positive Event

```json
{"win":{"system":{"eventID":"4732","channel":"Security","providerName":"Microsoft-Windows-Security-Auditing","computer":"LAB-WIN01"},"eventdata":{"targetUserName":"Remote Desktop Users","targetSid":"S-1-5-32-555","memberName":"LAB-WIN01\\testuser","subjectUserName":"Administrator"}}}
```

Expected result: rule 100102 should trigger at level 10.

Exit Logtest using Ctrl+C.

## 13. Test End-to-End SIEM Integration

Logtest checks rule behaviour, but it does not replace testing the normal SIEM event-processing pipeline.

### DE-001 Event Ingestion

Append a positive synthetic event:

```bash
sudo docker exec -i single-node-wazuh.manager-1 \
  sh -c 'cat >> /var/ossec/logs/windows-threat-detection.json' <<'EOF'
{"EventCode":1,"Computer":"LAB-WIN01","ParentImage":"C:\\Windows\\System32\\inetsrv\\w3wp.exe","Image":"C:\\Windows\\System32\\cmd.exe","User":"IIS APPPOOL\\DefaultAppPool"}
EOF
```

### DE-002 Event Ingestion

```bash
sudo docker exec -i single-node-wazuh.manager-1 \
  sh -c 'cat >> /var/ossec/logs/windows-threat-detection.json' <<'EOF'
{"win":{"system":{"eventID":"4732","channel":"Security","providerName":"Microsoft-Windows-Security-Auditing","computer":"LAB-WIN01"},"eventdata":{"targetUserName":"Administrators","targetSid":"S-1-5-32-544","memberName":"LAB-WIN01\\testuser","subjectUserName":"Administrator"}}}
EOF
```

Check the generated alerts:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep '"id":"100101"' /var/ossec/logs/alerts/alerts.json
```

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep '"id":"100102"' /var/ossec/logs/alerts/alerts.json
```

Both rule identifiers should appear in the alert records after the events have been processed.

## 14. Negative Integration Testing

Negative testing should confirm that events reach Wazuh without triggering the custom detections.

Record the initial number of custom alerts:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep -Ec '"id":"10010[12]"' /var/ossec/logs/alerts/alerts.json
```

Check the current JSON archiving configuration:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep 'logall_json' /var/ossec/etc/ossec.conf
```

If JSON archiving is disabled, temporarily enable it:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  sed -i 's|<logall_json>no</logall_json>|<logall_json>yes</logall_json>|' \
  /var/ossec/etc/ossec.conf
```

Validate and restart:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  /var/ossec/bin/wazuh-analysisd -t
```

```bash
sudo docker restart single-node-wazuh.manager-1
```

Once the Manager is running, replay the two negative JSON events from Section 12 using the same ingestion method as Section 13.

Check the archived events:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep -E 'explorer.exe|S-1-5-32-545' \
  /var/ossec/logs/archives/archives.json
```

Check the custom alert count again:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  grep -Ec '"id":"10010[12]"' /var/ossec/logs/alerts/alerts.json
```

The negative events should appear in the archive without increasing the custom alert count.

The actual alert count depends on previous tests and event replays.

Restore the original archiving configuration once testing is complete. If it was originally disabled:

```bash
sudo docker exec single-node-wazuh.manager-1 \
  sed -i 's|<logall_json>yes</logall_json>|<logall_json>no</logall_json>|' \
  /var/ossec/etc/ossec.conf
```

Validate the configuration and restart the Manager.

## 15. Investigate Alerts in Wazuh Dashboard

Open:

```text
https://localhost
```

Navigate to Threat Hunting.

Select a time range that includes the synthetic events.

Search for DE-001:

```text
rule.id: "100101"
```

Search for DE-002:

```text
rule.id: "100102"
```

Search for both detections:

```text
rule.id: "100101" OR rule.id: "100102"
```

Inspect the alert details, including:

- Rule identifier and severity.
- Decoded event fields.
- Synthetic computer and account information.
- Process relationships or security group identifiers.
- MITRE ATT&CK classification.
- Event timestamps.

The original laboratory produced three custom alerts, including an additional DE-001 regression test.

Repeated event ingestion may produce a different number of alerts.

## 16. Sigma and Splunk Validation

Check that both Sigma rules can be parsed:

```bash
cd "$PROJECT_DIR"
source .venv/bin/activate
```

```bash
python -c 'from sigma.collection import SigmaCollection; from pathlib import Path; rules = SigmaCollection.load_ruleset([Path("rules/sigma")]); print(f"Successfully parsed {len(rules.rules)} Sigma rules")'
```

Expected result:

```text
Successfully parsed 2 Sigma rules
```

Full Sigma validation can be attempted using:

```bash
sigma check rules/sigma/
```

During the original project, this check could not finish because of a MITRE ATT&CK database download error.

The generated Splunk queries are available in:

[Splunk SPL Queries](../rules/splunk/)

A Splunk instance is not required to reproduce the Wazuh laboratory.

Operational validation of the SPL queries remains future work.

## 17. Stop the Laboratory

To stop the infrastructure while retaining its existing containers:

```bash
cd ~/Projects/wazuh-docker/single-node
sudo docker compose stop
```

To start it again:

```bash
sudo docker compose start
```

Avoid removing persistent volumes unless a complete environment reset is intended.

Container recreation and the persistence of all manual configuration changes have not yet been fully validated.

Retain the original rule files and configuration files for future deployment.

## 18. Security Considerations

- Keep published services restricted to localhost.
- Do not expose the Wazuh Manager API unnecessarily.
- Change default credentials before broader use.
- Do not publish private certificates, credentials or API tokens.
- Keep Docker administration restricted to authorised users.
- Enable full JSON archiving only when required.
- Treat the supplied detection rules as experimental.
- Use synthetic data or telemetry from authorised systems.

This laboratory is intended for controlled learning and testing rather than production deployment.

## 19. Reproduction Limitations

The original project successfully validated detection logic, Wazuh Logtest behaviour, synthetic event collection, alert generation and Threat Hunting.

However:

- A complete clean installation using this guide has not yet been tested.
- Package availability and versions may change.
- The patch application procedure should be checked against the selected Wazuh release.
- Real Windows endpoint telemetry has not been tested.
- Splunk runtime validation remains incomplete.
- Production detection accuracy and performance have not been assessed.

## 20. References

- [Project Overview](../README.md)
- [Environment Details](../environment.txt)
- [Python Dependencies](../requirements.txt)
- [Detection Rules](../rules/)
- [Automated Tests](../tests/)
- [Technical Evidence](../evidence/)
- [Wazuh Documentation](https://documentation.wazuh.com/)
- [Wazuh Docker Repository](https://github.com/wazuh/wazuh-docker)
- [Sigma Documentation](https://sigmahq.io/)
- [Docker Documentation](https://docs.docker.com/)
