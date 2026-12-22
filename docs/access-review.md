# Access review | Operations to Finance

[Project overview](../README.md) · QW-8 · December 22, 2026

An employee changed departments in the simulated organization. I compared the requested access with the existing assigned security groups, removed the previous department membership and verified the new group list.

| Security group | Before | After | Reason |
| --- | --- | --- | --- |
| QW-All-Employees | Member | Member | Retain company-wide access |
| QW-Operations | Member | Removed | End previous department membership |
| QW-Finance | Absent | Added | Assign destination department membership |

## Verify the change

The following summary transcribes the relevant Entra audit fields. Employee identifiers and directory object IDs are omitted.

| Recorded time | Activity | Modified group display name | Result |
| --- | --- | --- | --- |
| 2:56:52 AM | Remove member from group | QW-Operations appeared in the old value | Success |
| 2:57:59 AM | Add member to group | QW-Finance appeared in the new value | Success |

The final membership view showed the company-wide and Finance groups. The audit events establish the sequence of changes. Application-level permissions were not tested.

## Approval record

Jira marked the request resolved, but its description still listed simulated managerial authorization as pending. The evidence confirms the technical changes only. For a production transfer, record approval before making membership changes and retain the approval reference alongside the audit events.
