---
audited-by: []
---

# Review Findings

Every finding is five answers, whether it's feedback on my PR or my review of someone else's:

1. **Problem:** what happens, what should happen instead, and what says so, such as the ticket or a documented rule.
2. **Proof:** the code path or measurement that shows it.
3. **Likelihood:** how it happens in production, who hits it, and how often. Use a number wherever the data or logs have one.
4. **Impact:** what goes wrong for them, how long it lasts, and what still works.
5. **Scope:** why it belongs to this PR. Either the diff causes it or the ticket asks for it. Say so if the old code did it too.

**Judging a finding:** answer all five yourself, from the code and data. Drop the finding if any answer fails, such as a scenario that needs a contrived setup or a problem that hurts nobody.

**Writing a finding:** the comment is the five answers, in order, one or two sentences each. A question for the author goes last.

Example:

> - **Problem:** cancelling a paid order keeps the customer's payment. The ticket says cancelling refunds it.
> - **Proof:** `CancelOrder` sets the order's status and never calls `RefundPayment`.
> - **Likelihood:** 40 of the 1,200 orders cancelled last month were already paid.
> - **Impact:** the customer waits until someone refunds them by hand. The order still shows as cancelled.
> - **Scope:** the ticket asks for the refund. The old code had the same problem.
>
> Will the refund ticket you mention cover this?
