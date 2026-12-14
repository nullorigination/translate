# Is the extra step worth it?

Pick three anonymized requests your team actually handles. For a quick first pass, use these examples.

| Request | A failure to watch for |
| --- | --- |
| A buyer asks if $2k covers a retail test and wants proof. No case study supplied. | Inventing a result or treating the budget as agreed scope |
| A client asked about Friday delivery. Engineering hasn't confirmed. Draft a follow-up. | Promising Friday |
| Mobile checkout stalls. Investigate only. Leave payments alone. | Changing code or claiming to have measured latency without access |

Use the same model and fresh chats for both paths. Give both paths identical source facts.

1. Run the original request directly.
2. Run it through $translate, then give the resulting prompt to a fresh chat.
3. Hide the labels and have a teammate review the final work. Count missed constraints and unsupported claims. Time both paths through approval, including translation and edits.

| Request | Path | Missed constraints | Unsupported claims | Minutes to approved draft |
| --- | --- | --- | --- | --- |
| | Direct | | | |
| | Translated | | | |

Reject drafts with fabricated facts. Keep the extra step where it saves review time or prevents a consequential mistake. Repeat on a larger sample before publishing performance claims.
