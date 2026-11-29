# Azure deployment assets

`bicep/main.bicep` provisions an ADLS Gen2-enabled StorageV2 account, a private filesystem and an Azure SQL logical server/database. It does not configure production networking, private endpoints, managed identity role assignments, diagnostic settings, Key Vault, firewall rules or ADF itself. Those should be configured before production use.

The ADF JSON under `data_factory/pipelines/` is a starter definition. It references linked services, datasets and Function App endpoints by name; those supporting resources and their parameters must be created in the target factory. Validate the pipeline in Azure Data Factory Studio before publishing. The included pipeline is not represented as deployed or cloud-tested.

Use `az deployment group create` with a resource group and secure parameters. Review SKU availability and current pricing first. The SQL Basic SKU is an illustrative low-tier choice and may not be appropriate or available in every scenario.
