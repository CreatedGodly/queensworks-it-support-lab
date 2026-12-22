# Part 4 | Manage MFA and a department transfer

[Lab overview](../../README.md#lab-parts) · 4 of 5

I used a lab employee in Microsoft Entra ID to practice two different tasks. One concerned sign-in after a phone replacement. The other changed access when the employee moved departments.

## 1. Verify the employee and investigate QW-1

I created the lab employee under **Users** in Microsoft Entra ID. For the high-priority phone replacement incident, I documented simulated identity checks in Jira before changing any authentication methods.

<details>
<summary>Review the simulated identity checks</summary>

![Jira records directory, manager and photo ID checks before recovery](../evidence/verification.webp)

</details>

In **Sign-in logs → Authentication Details**, I found a successful password step. I focused on the authenticator the employee had lost access to after replacing the phone.

![Entra records a correct password for the sign-in](../evidence/password.webp)

## 2. Register the replacement authenticator

I selected **Require re-register multifactor authentication** and refreshed the authentication methods page. It showed no usable method.

![Entra shows no default or usable authentication method](../evidence/cleared.webp)

I registered an authenticator app through **Security info** and checked that the account listed a time-based one-time password (TOTP) method.

![Security info lists the new authenticator app method](../evidence/totp.webp)

I then checked why the next session opened without a code prompt. Entra recorded the MFA requirement as **Previously satisfied**.

![Authentication Details shows a previously satisfied MFA requirement](../evidence/prior-claim.webp)

**Evidence limit** — Jira shows QW-1 as completed and fixed. An existing session opened without a new code prompt. The MFA requirement label alone cannot confirm that a new challenge succeeded on the replacement phone. The [MFA guide](../knowledge-base/KB-001-Entra-MFA-Recovery.md) explains how to verify that separately.

## 3. Establish access before the transfer

1. In Entra ID, open the lab employee account.
2. Under **Groups**, create three groups with **Security** as the group type and **Assigned** as the membership type.
3. Open the user's **Groups** view and use **Add memberships** to assign QW-All-Employees and QW-Operations. Leave QW-Finance unassigned until the transfer.
4. Confirm the starting list contains exactly the two expected memberships.

<details>
<summary>Review the company-wide group settings</summary>

I used assigned membership so I could change departmental access while preserving the company-wide group.

![QW-All-Employees configured as an assigned security group](../evidence/baseline-group.webp)

</details>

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

![Entra audit log shows successful removal followed by addition](../evidence/audit.webp)

**Checkpoint** — The final group list contained QW-All-Employees and QW-Finance. The [audit summary](../access-review.md) records the removal at 2:56:52 AM and the addition at 2:57:59 AM. These checks verified group membership. Application permissions were outside the test.

---

[Part 3 · Investigate six linked Jira incidents](03-incident-response.md) · [Part 5 · Automate Jira reporting with Python](05-reporting.md)
