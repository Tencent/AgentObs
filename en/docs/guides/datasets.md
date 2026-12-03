# Datasets

> Datasets accumulate and reuse evaluation data. You can consolidate production traces, local evaluation files, or hand-curated samples into datasets and reuse them across debugging, tuning, regression testing, and issue reproduction.

## Key takeaways

1. Supports importing from traces, file upload, blank creation, and manual entry.
2. Each record contains input and output by default; you can add expected output, context, or scenario fields.
3. Records support edit, bulk change, delete, search, filter, and export.
4. Each record can be marked draft, pending review, enabled, or archived.
5. Deleting a dataset deletes all its records irreversibly, but does not delete the original traces.

## Basic concepts

| Concept | Description |
|---|---|
| Dataset | A collection of evaluation data with a name, description, and field structure |
| Data record | One entry in a dataset, holding content per the field structure |
| Field | A column definition of the dataset, deciding what each record can hold |
| Import record | Time, source, and result of one bulk import |

## Create a dataset

Prerequisites:

- An Agent Observability application already exists.
- For importing from traces, the application already has reported data.

Steps:

1. Open the target application and the "Datasets" tab.
2. Choose a creation method:
   - **Import from traces**: choose a time range, query conditions, and fields to save, turning real inputs/outputs into samples.
   - **File upload**: upload existing offline evaluation data; optionally download a template first.
   - **Blank creation**: accumulate samples from scratch, then enter manually or append later.
3. Enter the dataset name and description. Prefer names that reflect source and purpose, e.g. "customer-service regression set" or "timeout-call sample set".
4. Click "Preview" to inspect the data, then confirm creation.

In the Traces list you can also select targets, click "Add to dataset", and choose an existing or new dataset.

## Manage datasets

Dataset detail has two tabs: "Data detail" and "Import records".

### Data detail

| Operation | Description |
|---|---|
| Write data | Enter a single record manually, or bulk append via trace import, file upload, or pasted content |
| Maintain status | Edit records, or change status to draft, pending review, enabled, archived |
| Bulk actions | Select multiple records for bulk change or delete |
| Configure fields | Add, edit, hide, or disable fields in the table header |
| List settings | Adjust row height, visible columns, column order |
| Search & export | Filter by keyword or condition; export all or a specified count by current filter |

### Import records

View the time, source, and result of each bulk import. On failure, inspect the reason here, then adjust the data format or field mapping.

## Delete a dataset

Deleting from the list or detail page requires confirmation. Deletion removes all data records irreversibly and may affect evaluation flows that depend on the dataset; the original Trace data is unaffected.
