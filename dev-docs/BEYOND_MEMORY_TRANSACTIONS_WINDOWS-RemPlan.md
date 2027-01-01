# Checkpoint handle correction

State P2-1 requires stable origin I/O while another reader remaps a
detached tail. Pin the segment file under the attachment lock for both
origin read and proposal write. Release the lock before either operation.
Reopen a populated unit, extend its tail, force rollover, detach the
first segment and coordinate a second thread attaching inside origin
read. The observed handle was replaced once on 894d6468. Require zero
replacements, successful publication and sealing. Windows Release now
passes the regression and all 107 selected Mapped checks.
