# KB-001 | Recover Microsoft Entra MFA after a phone replacement

**QueensWorks IT Service Desk** · Simulated lab · Daniel Singh  
**Audience** – Service desk technicians and identity administrators  
**Related incident** – QW-1 · High priority · Completed · Fixed

## When to use this guide

An employee replaced their phone and can no longer complete multifactor authentication (MFA). Ask which application failed, when it happened, and whether the old phone is still in the employee's possession.

**Stop and escalate** if the employee reports theft, unexpected prompts, or unfamiliar authentication methods. Route the case to security. If identity verification fails, make no account changes.

## Choose the recovery path

1. Verify the employee through the organization's approved identity verification process. Never ask for a password, one-time code, or registration QR image.
2. Match the reported time and application to the employee's Microsoft Entra sign-in event. Check **Authentication Details** for the method and result. If a policy blocked access, send the event details to the identity team for review.
3. Ask whether the employee has another registered method they can still use.

| Available access | Technician action |
| --- | --- |
| Another approved method works | Guide the employee to [Security info](https://mysignins.microsoft.com/security-info). Have them sign in, select **Add sign-in method**, and register the approved authenticator on the replacement phone. |
| No registered method works | Escalate to an authorized identity administrator for verified account recovery. Include the failed sign-in time, application, and methods unavailable. Keep MFA enabled. |

## Verify before closing

- Have the employee sign in to the affected application and complete an MFA challenge with the replacement phone.
- Match the test to the sign-in log. A session that reused a previous MFA claim does not demonstrate that the new phone works. If necessary, arrange a fresh challenge through the identity team.
- Once the replacement works, remove the obsolete registration under the approved procedure. Confirm the employee still has a working sign-in method.
- Record the test time, application, method type, result, and any changes in Jira. Exclude secrets and registration images.

## Lab evidence

The Jira export shows that QW-1 concerned MFA after a phone replacement. It was marked fixed on December 22, 2026. The export does not identify the recovery method used. The steps above are guidance for future cases.

## Microsoft references

- [Manage user authentication methods](https://learn.microsoft.com/entra/identity/authentication/howto-mfa-userdevicesettings)
- [Review MFA sign-in events](https://learn.microsoft.com/entra/identity/authentication/howto-mfa-reporting)
