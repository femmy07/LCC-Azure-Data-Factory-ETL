# Azure Data Factory publishing pilot

## Boundary

Python performs the extraction, checks and transformations locally. ADF moves approved CSV outputs from ADLS Gen2 into an existing Azure SQL database. The ARM template creates two datasets and one pipeline with nine sequential Copy activities. There is no trigger, cloud Python runtime, automatic upload, monitoring service or infrastructure provisioning. Deploy only into a dedicated sandbox. Storage, database and pipeline use may incur charges.

## Prerequisites

1. Use a sandbox factory, Azure SQL database and ADLS Gen2 file system. Configure approved connectivity and an integration runtime that can reach both systems. Use a managed identity for the two linked services. No keys are packaged.
2. Create and test an AzureBlobFS linked service for the lake and an AzureSqlDatabase linked service for the database in ADF. Grant access to the required input folder and only the SQL permissions required for upsert and staging. Confirm access to the temporary staging mechanism. Keep credentials out of source control.
3. With a deployment identity, run sql/azure.sql against the empty sandbox database in a client that supports GO. The script creates missing tables only. It neither creates a database nor migrates existing schemas. Verify primary keys, column types and foreign keys before loading.

## Deploy and exercise

Run from the repository root with Azure CLI authenticated to the correct subscription. Replace example names with existing sandbox resources. Review proposed changes before deployment. Use a factory without existing LCC resource names.

```powershell
az account show --output table
$rg = 'replace-resource-group'
$params = @('factoryName=replace-factory','lakeService=replaceLakeService','sqlService=replaceSqlService','fileSystem=replace-filesystem')
az deployment group validate --resource-group $rg --template-file adf/template.json --parameters @params
az deployment group what-if --resource-group $rg --template-file adf/template.json --parameters @params
# Only after successful review
az deployment group create --resource-group $rg --template-file adf/template.json --parameters @params
```

1. Use the local launcher's successful first batch. Check audit.csv, quarantine reasons and the SUCCESS marker. Upload the nine CSVs inside curated to a new, immutable lake path such as lcc/batch-001/curated. No credentials or raw/quarantined files belong there.
2. In Data Factory Studio open LCC_Publish. Pass the folder parameter as lcc/batch-001/curated with no file system or leading slash. Check source and sink previews and run once. Each activity depends on its predecessor succeeding. Review rows read, copied, rejected and error details in Monitor.
3. Run sql/verify-azure.sql. Compare row counts and totals against the same batch. Replay the same folder once to confirm unchanged totals. Investigate unexpected differences before scheduling anything.
4. For incremental batches use immutable changes folders only after a full baseline and verified sequence. Confirm handling of header-only CSVs during the pilot. If unsupported, publish all nine curated files instead. Never point this pipeline to raw files. Missing records are not deleted.
5. ADF copy activities do not provide a single cross-table transaction. Hide partial loads from downstream users. On failure preserve the source and logs, fix the cause and replay the same batch. For production add per-batch staging, transactional promotion, an applied-batch ledger, row-count controls and alerts. Test restore before any production use.
6. Remove only the lab resources you created after reviewing dependencies. Verify deletion and costs. Do not remove shared linked services or unrelated data.

## Microsoft documentation

- [Azure SQL copy and upsert settings](https://learn.microsoft.com/azure/data-factory/connector-azure-sql-database)
- [ADLS Gen2 connector](https://learn.microsoft.com/azure/data-factory/connector-azure-data-lake-storage)
- [Delimited text format](https://learn.microsoft.com/azure/data-factory/format-delimited-text)
