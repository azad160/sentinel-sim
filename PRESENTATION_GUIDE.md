# Interview & Presentation Guide

This guide helps you present **Sentinel-Sim** to hiring managers, interviewers, and recruiters (specifically for **Ausbildung** applications in Germany or junior security/software engineering roles).

---

## 💡 How to Pitch This Project (The 30-Second Elevator Pitch)

> *"I designed and built **Sentinel-Sim**, a modular Python security framework that simulates server attacks (Red Team) and implements real-time defensive monitoring (Blue Team). It streams Linux authentication logs, parses metadata in real-time, calculates dynamic threat scores, and executes automated firewall bans (UFW/iptables). It has zero external library dependencies, showcasing my system administration and backend development skills using native Python multi-threading and regex."*

---

## 🛠️ Key Technical Highlights to Mention

When interviewers ask about technical challenges or architecture decisions, focus on these talking points:

### 1. Multi-threaded Concurrency (`threading` & `queue`)
*   **Why it matters:** In a real server, parsing logs and deciding threat scores must not block the system.
*   **The solution:** I decoupled the log tailing loop (`izleyici.py`) from the threat evaluation loop (`analizci.py`) by running them in separate threads, communicating safely using a thread-safe `queue.Queue`.

### 2. Custom Threat Scoring Algorithm
*   **Why it matters:** Simple rate-limiting (e.g. banning after 5 attempts) is easy to bypass.
*   **The solution:** I designed a multi-variable threat engine. It increments scores based on attack speed, targeted usernames (adding `+5` weight if they target the administrative `root` user), and attack vector diversity.

### 3. Verification & Testing Framework (Red Team Sim)
*   **Why it matters:** Software is useless unless it is thoroughly verified.
*   **The solution:** I built a mock network generator that creates realistic `syslog` syntax in a local log file, and automated scenarios (fast/slow brute force, distributed botnets, mixed traffic) to stress-test the detection logic.

---

## 📈 Demonstration Steps (Live Demo)

If you are showing this live or in a recording:

1.  **Launch the Dashboard:** Run `python tests/test_runner.py` and show the CLI menu.
2.  **Execute Scenario 4 (Mixed Traffic):**
    *   Explain that this simulates a production server where actual users are working while a hacker is attempting to brute-force passwords.
    *   Point out that the **Green lines** represent successful logins from a safe user (`mesutktas`), which the system correctly ignores (Zero False Positives).
    *   Point out the **Red / Critical alerts** where the threat analyzer detects malicious IPs and generates active `sudo ufw deny` firewall rules.
3.  **Show the Output:** Show the generated JSON report under the `raporlar/` folder, demonstrating that the system stores historical event data for security auditing.

---

## 🇩🇪 Keywords for German Ausbildung Interviewers
If presenting to German companies (Ausbildungsbetriebe), use these key terms:
*   **Eigeninitiative** (Self-initiative) - Building projects outside school.
*   **Fachinformatiker für Systemintegration** - Align this project with system monitoring, log file analysis, UFW firewall configuration, and Linux administration.
*   **Fachinformatiker für Anwendungsentwicklung** - Align this with Object-Oriented Programming (OOP), modular code design, Multi-threading, and Git version control.
