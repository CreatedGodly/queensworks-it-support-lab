# Part 4 | Manage MFA and a department transfer

[Lab overview](../../README.md#lab-parts) · 4 of 5

I used a lab employee in Microsoft Entra ID to practice two different tasks. One concerned sign-in after a phone replacement. The other changed access when the employee moved departments.

## 1. Set up the lab identity

1. In Microsoft Entra ID, open **Users** and create the lab employee account.
2. Under **Groups**, create three groups with **Security** as the group type and **Assigned** as the membership type.
3. Open the user's **Groups** view and use **Add memberships** to assign QW-All-Employees and QW-Operations. Leave QW-Finance unassigned until the transfer.
4. Confirm the starting list contains exactly the two expected memberships.

## 2. Document the phone replacement incident

I recorded QW-1 as a high-priority incident. The employee could no longer complete MFA after replacing a phone. In the lab, I registered an authenticator app and reviewed the sign-in information in Entra.

For a repeat exercise, use the account's **Security info** page to register an approved method and complete its verification prompt. Then compare a fresh sign-in with **Authentication Details** in the corresponding log event.

**Evidence limit** — Jira shows QW-1 as completed and fixed. An existing session opened without a new code prompt. The MFA requirement label alone cannot confirm that a new challenge succeeded on the replacement phone. The [MFA guide](../knowledge-base/KB-001-Entra-MFA-Recovery.md) explains how to verify that separately.

## 3. Define the department transfer

I recorded QW-8 in Jira as a service request with the labels **IAM** and **Department-Transfer**. The request specified an Operations-to-Finance move effective December 22, 2026.

| Action | Assigned security group |
| --- | --- |
| Retain | QW-All-Employees |
| Remove | QW-Operations |
| Grant | QW-Finance |

**Approval checkpoint** — The initial workflow had no approver assigned. The lab request moved to a standard service request and its description still showed pending simulated authorization. In a live environment, stop here until an authorized manager approves the change. A resolved ticket cannot substitute for that approval.

## 4. Perform and verify the lab changes

1. In the lab user's **Groups** view, I selected QW-Operations and chose **Remove memberships**.
2. I refreshed the list and confirmed that QW-All-Employees remained.
3. I chose **Add memberships**, selected QW-Finance and refreshed again.
4. In **Audit logs**, I opened the two successful GroupManagement events. Under **Modified Properties**, I checked the old group name for the removal and the new group name for the addition.

**Checkpoint** — The final group list contained QW-All-Employees and QW-Finance. The [audit summary](../access-review.md) records the removal at 2:56:52 AM and the addition at 2:57:59 AM. These checks verified group membership. Application permissions were outside the test.

---

[Part 3 · Investigate six linked Jira incidents](03-incident-response.md) · [Part 5 · Automate Jira reporting with Python](05-reporting.md)
