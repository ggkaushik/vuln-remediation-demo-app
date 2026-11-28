# vuln-remediation-demo-app

**Intentionally vulnerable demo application. Do not deploy. Contains no real secrets.**

A small three-service app used to demonstrate an AI-assisted vulnerability remediation
workbench: GitHub code scanning (CodeQL), Dependabot and secret scanning report the
weaknesses below, and fixes arrive as pull requests for human review.

| Service | Stack | Path |
| --- | --- | --- |
| statements | Python / Flask | `services/statements` |
| profiles | Node / Express | `services/profiles` |
| reports | Python / Flask | `services/reports` |

The weaknesses are deliberate and simple (string-built SQL, unchecked file paths, shell
commands from input, reflected input, outdated dependencies). There is no exploit code.
All data is fictional.
