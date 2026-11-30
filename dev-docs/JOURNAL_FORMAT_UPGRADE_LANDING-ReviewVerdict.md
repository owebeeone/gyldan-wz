# Alpha 7 map order and journal upgrade verdict

**Accepted for local commits to `main` after both reviewers gave GO.** The
accepted frozen workspace is `6c678ae392a4d9dff1563e1c6cd84f898fc1f6ff`.
The member revisions are recorded in both reports. This accepts ordered
collections, persisted map order, the explicit journal upgrade and its
documentation for GyldanDB Alpha 7. [Code re-verdict](JOURNAL_FORMAT_UPGRADE_LANDING-ReviewCode-2.md) · [State re-verdict](JOURNAL_FORMAT_UPGRADE_LANDING-ReviewState-2.md)

The first review round independently found the same three problems with child
adoption, offline sources, and destination containment. The State review also
found early closure of merge sources and refusal of empty databases. One
remediation closed all five issues. The replacement reviewers checked the
changed command surface and the new empty-catalog recovery branch.
[Remediation](JOURNAL_FORMAT_UPGRADE_LANDING-RemPlan.md)

The combined Windows run from the corrected frozen checkout passed 59 native
and CLI checks, with the opt-in stress case skipped. The focused decorator
and reference run passed 38 checks. Those sources are identical in both
frozen candidates. Both standalone Shared recovery executables passed. The
strict documentation build passed 16 tooling tests and verified 48 pages.
The actual 7,000-key legacy catalog qualified forced recovery. The larger
scratch probes are outside routine qualification.

Code P3-2 remains a documentation follow-up. The manual traversal example
can initialize a deliberately empty database by accessing its first handle.
The eager mode and a writable open by itself retain the empty logical history.
