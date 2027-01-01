# Delegated lease correction

Both P2-1 findings identify the same missing check. At the common
TableStore validation entry reject a missing epoch before inspecting
either authority. Move both kinds of lease, exercise the destinations,
reject the sources, abandon and reject all four. The new Windows Release
regression reproduced a segmentation fault on fc3c0cd before correction.
Require a passing rerun and focused independent review.
