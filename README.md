# Business Process Automation – Purchase Request Validation

A Python workflow that processes purchase requests from CSV, applies configurable business rules, routes valid requests for approval, and separates exceptions for manual review.

## Features
- Reads a batch of purchase requests
- Validates required fields, positive amounts, and supplier details
- Applies approval thresholds
- Assigns outcomes: `READY_FOR_APPROVAL`, `REQUIRES_MANAGER_APPROVAL`, or `REJECTED`
- Creates a separate exception report
- Includes synthetic sample data and tests

## Run locally
Python 3.10+:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/process_requests.py
```
Outputs are saved to `output/`.
```bash
python src/process_requests.py --input data/purchase_requests.csv --output output --manager-threshold 5000
```

## Business rules
- Request ID, requester, supplier, cost centre, and amount are required.
- Amount must be a valid number greater than zero.
- Requests above the manager threshold require manager approval.
- Requests up to the threshold are marked ready for approval.
- Invalid requests are routed to the exception report for manual review.

## Important
The workflow does not issue purchase orders, approve payments, or connect to an ERP system. It demonstrates process automation and exception handling using fictional data. Real deployments need approval controls, audit trails, authentication, and integration with finance/procurement systems.
