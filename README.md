# BRSR Automated Data Reconciliation Engine

An automated compliance framework designed to cross-examine unstructured environmental corporate PDF disclosures against regulatory SEBI XBRL database ledgers with high floating-point precision.

## Repository Architecture
```text
├── Data/
│   └── BRSR_Data_Verification_Report.xlsx  # Side-by-Side Executive Presentation Asset
├── brsr_mapping_dict.py                     # SEBI Taxonomy Structural Cleansers
├── reconcile_engine.py                      # Master Programmatic Audit Core Module
├── export_report.py                         # Side-by-Side Data Presentation Layer
├── .gitignore                               # Code Governance Scope Filters
└── README.md                                # Setup & Deployment Blueprint