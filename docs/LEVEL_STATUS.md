# Level completion status

| Level | Scope | Repository status |
|---|---|---|
| 0 | Foundation, source, profiling, requirements and design | Previously completed in the user's local project; docs summarized here |
| 1 | Security reference, relationship checks, consolidated dataset | Previously completed locally; raw/consolidated data not bundled |
| 2 | Robust Python ingestion | Implemented in this repository; tests included |
| 3 | ADLS Gen2 Bronze upload | Azure upload implementation included; requires subscription and credentials |
| 4 | Data validation and standardization | Implemented locally; pytest coverage included |
| 5 | Azure SQL Silver | DDL and Python loader included; requires Azure SQL and ODBC driver to execute |
| 6 | dbt integration | dbt project/models/profile template included; requires SQL target and compatible adapter |
| 7 | Financial analytics | Gold dbt models included; requires dbt execution against SQL Server |
| 8 | Azure Data Factory | Pipeline template included; linked services, datasets and Function App endpoints need configuration |
| 9 | Incremental processing and monitoring | Idempotent key-based SQL MERGE and batch manifests/logging included; cloud monitoring remains deployment work |
| 10 | Testing and automation | Local unit tests and GitHub Actions workflow included |
| 11 | Final docs and demo | Documentation and runbook included; add screenshots after actual cloud deployment |

Do not describe cloud services as deployed until a successful deployment and run has been performed.
