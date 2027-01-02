# Ordinary v6 model review remediation

Target main, next alpha, proposed RC3. No backport. Both reviews of
9978d72 are NO-GO. Merge both P2-1 reports into one capacity fix and
include Code P2-2 in the same revision. Re-review remains pending.

1. Charge the actual projected extent bytes to paged scratch. Under the
   exclusive writer lease, use only unpublished allocation space during
   sizing. Keep a private allocation index and publication word. Prepare
   segments on demand during sizing, preserve projected bytes before
   real apply, compare before the hook. Check refusal, abort, old reader
   pins, spill and successful live and recovery application on 128 MiB
   segments with temporary files denied.
2. Provide typed created_concept lookup on Resolved. Let live and replay
   resolve their own distinct index representations. Verify mixed effects
   with both implementations.
3. Recheck the two findings and any changes they introduced on the final
   pinned tuple. Include the AGENTS.md mutation rule in both briefs. No
   release approval until both reviewers agree and tests pass.
