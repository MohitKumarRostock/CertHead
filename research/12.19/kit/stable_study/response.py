"""Enumerate all configured response ratios on the artificial binary example."""
import json

from certhead_unified import stable


def study():
    data = stable.example()
    rows = []
    for ratio in range(1, 65):
        item = stable.assess(dict(data, ratio=ratio))
        rows.append({key: item[key] for key in (
            "response_ratio", "privacy_ratio", "training_risk", "assessment_risk",
            "decoder", "segments", "privacy_met", "risk_met", "joint_support",
            "enumerated_assignments", "directed_message_checks")})
    return dict(format="certhead.head.sensitivity/1", input=data, rows=rows,
                accepted_ratios=[row["response_ratio"] for row in rows if row["joint_support"]],
                total_descriptions=sum(row["enumerated_assignments"] for row in rows),
                directed_message_checks=sum(row["directed_message_checks"] for row in rows),
                central_privacy_claim=False, operating_permission=False)


if __name__ == "__main__":
    print(json.dumps(study(), indent=2, sort_keys=True))
