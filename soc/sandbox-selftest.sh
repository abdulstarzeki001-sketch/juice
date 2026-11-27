#!/bin/sh
set -eu
host_ns=$(readlink /proc/self/ns/net)
sandbox_ns=$(timeout 5 bwrap --unshare-all --die-with-parent --new-session --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --clearenv --setenv PATH /usr/bin:/bin /usr/bin/python3 -c 'import os; assert not os.path.exists("/home"); print(os.readlink("/proc/self/ns/net"))')
test "$host_ns" != "$sandbox_ns"
printf 'PASS: distinct network namespace, host home absent, benign self-test only
'
