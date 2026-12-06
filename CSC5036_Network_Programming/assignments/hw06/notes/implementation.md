# Implementation record

Executor: /root, Implementer, 2026-12-06. Baseline repository commit: 317c73d267d03b57795a85ce7ed1dfdd8fcafedb. Other-course uncommitted changes were present and left untouched. Work remains on master per root rules.

## Implemented
Six functions in src/Assignment-6/collective: descending-level relative-root broadcast, absolute-rank-order scatter/gather, ascending-level reduce, reduce+broadcast allreduce, and two-phase sendrecv ring allreduce. Reduction buffers copy input arrays. Size=1 and empty inputs return without inter-rank operations as applicable. Original archive, network, benchmarks and teacher tests remain unchanged (results/teacher-preservation.json).

## Actual local runs
1. Installed teacher dependencies into hw06/.venv. Initial sandbox download failed due DNS restriction; approved network-enabled installation succeeded. Frozen versions are in results/selftest-20261206/requirements-frozen.txt.
2. Initial pytest invocation failed before collection because an unrelated system ROS plugin imported a missing dependency. Preserved in results/selftest-20261206/.
3. Rerun with PYTHONPATH unset and PYTEST_DISABLE_PLUGIN_AUTOLOAD=1: 26 passed; a nonzero-root N=8 case failed during Comm initialization with OSError 98 Address already in use. Interrupted after diagnosis, preserving run.json and stdout.txt in results/selftest-20261206-isolated/.
4. Independent /root/verifier reproduced the teacher harness's contiguous-port allocation defect, then ran all 71 teacher assertions with an isolated port-selection plugin and additional actual TCP boundary tests. See notes/verification.md; these are the verifier's conclusions, not an author-issued independent approval.

## Cloud preparation and current limits
User supplied a new local key and eight t3.small hosts in a classmate account. User stated TA approved that account use. Local key permission is 0400; ignored by Git and never uploaded. Config name/ID have been filled locally and excluded from Git.
Initial connection checks through direct Wi-Fi and local SOCKS/HTTP proxy failed; subsequent physical-Wi-Fi SSH probes succeeded on all eight hosts. Operational inventory and logs are local/ignored under results/connection-20261206/. Proxy route inspection established both SSH and exit checks use the same proxy node, but exit addresses changed across checks. Physical Wi-Fi exit checks required real DNS resolution because the proxy's Fake-IP DNS misrouted earlier bound curl requests. Actual direct NAT addresses fell within the /29 communicated to the user. Latest all-eight successful probe: results/connection-20261206/20261206T104822Z-probe/. The console still shows TCP 20000–20100 restricted to the campus CIDR; the user has been asked to change that rule to the security group itself. SSH rules need no further change.

src/ec2_run.py prepares timestamped SSH probes, environment installation, credential-free source upload, unmodified teacher ping-pong and N=4/N=8 benchmarks, and CSV retrieval. src/analyze_results.py computes fitted parameters, model predictions, ratios and crossing intervals from real CSVs only. These orchestration scripts are not school submission files. They have been syntax checked; no cloud measurement has run yet.

## Remaining
Private inter-instance connectivity; actual ping-pong/N=4/N=8 measurements; data/figure provenance; English report using original headings; final local ZIP assembly and independent Reviewer assessment. Optional bonus not attempted.

## EC2 checks
Author self-test on rank 0: the unmodified teacher test suite passed all 71 tests in 73.60 seconds; raw log and command record are under results/connection-20261206/selftest-ec2-*/. Browser inspection of all eight selected instances showed Unlimited mode checked for every instance; the dialog was dismissed without changing settings. All eight instances were running t3.small in us-east-1a, with 3/3 status checks passed and hw6-sg attached. No multi-machine benchmark has run yet.

## Continuation: internal connectivity
Latest actual netcheck (20261206T105238Z) could launch on ranks 0, 1, 2 and 5, but every tested peer connection timed out; the other four SSH attempts timed out. A later console inspection showed the experimental TCP rule's source had become a single campus IP, which still excludes private EC2 peer traffic. Prepared (not saved) a console change replacing that CIDR rule with the same port range sourced from the group itself; the preview shows exactly one revoke and one new rule, with both SSH rules unchanged. Awaiting action-time user confirmation required by the browser tool.

Local orchestration now reuses successful SSH connections automatically for 600 seconds, caps source-upload waits at 90 seconds, and allows more startup overlap for peer checks. Teacher communication and benchmark code remain unchanged. The report working copy now contains setup, fitting method, and analytical formulas; empirical results remain explicitly pending.

## Measurement execution
Security-group self-reference was saved by the user; actual private TCP checks now succeed. Residual probe processes on ranks 4 and 7 were identified and terminated. A failed N=8 startup due to rank 7 port occupancy was preserved and all its processes stopped before retry. N=4 completed successfully on all ranks (20261206T110527Z-benchmark4). Ping-pong client completed all eight sizes (20261206T110449Z-pingpong); the server recorded the measurement client as done, then accepted a second connection which closed and caused ConnectionError. Independent verification corrected the earlier interpretation: the supplied termination marker is correct. The complete measurement client exited successfully; the later connection exception is preserved in the server log. Teacher code was not modified.
