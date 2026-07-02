# 🛡️ Sentinel-Sim: Real-Time Log Monitoring & Threat Analysis Simulation

A modular, zero-dependency Python framework designed to simulate cybersecurity attacks (**Red Team**) and demonstrate real-time defensive monitoring, automated firewall mitigation, and reporting (**Blue Team**).

> ⚠️ **LEGAL DISCLAIMER:** This project is designed strictly for educational purposes, local testing, and security auditing. It must not be used on unauthorized networks or systems.

---

## 🏗️ Architecture Overview

The system operates as a modular Red Team / Blue Team simulation environment where attack traffic is parsed, analyzed, and mitigated in real-time.

```
┌──────────────────────────────────────┐       ┌──────────────────────────────────────┐
│          RED TEAM (Attacker)         │       │          BLUE TEAM (Defender)        │
│                                      │       │                                      │
│  🗡️ SSH Brute Force Simulator       │       │  👁️ Log Monitor (tail -f parser)     │
│  🔍 Port Scan Simulator              │──────▶│  🧠 Threat Analyzer (Score Engine)   │
│  📝 Fake Syslog Log Generator        │       │  🛡️ Active Blocker (UFW/iptables)    │
│  📋 Pre-packaged Scenarios           │       │  📊 Reporter (Console & JSON Reports)│
└──────────────────────────────────────┘       └──────────────────────────────────────┘
                   │                                              │
                   └─────────── simulated test_log/auth.log ──────┘
```

---

## 📦 Core Technologies & Features

*   **Language:** 100% Python 3 (Standard Library only - zero external package dependencies).
*   **Concurrency:** Multi-threaded architecture (`threading` & `queue.Queue`) for decoupled real-time log streaming and threat scoring.
*   **Data Parsing:** Advanced Regular Expressions (`re`) to extract source IPs, targeted usernames, timestamps, and attack patterns.
*   **Dynamic Mitigation:** Automated shell execution simulation for Linux `UFW` (Uncomplicated Firewall) and `iptables`.
*   **Compatibility:** Cross-platform support (Windows terminal coloring auto-configuration via `ctypes` Virtual Terminal API).

---

## 📁 Project Structure

```
ubuntu_guvenlik_testi/
├── config.py                     # Shared configurations, thresholds, and color mappings
├── README.md                     # This file (Project documentation)
├── PRESENTATION_GUIDE.md         # Guide on how to present this project for interviews
├── blue_team/                    # 🔵 Defensive Monitoring Modules
│   ├── __init__.py
│   ├── izleyici.py               # Log tailer and regex event parser
│   ├── analizci.py               # State engine & multi-variable threat scorer
│   ├── engelleyici.py            # Dynamic IP firewall rule simulator (UFW/iptables)
│   └── raporlayici.py            # Colored alerts, ASCII art alerts, and JSON statistics generator
├── red_team/                     # 🔴 Attack Simulation Modules
│   ├── __init__.py
│   ├── fake_log_generator.py     # Syslog auth.log formatter
│   ├── ssh_brute_sim.py          # Fast, slow, and distributed dictionary attack simulations
│   ├── port_scan_sim.py          # Sequential TCP & SYN port scan simulations
│   └── scenarios.py              # Automated, multi-staged test scenarios
└── tests/                        # 🧪 Orchestration & Verification Log Directory
    ├── __init__.py
    ├── test_runner.py            # Interactive CLI interface coordinating both teams
    └── test_log/
        └── auth.log              # Target file for streaming simulations
```

---

## 🧠 Threat Scoring Engine

The threat score for any unique IP address is calculated dynamically within a sliding time window (default: 5 minutes):

$$\text{Threat Score} = \text{Event Count} + \text{Diversity Bonus} + \text{Velocity Bonus} + \text{Root Targeted Bonus}$$

### Scoring Variables:
| Variable | Value | Description |
|---|---|---|
| **Base Score** | `+1` per event | Number of failed authentications detected in the current time window. |
| **Diversity Bonus** | `+3` | Added if the IP uses multiple attack styles (e.g., mixing Invalid User & Failed Password). |
| **Velocity Bonus** | `+2` | Added if authentication attempts exceed 1 request per second (automated brute force). |
| **Root Targeted Bonus** | `+5` | Added if the attacker targets the `root` administrative account. |

### Severity Actions:
| Level | Score | Action Taken |
|---|---|---|
| 🔵 **LOW** | 1-3 | Event logged, baseline threat tracking started. |
| 🟡 **MEDIUM** | 4-6 | Warning output, close monitoring activated. |
| 🔴 **HIGH** | 7-9 | IP flagged as an active threat, **Firewall block triggered**. |
| 🚨 **CRITICAL** | 10+ | Immediate **Firewall block** + Console ASCII security alarm. |

---

## 🚀 Getting Started & Execution

To run the interactive orchestration console and execute the test scenarios:

1.  **Clone and navigate to the project directory:**
    ```bash
    cd ubuntu_guvenlik_testi
    ```

2.  **Execute the Test Runner:**
    ```bash
    python tests/test_runner.py
    ```

### CLI Menu:
```text
╔══════════════════════════════════════════════════════════╗
║       🛡️  Ubuntu Security Pentest Simulator  🛡️          ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  1. Scenario 1: Classic SSH Brute Force Attack           ║
║  2. Scenario 2: Distributed Botnet Attack                ║
║  3. Scenario 3: Stealth / Slow Dictionary Attack         ║
║  4. Scenario 4: Mixed Traffic (Legitimate vs Attack)     ║
║  5. Scenario 5: Full Integration Suite (All Scenarios)   ║
║  6. Custom Attack Configuration                           ║
║                                                          ║
║  0. Exit                                                 ║
╚══════════════════════════════════════════════════════════╝
```

### 📋 Test Scenarios Breakdown:
*   **Scenario 1 (Classic Brute Force):** Rapid attempts from a single IP (50 hits, 0.05s intervals). Tests immediate speed-based mitigation.
*   **Scenario 2 (Distributed Botnet):** Attacks distributed across 20 distinct IPs (5 attempts each). Tests system-wide scalability and concurrent blocking.
*   **Scenario 3 (Stealth Attack):** Slow attempts spaced at 2.0s intervals. Tests whether the sliding time window correctly accumulates low-frequency threats.
*   **Scenario 4 (Mixed Traffic):** Interleaves legitimate successful logins with malicious attempts. Validates the **False Positive rate** (the system must block attackers while letting valid traffic through).

---

## 🔧 Running Individual Modules

You can execute modules independently to verify specific functions:

```bash
# Run log monitoring and parsing only
python blue_team/izleyici.py

# Run standalone local threat analysis test
python blue_team/analizci.py

# Execute local port scan simulation
python red_team/port_scan_sim.py
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
