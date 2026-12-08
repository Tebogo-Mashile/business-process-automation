"""Validate purchase requests and route them according to simple approval rules."""
from pathlib import Path
import argparse
import pandas as pd

REQUIRED = ["request_id", "requester", "supplier", "cost_centre", "amount", "description"]

def process_requests(df: pd.DataFrame, manager_threshold: float = 5000.0):
    missing_columns = set(REQUIRED) - set(df.columns)
    if missing_columns:
        raise ValueError(f"Input is missing columns: {', '.join(sorted(missing_columns))}")
    results, exceptions = [], []
    for _, row in df.iterrows():
        issues = []
        for field in ["request_id", "requester", "supplier", "cost_centre", "description"]:
            if pd.isna(row[field]) or not str(row[field]).strip():
                issues.append(f"MISSING_{field.upper()}")
        try:
            amount = float(row["amount"])
            if amount <= 0:
                issues.append("AMOUNT_MUST_BE_GREATER_THAN_ZERO")
        except (TypeError, ValueError):
            amount = None
            issues.append("INVALID_AMOUNT")
        if issues:
            outcome = "REJECTED"
            exceptions.append({"request_id": row.get("request_id", ""), "issues": "; ".join(issues)})
        elif amount > manager_threshold:
            outcome = "REQUIRES_MANAGER_APPROVAL"
        else:
            outcome = "READY_FOR_APPROVAL"
        record = row.to_dict()
        record["amount"] = amount
        record["workflow_status"] = outcome
        record["approval_route"] = ("Manager" if outcome == "REQUIRES_MANAGER_APPROVAL"
                                    else "Manual correction" if outcome == "REJECTED"
                                    else "Budget owner")
        results.append(record)
    return pd.DataFrame(results), pd.DataFrame(exceptions, columns=["request_id", "issues"])

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/purchase_requests.csv")
    parser.add_argument("--output", default="output")
    parser.add_argument("--manager-threshold", type=float, default=5000.0)
    args = parser.parse_args()
    if args.manager_threshold <= 0:
        parser.error("--manager-threshold must be greater than zero")
    try:
        requests = pd.read_csv(args.input)
        processed, exceptions = process_requests(requests, args.manager_threshold)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        parser.error(str(exc))
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    processed.to_csv(out / "processed_requests.csv", index=False)
    exceptions.to_csv(out / "manual_review_exceptions.csv", index=False)
    print(f"Processed {len(processed)} purchase requests.")
    print(f"Ready for approval: {(processed.workflow_status == 'READY_FOR_APPROVAL').sum()}")
    print(f"Manager approval required: {(processed.workflow_status == 'REQUIRES_MANAGER_APPROVAL').sum()}")
    print(f"Rejected for manual correction: {(processed.workflow_status == 'REJECTED').sum()}")
    print(f"Reports saved to: {out.resolve()}")

if __name__ == "__main__":
    main()
