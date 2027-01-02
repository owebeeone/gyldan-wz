# Consolidated decision on bb1291c

NO-GO. Both reviewers identified P2-1. Preserve existing canonical
validation for the requested list by projecting only that list during
hydration and validating the result. Retain block traversal for point
reads. Exercise malformed creation and property selectors in adopted
roots through both public calls. Recheck the live and replay wide case.
No scratch changes required. Target main, next alpha, proposed RC3.
