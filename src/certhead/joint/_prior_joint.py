"""Replay a report and apply one predeclared observation ceiling."""
from fractions import Fraction
from .aggregate import verify
from .aggregate._margins import rational

OBSERVERS = ("instruction_only", "instruction_and_selected_report", "all_reports_and_instruction")


def joint(request, report, *, observer, max_factor, per_request, per_call):
    receipt = verify(request, report, per_request=per_request, per_call=per_call)
    if observer not in OBSERVERS:
        raise ValueError("Expected an observation model for one changed input signal")
    ceiling = rational(max_factor)
    if ceiling < 1:
        raise ValueError("A probability-ratio ceiling must be at least one")
    factor = report["disclosure"]["laws"][observer]["factor"]
    privacy_pass = Fraction(factor) <= ceiling
    cost = report["cost"]
    joint_status = cost["qualifying"] if privacy_pass else "none"
    status = {"all":"supported", "none":"excluded", "some":"unresolved"}[joint_status]
    return dict(format="certhead.aggregate.joint/1", receipt=receipt,
                observer=observer, max_factor=max_factor, factor=factor, privacy_pass=privacy_pass,
                base=report["decision"]["status"], charges=cost["charges"],
                qualifying=cost["qualifying"], joint=joint_status, status=status,
                scope="Conditional on the specified observation, one fixed decision and declared evidence.",
                operating_permission=False, commercial_clearance=False, release_authorized=False,
                field_validation=False, external_replication=False)


