"
"
"
Runs
the
Mochitest
test
harness
.
"
"
"
import
os
import
sys
SCRIPT_DIR
=
os
.
path
.
abspath
(
os
.
path
.
realpath
(
os
.
path
.
dirname
(
__file__
)
)
)
sys
.
path
.
insert
(
0
SCRIPT_DIR
)
import
ctypes
import
glob
import
json
import
numbers
import
platform
import
re
import
shlex
import
shutil
import
signal
import
socket
import
subprocess
import
sys
import
tempfile
import
time
import
traceback
import
uuid
import
zipfile
from
argparse
import
Namespace
from
collections
import
defaultdict
from
contextlib
import
closing
from
ctypes
.
util
import
find_library
from
datetime
import
datetime
timedelta
from
pathlib
import
Path
from
shutil
import
which
from
urllib
.
parse
import
quote_plus
as
encodeURIComponent
from
urllib
.
request
import
urlopen
import
bisection
import
mozcrash
import
mozdebug
import
mozinfo
import
mozprocess
import
mozrunner
from
manifestparser
import
TestManifest
from
manifestparser
.
expression
import
parse
from
manifestparser
.
filters
import
(
    
failures
    
pathprefix
    
subsuite
    
tags
)
from
manifestparser
.
util
import
normsep
split_manifest_list
from
mozgeckoprofiler
import
(
    
symbolicate_profile_json
    
symbolicate_profiles
    
view_gecko_profile
)
from
mozserve
import
DoHServer
Http2Server
Http3Server
MozHttp2Server
try
:
    
from
marionette_driver
.
addons
import
Addons
    
from
marionette_driver
.
marionette
import
Marionette
except
ImportError
as
e
:
    
error
=
e
    
def
reraise
(
*
args
*
*
kwargs
)
:
        
raise
error
    
Marionette
=
reraise
import
mozleak
from
leaks
import
LSANLeaks
ShutdownLeaks
from
mochitest_options
import
(
    
MochitestArgumentParser
    
build_obj
    
get_default_valgrind_suppression_files
)
from
mozlog
import
commandline
get_proxy_logger
from
mozprocess
.
termination
import
handle_termination
from
mozprofile
import
Profile
from
mozprofile
.
cli
import
KeyValueParseError
parse_key_value
parse_preferences
from
mozprofile
.
permissions
import
ServerLocations
from
mozrunner
.
utils
import
get_stack_fixer_function
test_environment
from
mozscreenshot
import
dump_screen
from
moztest
.
assertions
import
AssertionFailureParser
from
moztest
.
tsan
import
TSANErrorParser
from
moztest
.
ubsan
import
UBSanErrorParser
HAVE_PSUTIL
=
False
try
:
    
import
psutil
    
HAVE_PSUTIL
=
True
except
ImportError
:
    
pass
try
:
    
from
mozbuild
.
base
import
MozbuildObject
    
build
=
MozbuildObject
.
from_environment
(
cwd
=
SCRIPT_DIR
)
except
ImportError
:
    
build
=
None
here
=
os
.
path
.
abspath
(
os
.
path
.
dirname
(
__file__
)
)
NO_TESTS_FOUND
=
"
"
"
No
tests
were
found
for
flavor
'
{
}
'
and
the
following
manifest
filters
:
{
}
Make
sure
the
test
paths
(
if
any
)
are
spelt
correctly
and
the
corresponding
-
-
flavor
and
-
-
subsuite
are
being
used
.
See
mach
mochitest
-
-
help
for
a
list
of
valid
flavors
.
"
"
"
.
lstrip
(
)
MOZ_LOG
=
"
"
MOCHITEST_SERVER_LOGGING
=
False
TBPL_RETRY
=
4
class
MessageLogger
:
    
"
"
"
File
-
like
object
for
logging
messages
(
structured
logs
)
"
"
"
    
DELIMITER
=
"
\
ue175
\
uee31
\
u2c32
\
uacbf
"
    
BUFFERED_ACTIONS
=
set
(
[
"
test_status
"
"
log
"
]
)
    
VALID_ACTIONS
=
set
(
[
        
"
suite_start
"
        
"
suite_end
"
        
"
group_start
"
        
"
group_end
"
        
"
test_start
"
        
"
test_end
"
        
"
test_status
"
        
"
log
"
        
"
assertion_count
"
        
"
buffering_on
"
        
"
buffering_off
"
    
]
)
    
TEST_PATH_PREFIXES
=
[
        
r
"
^
/
tests
/
"
        
r
"
^
\
w
+
:
/
/
[
\
w
\
.
]
+
(
:
\
d
+
)
?
(
/
\
w
+
)
?
/
(
tests
?
|
a11y
|
chrome
)
/
"
        
r
"
^
\
w
+
:
/
/
[
\
w
\
.
]
+
(
:
\
d
+
)
?
(
/
\
w
+
)
?
/
(
tests
?
|
browser
)
/
"
    
]
    
def
__init__
(
self
logger
buffering
=
True
structured
=
True
)
:
        
self
.
logger
=
logger
        
self
.
structured
=
structured
        
self
.
gecko_id
=
"
GECKO
"
        
self
.
is_test_running
=
False
        
self
.
_manifest
=
None
        
self
.
_buffering
=
False
        
self
.
restore_buffering
=
buffering
        
self
.
_buffering_initially_enabled
=
buffering
        
self
.
buffered_messages
=
[
]
        
self
.
_saved_buffers
=
None
        
self
.
_current_test_name
=
None
        
self
.
retry_mode
=
False
    
def
enable_saved_buffers
(
self
)
:
        
self
.
_saved_buffers
=
{
}
    
def
setManifest
(
self
name
)
:
        
self
.
_manifest
=
name
    
def
validate
(
self
obj
)
:
        
"
"
"
Tests
whether
the
given
object
is
a
valid
structured
message
        
(
only
does
a
superficial
validation
)
"
"
"
        
if
not
(
            
isinstance
(
obj
dict
)
            
and
"
action
"
in
obj
            
and
obj
[
"
action
"
]
in
MessageLogger
.
VALID_ACTIONS
        
)
:
            
raise
ValueError
    
def
_fix_subtest_name
(
self
message
)
:
        
"
"
"
Ensure
test_status
messages
have
a
subtest
field
and
convert
it
to
a
string
"
"
"
        
if
message
.
get
(
"
action
"
)
=
=
"
test_status
"
and
"
subtest
"
not
in
message
:
            
message
[
"
subtest
"
]
=
None
        
elif
message
.
get
(
"
subtest
"
)
is
not
None
:
            
message
[
"
subtest
"
]
=
str
(
message
[
"
subtest
"
]
)
    
def
_fix_test_name
(
self
message
)
:
        
"
"
"
Normalize
a
logged
test
path
to
match
the
relative
path
from
the
sourcedir
.
"
"
"
        
if
message
.
get
(
"
test
"
)
is
None
:
            
if
self
.
_current_test_name
is
not
None
:
                
message
[
"
test
"
]
=
self
.
_current_test_name
        
else
:
            
test
=
message
[
"
test
"
]
            
for
pattern
in
MessageLogger
.
TEST_PATH_PREFIXES
:
                
test
=
re
.
sub
(
pattern
"
"
test
)
                
if
test
!
=
message
[
"
test
"
]
:
                    
message
[
"
test
"
]
=
test
                    
break
    
def
_fix_message_format
(
self
message
)
:
        
if
"
message
"
in
message
:
            
if
isinstance
(
message
[
"
message
"
]
bytes
)
:
                
message
[
"
message
"
]
=
message
[
"
message
"
]
.
decode
(
"
utf
-
8
"
"
replace
"
)
            
elif
not
isinstance
(
message
[
"
message
"
]
str
)
:
                
message
[
"
message
"
]
=
str
(
message
[
"
message
"
]
)
    
def
parse_line
(
self
line
)
:
        
"
"
"
Takes
a
given
line
of
input
(
structured
or
not
)
and
        
returns
a
list
of
structured
messages
"
"
"
        
if
isinstance
(
line
bytes
)
:
            
line
=
line
.
rstrip
(
)
.
decode
(
"
UTF
-
8
"
"
replace
"
)
        
else
:
            
line
=
line
.
rstrip
(
)
        
messages
=
[
]
        
for
fragment
in
line
.
split
(
MessageLogger
.
DELIMITER
)
:
            
if
not
fragment
:
                
continue
            
try
:
                
message
=
json
.
loads
(
fragment
)
                
self
.
validate
(
message
)
            
except
ValueError
:
                
if
self
.
structured
:
                    
message
=
dict
(
                        
action
=
"
process_output
"
                        
process
=
self
.
gecko_id
                        
data
=
fragment
                    
)
                
else
:
                    
message
=
dict
(
                        
action
=
"
log
"
                        
level
=
"
info
"
                        
message
=
fragment
                    
)
            
self
.
_fix_subtest_name
(
message
)
            
self
.
_fix_test_name
(
message
)
            
self
.
_fix_message_format
(
message
)
            
message
[
"
group
"
]
=
self
.
_manifest
            
messages
.
append
(
message
)
        
return
messages
    
property
    
def
buffering
(
self
)
:
        
if
not
self
.
_buffering_initially_enabled
:
            
return
False
        
return
self
.
_buffering
    
buffering
.
setter
    
def
buffering
(
self
val
)
:
        
self
.
_buffering
=
val
    
def
process_message
(
self
message
)
:
        
"
"
"
Processes
a
structured
message
.
Takes
into
account
buffering
errors
.
.
.
"
"
"
        
if
message
[
"
action
"
]
=
=
"
buffering_on
"
:
            
if
self
.
is_test_running
:
                
self
.
buffering
=
True
            
return
        
if
message
[
"
action
"
]
=
=
"
buffering_off
"
:
            
self
.
buffering
=
False
            
return
        
if
"
expected
"
in
message
or
(
            
message
[
"
action
"
]
=
=
"
log
"
            
and
message
.
get
(
"
message
"
"
"
)
.
startswith
(
"
TEST
-
UNEXPECTED
"
)
        
)
:
            
self
.
restore_buffering
=
self
.
restore_buffering
or
self
.
buffering
            
self
.
buffering
=
False
            
if
self
.
buffered_messages
:
                
self
.
dump_buffered
(
mark_failures_as_expected
=
self
.
retry_mode
)
            
self
.
dump_saved_buffer
(
message
.
get
(
"
test
"
)
)
            
if
self
.
retry_mode
:
                
self
.
_mark_as_expected
(
message
)
            
self
.
logger
.
log_raw
(
message
)
        
elif
(
            
self
.
buffering
            
and
self
.
structured
            
and
message
[
"
action
"
]
in
self
.
BUFFERED_ACTIONS
        
)
:
            
self
.
buffered_messages
.
append
(
message
)
        
else
:
            
self
.
logger
.
log_raw
(
message
)
        
if
message
[
"
action
"
]
=
=
"
test_end
"
:
            
self
.
is_test_running
=
False
            
if
self
.
_saved_buffers
is
not
None
and
self
.
buffered_messages
:
                
self
.
_saved_buffers
[
self
.
_current_test_name
]
=
self
.
buffered_messages
            
self
.
buffered_messages
=
[
]
            
self
.
_current_test_name
=
None
            
self
.
restore_buffering
=
self
.
restore_buffering
or
self
.
buffering
            
self
.
buffering
=
False
        
if
message
[
"
action
"
]
=
=
"
test_start
"
:
            
self
.
is_test_running
=
True
            
self
.
_current_test_name
=
message
.
get
(
"
test
"
)
            
if
self
.
restore_buffering
:
                
self
.
restore_buffering
=
False
                
self
.
buffering
=
True
    
def
write
(
self
line
)
:
        
messages
=
self
.
parse_line
(
line
)
        
for
message
in
messages
:
            
self
.
process_message
(
message
)
        
return
messages
    
def
flush
(
self
)
:
        
sys
.
stdout
.
flush
(
)
    
def
_mark_as_expected
(
self
message
)
:
        
"
"
"
Transform
a
failure
message
so
it
doesn
'
t
fail
the
job
.
"
"
"
        
if
message
.
get
(
"
action
"
)
=
=
"
test_status
"
and
"
expected
"
in
message
:
            
message
[
"
expected
"
]
=
message
.
get
(
"
status
"
)
            
message
[
"
will_retry
"
]
=
True
        
elif
message
.
get
(
"
action
"
)
=
=
"
log
"
:
            
if
message
.
get
(
"
message
"
"
"
)
.
startswith
(
"
TEST
-
UNEXPECTED
"
)
:
                
message
[
"
message
"
]
=
message
[
"
message
"
]
.
replace
(
                    
"
TEST
-
UNEXPECTED
"
"
TEST
-
KNOWN
"
1
                
)
            
elif
message
.
get
(
"
level
"
)
=
=
"
ERROR
"
:
                
message
[
"
action
"
]
=
"
test_status
"
                
message
[
"
status
"
]
=
"
ERROR
"
                
message
[
"
expected
"
]
=
"
ERROR
"
                
message
[
"
subtest
"
]
=
"
"
                
message
.
pop
(
"
level
"
None
)
    
def
dump_buffered
(
self
messages
=
None
mark_failures_as_expected
=
False
)
:
        
if
messages
is
None
:
            
messages
=
self
.
buffered_messages
            
self
.
buffered_messages
=
[
]
        
last_timestamp
=
None
        
for
buf
in
messages
:
            
timestamp
=
datetime
.
fromtimestamp
(
buf
[
"
time
"
]
/
1000
)
.
strftime
(
"
%
H
:
%
M
:
%
S
"
)
            
if
timestamp
!
=
last_timestamp
:
                
self
.
logger
.
info
(
f
"
Buffered
messages
logged
at
{
timestamp
}
"
)
            
last_timestamp
=
timestamp
            
if
mark_failures_as_expected
:
                
self
.
_mark_as_expected
(
buf
)
            
self
.
logger
.
log_raw
(
buf
)
        
self
.
logger
.
info
(
"
Buffered
messages
finished
"
)
    
def
dump_saved_buffer
(
self
test_name
)
:
        
if
self
.
_saved_buffers
is
None
or
test_name
not
in
self
.
_saved_buffers
:
            
return
        
messages
=
self
.
_saved_buffers
.
pop
(
test_name
)
        
if
not
messages
:
            
return
        
self
.
logger
.
info
(
            
f
"
Dumping
buffered
messages
from
{
test_name
}
"
            
"
that
leaked
a
window
or
docshell
"
        
)
        
self
.
dump_buffered
(
messages
)
    
def
finish
(
self
)
:
        
self
.
dump_buffered
(
)
        
self
.
buffering
=
False
        
self
.
logger
.
suite_end
(
)
def
_port_in_use
(
port
)
:
    
with
socket
.
socket
(
socket
.
AF_INET
socket
.
SOCK_STREAM
)
as
s
:
        
if
not
mozinfo
.
isWin
:
            
s
.
setsockopt
(
socket
.
SOL_SOCKET
socket
.
SO_REUSEADDR
1
)
        
try
:
            
s
.
bind
(
(
"
127
.
0
.
0
.
1
"
port
)
)
            
return
False
        
except
OSError
:
            
return
True
def
_port_diagnostic_hint
(
port
)
:
    
if
sys
.
platform
=
=
"
win32
"
:
        
return
f
"
netstat
-
ano
|
findstr
:
{
port
}
"
    
return
f
"
lsof
-
i
:
{
port
}
"
def
_wait_for_port_available
(
port
timeout
=
30
interval
=
0
.
5
)
:
    
deadline
=
time
.
monotonic
(
)
+
timeout
    
while
_port_in_use
(
port
)
:
        
if
time
.
monotonic
(
)
>
=
deadline
:
            
return
False
        
time
.
sleep
(
interval
)
    
return
True
def
call
(
*
args
*
*
kwargs
)
:
    
"
"
"
wraps
mozprocess
.
run_and_wait
with
process
output
logging
"
"
"
    
log
=
get_proxy_logger
(
"
mochitest
"
)
    
def
on_output
(
proc
line
)
:
        
cmdline
=
subprocess
.
list2cmdline
(
proc
.
args
)
        
log
.
process_output
(
            
process
=
proc
.
pid
            
data
=
line
            
command
=
cmdline
        
)
    
process
=
mozprocess
.
run_and_wait
(
*
args
output_line_handler
=
on_output
*
*
kwargs
)
    
return
process
.
returncode
def
killPid
(
pid
log
)
:
    
if
HAVE_PSUTIL
:
        
if
pid
=
=
os
.
getpid
(
)
:
            
raise
RuntimeError
(
"
Error
:
trying
to
kill
ourselves
not
another
process
"
)
        
try
:
            
parent
=
psutil
.
Process
(
pid
)
            
children
=
parent
.
children
(
recursive
=
True
)
            
children
.
append
(
parent
)
            
for
p
in
children
:
                
p
.
send_signal
(
signal
.
SIGTERM
)
            
gone
alive
=
psutil
.
wait_procs
(
children
timeout
=
30
)
            
for
p
in
gone
:
                
log
.
info
(
f
"
psutil
found
pid
{
p
.
pid
}
dead
"
)
            
for
p
in
alive
:
                
log
.
info
(
f
"
failed
to
kill
pid
{
p
.
pid
}
after
30s
"
)
        
except
Exception
as
e
:
            
log
.
info
(
f
"
Error
:
Failed
to
kill
process
{
pid
}
:
{
str
(
e
)
}
"
)
    
else
:
        
try
:
            
os
.
kill
(
pid
getattr
(
signal
"
SIGKILL
"
signal
.
SIGTERM
)
)
        
except
Exception
as
e
:
            
log
.
info
(
f
"
Failed
to
kill
process
{
pid
}
:
{
str
(
e
)
}
"
)
if
mozinfo
.
isWin
:
    
import
ctypes
.
wintypes
    
def
isPidAlive
(
pid
)
:
        
STILL_ACTIVE
=
259
        
PROCESS_QUERY_LIMITED_INFORMATION
=
0x1000
        
pHandle
=
ctypes
.
windll
.
kernel32
.
OpenProcess
(
            
PROCESS_QUERY_LIMITED_INFORMATION
0
pid
        
)
        
if
not
pHandle
:
            
return
False
        
try
:
            
pExitCode
=
ctypes
.
wintypes
.
DWORD
(
)
            
ctypes
.
windll
.
kernel32
.
GetExitCodeProcess
(
pHandle
ctypes
.
byref
(
pExitCode
)
)
            
if
pExitCode
.
value
!
=
STILL_ACTIVE
:
                
return
False
            
namesize
=
1024
            
pName
=
ctypes
.
create_string_buffer
(
namesize
)
            
namelen
=
ctypes
.
windll
.
psapi
.
GetProcessImageFileNameA
(
                
pHandle
pName
namesize
            
)
            
if
namelen
=
=
0
:
                
return
True
            
return
pName
.
value
.
endswith
(
(
b
"
firefox
.
exe
"
b
"
plugin
-
container
.
exe
"
)
)
        
finally
:
            
ctypes
.
windll
.
kernel32
.
CloseHandle
(
pHandle
)
else
:
    
import
errno
    
def
isPidAlive
(
pid
)
:
        
try
:
            
os
.
kill
(
pid
0
)
            
wpid
wstatus
=
os
.
waitpid
(
pid
os
.
WNOHANG
)
            
return
wpid
=
=
0
        
except
OSError
as
err
:
            
if
err
.
errno
in
(
errno
.
ESRCH
errno
.
ECHILD
errno
.
EPERM
)
:
                
return
False
            
raise
class
MochitestServer
:
    
"
Web
server
used
to
serve
Mochitests
for
closer
fidelity
to
the
real
web
.
"
    
instance_count
=
0
    
def
__init__
(
self
options
logger
)
:
        
if
isinstance
(
options
Namespace
)
:
            
options
=
vars
(
options
)
        
self
.
_log
=
logger
        
self
.
_keep_open
=
bool
(
options
[
"
keep_open
"
]
)
        
self
.
_utilityPath
=
options
[
"
utilityPath
"
]
        
self
.
_xrePath
=
options
[
"
xrePath
"
]
        
self
.
_profileDir
=
options
[
"
profilePath
"
]
        
self
.
webServer
=
options
[
"
webServer
"
]
        
self
.
httpPort
=
options
[
"
httpPort
"
]
        
if
options
.
get
(
"
remoteWebServer
"
)
=
=
"
10
.
0
.
2
.
2
"
:
            
shutdownServer
=
"
127
.
0
.
0
.
1
"
        
else
:
            
shutdownServer
=
self
.
webServer
        
self
.
shutdownURL
=
f
"
http
:
/
/
{
shutdownServer
}
:
{
self
.
httpPort
}
/
server
/
shutdown
"
        
self
.
debugURL
=
f
"
http
:
/
/
{
shutdownServer
}
:
{
self
.
httpPort
}
/
server
/
debug
?
2
"
        
self
.
testPrefix
=
"
undefined
"
        
if
options
.
get
(
"
httpdPath
"
)
:
            
self
.
_httpdPath
=
options
[
"
httpdPath
"
]
        
else
:
            
self
.
_httpdPath
=
SCRIPT_DIR
        
self
.
_httpdPath
=
os
.
path
.
abspath
(
self
.
_httpdPath
)
        
self
.
_trainHop
=
(
            
"
browser
.
newtabpage
.
trainhopAddonDeployment
.
version
=
any
"
            
in
options
.
get
(
"
extraPrefs
"
[
]
)
        
)
        
MochitestServer
.
instance_count
+
=
1
    
def
start
(
self
)
:
        
"
Run
the
Mochitest
server
returning
the
process
ID
of
the
server
.
"
        
env
=
test_environment
(
xrePath
=
self
.
_xrePath
log
=
self
.
_log
)
        
env
[
"
XPCOM_DEBUG_BREAK
"
]
=
"
warn
"
        
if
"
LD_LIBRARY_PATH
"
not
in
env
or
env
[
"
LD_LIBRARY_PATH
"
]
is
None
:
            
env
[
"
LD_LIBRARY_PATH
"
]
=
self
.
_xrePath
        
else
:
            
env
[
"
LD_LIBRARY_PATH
"
]
=
"
:
"
.
join
(
[
self
.
_xrePath
env
[
"
LD_LIBRARY_PATH
"
]
]
)
        
if
self
.
_trainHop
:
            
env
[
"
LD_LIBRARY_PATH
"
]
=
"
:
"
.
join
(
[
                
os
.
path
.
join
(
os
.
path
.
dirname
(
here
)
"
bin
"
)
                
env
[
"
LD_LIBRARY_PATH
"
]
            
]
)
            
env
.
pop
(
"
MOZ_CRASHREPORTER
"
None
)
        
env
[
"
ASAN_OPTIONS
"
]
=
"
quarantine_size
=
1
:
redzone
=
32
:
malloc_context_size
=
5
"
        
env
[
"
TSAN_OPTIONS
"
]
=
"
report_bugs
=
0
"
        
env
[
"
MOZ_DISABLE_SOCKET_PROCESS
"
]
=
"
1
"
        
if
mozinfo
.
isWin
:
            
env
[
"
PATH
"
]
=
env
[
"
PATH
"
]
+
"
;
"
+
str
(
self
.
_xrePath
)
        
profilePath
=
self
.
_profileDir
.
replace
(
"
\
\
"
"
\
\
\
\
"
)
        
httpdPath
=
self
.
_httpdPath
.
replace
(
"
\
\
"
"
\
\
\
\
"
)
        
args
=
[
            
"
-
g
"
            
self
.
_xrePath
            
"
-
e
"
            
f
"
const
_PROFILE_PATH
=
'
{
profilePath
}
'
;
"
            
f
"
const
_SERVER_PORT
=
'
{
self
.
httpPort
}
'
;
"
            
f
"
const
_SERVER_ADDR
=
'
{
self
.
webServer
}
'
;
"
            
f
"
const
_TEST_PREFIX
=
{
self
.
testPrefix
}
;
"
            
f
"
const
_DISPLAY_RESULTS
=
{
str
(
self
.
_keep_open
)
.
lower
(
)
}
;
"
            
f
"
const
_HTTPD_PATH
=
'
{
httpdPath
}
'
;
"
            
"
-
f
"
            
os
.
path
.
join
(
SCRIPT_DIR
"
server
.
js
"
)
        
]
        
xpcshell
=
os
.
path
.
join
(
            
self
.
_utilityPath
"
xpcshell
"
+
mozinfo
.
info
[
"
bin_suffix
"
]
        
)
        
command
=
[
xpcshell
]
+
args
        
if
MOCHITEST_SERVER_LOGGING
and
"
MOZ_UPLOAD_DIR
"
in
os
.
environ
:
            
server_logfile_path
=
os
.
path
.
join
(
                
os
.
environ
[
"
MOZ_UPLOAD_DIR
"
]
                
f
"
mochitest
-
server
-
{
MochitestServer
.
instance_count
}
.
txt
"
            
)
            
self
.
server_logfile
=
open
(
server_logfile_path
"
w
"
)
            
self
.
_process
=
subprocess
.
Popen
(
                
command
                
cwd
=
SCRIPT_DIR
                
env
=
env
                
stdout
=
self
.
server_logfile
                
stderr
=
subprocess
.
STDOUT
            
)
        
else
:
            
self
.
server_logfile
=
None
            
self
.
_process
=
subprocess
.
Popen
(
                
command
                
cwd
=
SCRIPT_DIR
                
env
=
env
            
)
        
self
.
_log
.
info
(
f
"
{
self
.
__class__
.
__name__
}
:
launching
{
command
}
"
)
        
pid
=
self
.
_process
.
pid
        
self
.
_log
.
info
(
f
"
runtests
.
py
|
Server
pid
:
{
pid
}
"
)
        
if
MOCHITEST_SERVER_LOGGING
and
"
MOZ_UPLOAD_DIR
"
in
os
.
environ
:
            
self
.
_log
.
info
(
"
runtests
.
py
enabling
server
debugging
.
.
.
"
)
            
i
=
0
            
while
i
<
5
:
                
try
:
                    
with
closing
(
urlopen
(
self
.
debugURL
)
)
as
c
:
                        
self
.
_log
.
info
(
c
.
read
(
)
.
decode
(
"
utf
-
8
"
)
)
                    
break
                
except
Exception
as
e
:
                    
self
.
_log
.
info
(
f
"
exception
when
enabling
debugging
:
{
str
(
e
)
}
"
)
                    
time
.
sleep
(
1
)
                    
i
+
=
1
    
def
ensureReady
(
self
timeout
)
:
        
assert
timeout
>
=
0
        
aliveFile
=
os
.
path
.
join
(
self
.
_profileDir
"
server_alive
.
txt
"
)
        
i
=
0
        
while
i
<
timeout
:
            
if
os
.
path
.
exists
(
aliveFile
)
:
                
break
            
time
.
sleep
(
0
.
05
)
            
i
+
=
0
.
05
        
else
:
            
self
.
_log
.
error
(
                
"
TEST
-
UNEXPECTED
-
FAIL
|
runtests
.
py
|
Timed
out
while
waiting
for
server
startup
.
"
            
)
            
self
.
stop
(
)
            
sys
.
exit
(
1
)
    
def
stop
(
self
)
:
        
try
:
            
with
closing
(
urlopen
(
self
.
shutdownURL
)
)
as
c
:
                
self
.
_log
.
info
(
c
.
read
(
)
.
decode
(
"
utf
-
8
"
)
)
        
except
Exception
:
            
self
.
_log
.
info
(
f
"
Failed
to
stop
web
server
on
{
self
.
shutdownURL
}
"
)
            
traceback
.
print_exc
(
)
        
finally
:
            
if
self
.
server_logfile
is
not
None
:
                
self
.
server_logfile
.
close
(
)
            
if
self
.
_process
is
not
None
:
                
self
.
_process
.
kill
(
)
                
self
.
_log
.
info
(
"
Web
server
killed
.
"
)
class
WebSocketServer
:
    
"
Class
which
encapsulates
the
mod_pywebsocket
server
"
    
def
__init__
(
self
options
scriptdir
logger
debuggerInfo
=
None
)
:
        
self
.
port
=
options
.
webSocketPort
        
self
.
debuggerInfo
=
debuggerInfo
        
self
.
_log
=
logger
        
self
.
_scriptdir
=
scriptdir
    
def
start
(
self
)
:
        
scriptPath
=
"
pywebsocket_wrapper
.
py
"
        
script
=
os
.
path
.
join
(
self
.
_scriptdir
scriptPath
)
        
cmd
=
[
sys
.
executable
script
]
        
if
self
.
debuggerInfo
and
self
.
debuggerInfo
.
interactive
:
            
cmd
+
=
[
"
-
-
interactive
"
]
        
cmd
+
=
[
            
"
-
H
"
            
"
0
.
0
.
0
.
0
"
            
"
-
p
"
            
str
(
self
.
port
)
            
"
-
w
"
            
self
.
_scriptdir
            
"
-
l
"
            
os
.
path
.
join
(
self
.
_scriptdir
"
websock
.
log
"
)
            
"
-
-
log
-
level
=
debug
"
            
"
-
-
allow
-
handlers
-
outside
-
root
-
dir
"
        
]
        
env
=
dict
(
os
.
environ
)
        
env
[
"
PYTHONPATH
"
]
=
os
.
pathsep
.
join
(
sys
.
path
)
        
self
.
_process
=
subprocess
.
Popen
(
            
cmd
cwd
=
SCRIPT_DIR
env
=
env
stderr
=
subprocess
.
DEVNULL
        
)
        
pid
=
self
.
_process
.
pid
        
self
.
_log
.
info
(
f
"
runtests
.
py
|
Websocket
server
pid
:
{
pid
}
"
)
    
def
stop
(
self
)
:
        
if
self
.
_process
is
not
None
:
            
self
.
_process
.
kill
(
)
class
SSLTunnel
:
    
def
__init__
(
self
options
logger
)
:
        
self
.
log
=
logger
        
self
.
process
=
None
        
self
.
utilityPath
=
options
.
utilityPath
        
self
.
xrePath
=
options
.
xrePath
        
self
.
certPath
=
options
.
certPath
        
self
.
sslPort
=
options
.
sslPort
        
self
.
httpPort
=
options
.
httpPort
        
self
.
webServer
=
options
.
webServer
        
self
.
webSocketPort
=
options
.
webSocketPort
        
self
.
customCertRE
=
re
.
compile
(
"
^
cert
=
(
?
P
<
nickname
>
[
0
-
9a
-
zA
-
Z_
-
]
+
)
"
)
        
self
.
clientAuthRE
=
re
.
compile
(
"
^
clientauth
=
(
?
P
<
clientauth
>
[
a
-
z
]
+
)
"
)
        
self
.
redirRE
=
re
.
compile
(
"
^
redir
=
(
?
P
<
redirhost
>
[
0
-
9a
-
zA
-
Z_
.
]
+
)
"
)
    
def
writeLocation
(
self
config
loc
)
:
        
for
option
in
loc
.
options
:
            
match
=
self
.
customCertRE
.
match
(
option
)
            
if
match
:
                
customcert
=
match
.
group
(
"
nickname
"
)
                
config
.
write
(
                    
f
"
listen
:
{
loc
.
host
}
:
{
loc
.
port
}
:
{
self
.
sslPort
}
:
{
customcert
}
\
n
"
                
)
            
match
=
self
.
clientAuthRE
.
match
(
option
)
            
if
match
:
                
clientauth
=
match
.
group
(
"
clientauth
"
)
                
config
.
write
(
                    
f
"
clientauth
:
{
loc
.
host
}
:
{
loc
.
port
}
:
{
self
.
sslPort
}
:
{
clientauth
}
\
n
"
                
)
            
match
=
self
.
redirRE
.
match
(
option
)
            
if
match
:
                
redirhost
=
match
.
group
(
"
redirhost
"
)
                
config
.
write
(
                    
f
"
redirhost
:
{
loc
.
host
}
:
{
loc
.
port
}
:
{
self
.
sslPort
}
:
{
redirhost
}
\
n
"
                
)
            
if
option
in
(
                
"
tls1
"
                
"
tls1_1
"
                
"
tls1_2
"
                
"
tls1_3
"
                
"
ssl3
"
                
"
3des
"
                
"
failHandshake
"
            
)
:
                
config
.
write
(
f
"
{
option
}
:
{
loc
.
host
}
:
{
loc
.
port
}
:
{
self
.
sslPort
}
\
n
"
)
    
def
buildConfig
(
self
locations
public
=
None
)
:
        
"
"
"
Create
the
ssltunnel
configuration
file
"
"
"
        
configFd
self
.
configFile
=
tempfile
.
mkstemp
(
prefix
=
"
ssltunnel
"
suffix
=
"
.
cfg
"
)
        
with
os
.
fdopen
(
configFd
"
w
"
)
as
config
:
            
config
.
write
(
"
httpproxy
:
1
\
n
"
)
            
config
.
write
(
f
"
certdbdir
:
{
self
.
certPath
}
\
n
"
)
            
config
.
write
(
f
"
forward
:
127
.
0
.
0
.
1
:
{
self
.
httpPort
}
\
n
"
)
            
wsserver
=
self
.
webServer
            
if
self
.
webServer
=
=
"
10
.
0
.
2
.
2
"
:
                
wsserver
=
"
127
.
0
.
0
.
1
"
            
config
.
write
(
f
"
websocketserver
:
{
wsserver
}
:
{
self
.
webSocketPort
}
\
n
"
)
            
listen_address
=
"
*
"
if
public
else
"
127
.
0
.
0
.
1
"
            
config
.
write
(
f
"
listen
:
{
listen_address
}
:
{
self
.
sslPort
}
:
pgoserver
\
n
"
)
            
for
loc
in
locations
:
                
if
loc
.
scheme
=
=
"
https
"
and
"
nocert
"
not
in
loc
.
options
:
                    
self
.
writeLocation
(
config
loc
)
    
def
start
(
self
)
:
        
"
"
"
Starts
the
SSL
Tunnel
"
"
"
        
ssltunnel
=
os
.
path
.
join
(
self
.
utilityPath
"
ssltunnel
"
)
        
if
os
.
name
=
=
"
nt
"
:
            
ssltunnel
+
=
"
.
exe
"
        
if
not
os
.
path
.
exists
(
ssltunnel
)
:
            
self
.
log
.
error
(
                
f
"
INFO
|
runtests
.
py
|
expected
to
find
ssltunnel
at
{
ssltunnel
}
"
            
)
            
sys
.
exit
(
1
)
        
env
=
test_environment
(
xrePath
=
self
.
xrePath
log
=
self
.
log
)
        
env
[
"
LD_LIBRARY_PATH
"
]
=
self
.
xrePath
        
self
.
process
=
subprocess
.
Popen
(
[
ssltunnel
self
.
configFile
]
env
=
env
)
        
self
.
log
.
info
(
f
"
runtests
.
py
|
SSL
tunnel
pid
:
{
self
.
process
.
pid
}
"
)
    
def
stop
(
self
)
:
        
"
"
"
Stops
the
SSL
Tunnel
and
cleans
up
"
"
"
        
if
self
.
process
is
not
None
:
            
self
.
process
.
kill
(
)
        
if
os
.
path
.
exists
(
self
.
configFile
)
:
            
os
.
remove
(
self
.
configFile
)
def
checkAndConfigureV4l2loopback
(
device
)
:
    
"
"
"
    
Determine
if
a
given
device
path
is
a
v4l2loopback
device
and
if
so
    
toggle
a
few
settings
on
it
via
fcntl
.
Very
linux
-
specific
.
    
Returns
(
status
device
name
)
where
status
is
a
boolean
.
    
"
"
"
    
if
not
mozinfo
.
isLinux
:
        
return
False
"
"
    
libc
=
ctypes
.
cdll
.
LoadLibrary
(
find_library
(
"
c
"
)
)
    
O_RDWR
=
2
    
class
v4l2_capability
(
ctypes
.
Structure
)
:
        
_fields_
=
[
            
(
"
driver
"
ctypes
.
c_char
*
16
)
            
(
"
card
"
ctypes
.
c_char
*
32
)
            
(
"
bus_info
"
ctypes
.
c_char
*
32
)
            
(
"
version
"
ctypes
.
c_uint32
)
            
(
"
capabilities
"
ctypes
.
c_uint32
)
            
(
"
device_caps
"
ctypes
.
c_uint32
)
            
(
"
reserved
"
ctypes
.
c_uint32
*
3
)
        
]
    
VIDIOC_QUERYCAP
=
0x80685600
    
fd
=
libc
.
open
(
device
.
encode
(
"
ascii
"
)
O_RDWR
)
    
if
fd
<
0
:
        
return
False
"
"
    
vcap
=
v4l2_capability
(
)
    
if
libc
.
ioctl
(
fd
VIDIOC_QUERYCAP
ctypes
.
byref
(
vcap
)
)
!
=
0
:
        
return
False
"
"
    
if
vcap
.
driver
.
decode
(
"
utf
-
8
"
)
!
=
"
v4l2
loopback
"
:
        
return
False
"
"
    
class
v4l2_control
(
ctypes
.
Structure
)
:
        
_fields_
=
[
(
"
id
"
ctypes
.
c_uint32
)
(
"
value
"
ctypes
.
c_int32
)
]
    
KEEP_FORMAT
=
0x0098F900
    
SUSTAIN_FRAMERATE
=
0x0098F901
    
VIDIOC_S_CTRL
=
0xC008561C
    
control
=
v4l2_control
(
)
    
control
.
id
=
KEEP_FORMAT
    
control
.
value
=
1
    
libc
.
ioctl
(
fd
VIDIOC_S_CTRL
ctypes
.
byref
(
control
)
)
    
control
.
id
=
SUSTAIN_FRAMERATE
    
control
.
value
=
1
    
libc
.
ioctl
(
fd
VIDIOC_S_CTRL
ctypes
.
byref
(
control
)
)
    
libc
.
close
(
fd
)
    
return
True
vcap
.
card
.
decode
(
"
utf
-
8
"
)
def
findTestMediaDevices
(
log
)
:
    
"
"
"
    
Find
the
test
media
devices
configured
on
this
system
and
return
a
dict
    
containing
information
about
them
.
The
dict
will
have
keys
for
'
audio
'
    
and
'
video
'
each
containing
the
name
of
the
media
device
to
use
.
    
If
audio
and
video
devices
could
not
be
found
return
None
.
    
This
method
is
only
currently
implemented
for
Linux
.
    
"
"
"
    
if
not
mozinfo
.
isLinux
:
        
return
None
    
info
=
{
}
    
name
=
None
    
device
=
None
    
for
dev
in
sorted
(
glob
.
glob
(
"
/
dev
/
video
*
"
)
)
:
        
result
name_
=
checkAndConfigureV4l2loopback
(
dev
)
        
if
result
:
            
name
=
name_
            
device
=
dev
            
break
    
if
not
(
name
and
device
)
:
        
log
.
error
(
"
Couldn
'
t
find
a
v4l2loopback
video
device
"
)
        
return
None
    
gst01
=
which
(
"
gst
-
launch
-
0
.
1
"
)
    
gst010
=
which
(
"
gst
-
launch
-
0
.
10
"
)
    
gst10
=
which
(
"
gst
-
launch
-
1
.
0
"
)
    
if
gst01
:
        
gst
=
gst01
    
if
gst010
:
        
gst
=
gst010
    
else
:
        
gst
=
gst10
    
process
=
subprocess
.
Popen
(
[
        
gst
        
"
-
-
no
-
fault
"
        
"
videotestsrc
"
        
"
pattern
=
green
"
        
"
num
-
buffers
=
1
"
        
"
!
"
        
"
imagefreeze
"
        
"
!
"
        
"
v4l2sink
"
        
f
"
device
=
{
device
}
"
    
]
)
    
info
[
"
video
"
]
=
{
"
name
"
:
name
"
process
"
:
process
}
    
info
[
"
speaker
"
]
=
{
"
name
"
:
"
44100Hz
Null
Output
"
}
    
info
[
"
audio
"
]
=
{
"
name
"
:
"
Monitor
of
{
}
"
.
format
(
info
[
"
speaker
"
]
[
"
name
"
]
)
}
    
return
info
def
create_zip
(
path
)
:
    
"
"
"
    
Takes
a
path
on
disk
and
creates
a
zipfile
with
its
contents
.
Returns
a
    
path
to
the
location
of
the
temporary
zip
file
.
    
"
"
"
    
with
tempfile
.
NamedTemporaryFile
(
)
as
f
:
        
return
shutil
.
make_archive
(
f
.
name
"
zip
"
path
)
def
update_mozinfo
(
)
:
    
"
"
"
walk
up
directories
to
find
mozinfo
.
json
update
the
info
"
"
"
    
path
=
SCRIPT_DIR
    
dirs
=
set
(
)
    
while
path
!
=
os
.
path
.
expanduser
(
"
~
"
)
:
        
if
path
in
dirs
:
            
break
        
dirs
.
add
(
path
)
        
path
=
os
.
path
.
split
(
path
)
[
0
]
    
mozinfo
.
find_and_update_from_json
(
*
dirs
)
class
MochitestDesktop
:
    
"
"
"
    
Mochitest
class
for
desktop
firefox
.
    
"
"
"
    
oldcwd
=
os
.
getcwd
(
)
    
TEST_PATH
=
"
tests
"
    
CHROME_PATH
=
"
redirect
.
html
"
    
certdbNew
=
False
    
sslTunnel
=
None
    
DEFAULT_TIMEOUT
=
60
.
0
    
mediaDevices
=
None
    
mozinfo_variables_shown
=
False
    
deferChaosMode
=
True
    
patternFiles
=
{
}
    
test_name
=
"
automation
.
py
"
    
lastTestSeen
=
None
    
lastTestFinished
=
False
    
def
__init__
(
self
flavor
logger_options
staged_addons
=
None
quiet
=
False
)
:
        
update_mozinfo
(
)
        
self
.
flavor
=
flavor
        
self
.
staged_addons
=
staged_addons
        
self
.
server
=
None
        
self
.
wsserver
=
None
        
self
.
websocketProcessBridge
=
None
        
self
.
parakeetModelServer
=
None
        
self
.
sslTunnel
=
None
        
self
.
manifest
=
None
        
self
.
tests_by_manifest
=
defaultdict
(
list
)
        
self
.
args_by_manifest
=
defaultdict
(
set
)
        
self
.
prefs_by_manifest
=
defaultdict
(
set
)
        
self
.
env_vars_by_manifest
=
defaultdict
(
set
)
        
self
.
tests_dirs_by_manifest
=
defaultdict
(
set
)
        
self
.
profile_path_by_manifest
=
defaultdict
(
set
)
        
self
.
_active_tests
=
None
        
self
.
currentTests
=
None
        
self
.
_locations
=
None
        
self
.
browserEnv
=
None
        
self
.
marionette
=
None
        
self
.
start_script
=
None
        
self
.
mozLogs
=
None
        
self
.
start_script_kwargs
=
{
}
        
self
.
extraArgs
=
[
]
        
self
.
extraPrefs
=
{
}
        
self
.
extraEnv
=
{
}
        
self
.
extraTestsDirs
=
[
]
        
self
.
conditioned_profile_dir
=
None
        
self
.
perfherder_data
=
[
]
        
if
logger_options
.
get
(
"
log
"
)
:
            
self
.
log
=
logger_options
[
"
log
"
]
        
else
:
            
self
.
log
=
commandline
.
setup_logging
(
                
"
mochitest
"
logger_options
{
"
raw
"
:
sys
.
stdout
}
            
)
        
self
.
message_logger
=
MessageLogger
(
            
logger
=
self
.
log
buffering
=
quiet
structured
=
True
        
)
        
self
.
SERVER_STARTUP_TIMEOUT
=
180
if
mozinfo
.
info
.
get
(
"
debug
"
)
else
90
        
self
.
browserProcessId
=
None
        
self
.
haveDumpedScreen
=
False
        
self
.
appPid
=
None
        
self
.
countpass
=
0
        
self
.
countfail
=
0
        
self
.
counttodo
=
0
        
self
.
countretry
=
0
        
self
.
failedTests
=
set
(
)
        
self
.
tests_started
=
set
(
)
        
self
.
expectedError
=
{
}
        
self
.
result
=
{
}
        
self
.
start_script
=
os
.
path
.
join
(
here
"
start_desktop
.
js
"
)
        
self
.
profiler_tempdir
=
None
    
def
environment
(
self
*
*
kwargs
)
:
        
kwargs
[
"
log
"
]
=
self
.
log
        
return
test_environment
(
*
*
kwargs
)
    
def
getFullPath
(
self
path
)
:
        
"
Get
an
absolute
path
relative
to
self
.
oldcwd
.
"
        
return
os
.
path
.
normpath
(
os
.
path
.
join
(
self
.
oldcwd
os
.
path
.
expanduser
(
path
)
)
)
    
def
getLogFilePath
(
self
logFile
)
:
        
"
"
"
return
the
log
file
path
relative
to
the
device
we
are
testing
on
in
most
cases
        
it
will
be
the
full
path
on
the
local
system
        
"
"
"
        
return
self
.
getFullPath
(
logFile
)
    
property
    
def
locations
(
self
)
:
        
if
self
.
_locations
is
not
None
:
            
return
self
.
_locations
        
locations_file
=
os
.
path
.
join
(
SCRIPT_DIR
"
server
-
locations
.
txt
"
)
        
self
.
_locations
=
ServerLocations
(
locations_file
)
        
return
self
.
_locations
    
def
buildURLOptions
(
self
options
env
)
:
        
"
"
"
Add
test
control
options
from
the
command
line
to
the
url
        
URL
parameters
to
test
URL
:
        
autorun
-
-
kick
off
tests
automatically
        
closeWhenDone
-
-
closes
the
browser
after
the
tests
        
hideResultsTable
-
-
hides
the
table
of
individual
test
results
        
logFile
-
-
logs
test
run
to
an
absolute
path
        
startAt
-
-
name
of
test
to
start
at
        
endAt
-
-
name
of
test
to
end
at
        
timeout
-
-
per
-
test
timeout
in
seconds
        
repeat
-
-
How
many
times
to
repeat
the
test
ie
:
repeat
=
1
will
run
the
test
twice
.
        
"
"
"
        
self
.
urlOpts
=
[
]
        
if
not
hasattr
(
options
"
logFile
"
)
:
            
options
.
logFile
=
"
"
        
if
not
hasattr
(
options
"
fileLevel
"
)
:
            
options
.
fileLevel
=
"
INFO
"
        
if
options
.
logFile
:
            
options
.
logFile
=
self
.
getLogFilePath
(
options
.
logFile
)
        
if
options
.
flavor
in
(
"
a11y
"
"
browser
"
"
chrome
"
)
:
            
self
.
makeTestConfig
(
options
)
        
else
:
            
if
options
.
autorun
:
                
self
.
urlOpts
.
append
(
"
autorun
=
1
"
)
            
if
options
.
timeout
:
                
self
.
urlOpts
.
append
(
f
"
timeout
=
{
options
.
timeout
}
"
)
            
if
options
.
maxTimeouts
:
                
self
.
urlOpts
.
append
(
f
"
maxTimeouts
=
{
options
.
maxTimeouts
}
"
)
            
if
not
options
.
keep_open
:
                
self
.
urlOpts
.
append
(
"
closeWhenDone
=
1
"
)
            
if
options
.
logFile
:
                
self
.
urlOpts
.
append
(
"
logFile
=
"
+
encodeURIComponent
(
options
.
logFile
)
)
                
self
.
urlOpts
.
append
(
                    
"
fileLevel
=
"
+
encodeURIComponent
(
options
.
fileLevel
)
                
)
            
if
options
.
consoleLevel
:
                
self
.
urlOpts
.
append
(
                    
"
consoleLevel
=
"
+
encodeURIComponent
(
options
.
consoleLevel
)
                
)
            
if
options
.
startAt
:
                
self
.
urlOpts
.
append
(
f
"
startAt
=
{
options
.
startAt
}
"
)
            
if
options
.
endAt
:
                
self
.
urlOpts
.
append
(
f
"
endAt
=
{
options
.
endAt
}
"
)
            
if
options
.
shuffle
:
                
self
.
urlOpts
.
append
(
"
shuffle
=
1
"
)
            
if
"
MOZ_HIDE_RESULTS_TABLE
"
in
env
and
env
[
"
MOZ_HIDE_RESULTS_TABLE
"
]
=
=
"
1
"
:
                
self
.
urlOpts
.
append
(
"
hideResultsTable
=
1
"
)
            
if
options
.
runUntilFailure
:
                
self
.
urlOpts
.
append
(
"
runUntilFailure
=
1
"
)
            
if
options
.
repeat
:
                
self
.
urlOpts
.
append
(
f
"
repeat
=
{
options
.
repeat
}
"
)
            
if
len
(
options
.
test_paths
)
=
=
1
and
os
.
path
.
isfile
(
                
os
.
path
.
join
(
                    
self
.
oldcwd
                    
os
.
path
.
dirname
(
__file__
)
                    
self
.
TEST_PATH
                    
options
.
test_paths
[
0
]
                
)
            
)
:
                
testname
=
"
/
"
.
join
(
[
self
.
TEST_PATH
options
.
test_paths
[
0
]
]
)
                
self
.
urlOpts
.
append
(
f
"
testname
=
{
testname
}
"
)
            
if
options
.
manifestFile
:
                
self
.
urlOpts
.
append
(
f
"
manifestFile
=
{
options
.
manifestFile
}
"
)
            
if
options
.
failureFile
:
                
self
.
urlOpts
.
append
(
                    
f
"
failureFile
=
{
self
.
getFullPath
(
options
.
failureFile
)
}
"
                
)
            
if
options
.
runSlower
:
                
self
.
urlOpts
.
append
(
"
runSlower
=
true
"
)
            
if
options
.
debugOnFailure
:
                
self
.
urlOpts
.
append
(
"
debugOnFailure
=
true
"
)
            
if
options
.
dumpOutputDirectory
:
                
self
.
urlOpts
.
append
(
                    
f
"
dumpOutputDirectory
=
{
encodeURIComponent
(
options
.
dumpOutputDirectory
)
}
"
                
)
            
if
options
.
dumpAboutMemoryAfterTest
:
                
self
.
urlOpts
.
append
(
"
dumpAboutMemoryAfterTest
=
true
"
)
            
if
options
.
dumpDMDAfterTest
:
                
self
.
urlOpts
.
append
(
"
dumpDMDAfterTest
=
true
"
)
            
if
options
.
debugger
or
options
.
jsdebugger
:
                
self
.
urlOpts
.
append
(
"
interactiveDebugger
=
true
"
)
            
if
options
.
cleanupCrashes
:
                
self
.
urlOpts
.
append
(
"
cleanupCrashes
=
true
"
)
            
if
"
MOZ_XORIGIN_MOCHITEST
"
in
env
and
env
[
"
MOZ_XORIGIN_MOCHITEST
"
]
=
=
"
1
"
:
                
options
.
xOriginTests
=
True
            
if
options
.
xOriginTests
:
                
self
.
urlOpts
.
append
(
"
xOriginTests
=
true
"
)
            
if
options
.
comparePrefs
:
                
self
.
urlOpts
.
append
(
"
comparePrefs
=
true
"
)
            
self
.
urlOpts
.
append
(
"
ignorePrefsFile
=
ignorePrefs
.
json
"
)
    
def
normflavor
(
self
flavor
)
:
        
"
"
"
        
In
some
places
the
string
'
browser
-
chrome
'
is
expected
instead
of
        
'
browser
'
and
'
mochitest
'
instead
of
'
plain
'
.
Normalize
the
flavor
        
strings
for
those
instances
.
        
"
"
"
        
if
flavor
=
=
"
browser
"
:
            
return
"
browser
-
chrome
"
        
elif
flavor
=
=
"
plain
"
:
            
return
"
mochitest
"
        
return
flavor
    
def
isTest
(
self
options
filename
)
:
        
allow_js_css
=
False
        
if
options
.
flavor
=
=
"
browser
"
:
            
allow_js_css
=
True
            
testPattern
=
re
.
compile
(
r
"
browser_
.
+
\
.
js
"
)
        
elif
options
.
flavor
in
(
"
a11y
"
"
chrome
"
)
:
            
testPattern
=
re
.
compile
(
r
"
(
browser
|
test
)
_
.
+
\
.
(
xul
|
html
|
js
|
xhtml
)
"
)
        
else
:
            
testPattern
=
re
.
compile
(
r
"
test_
"
)
        
if
not
allow_js_css
and
(
"
.
js
"
in
filename
or
"
.
css
"
in
filename
)
:
            
return
False
        
pathPieces
=
filename
.
split
(
"
/
"
)
        
return
testPattern
.
match
(
pathPieces
[
-
1
]
)
and
not
re
.
search
(
            
r
"
\
^
headers
\
^
"
filename
        
)
    
def
setTestRoot
(
self
options
)
:
        
if
options
.
flavor
!
=
"
plain
"
:
            
self
.
testRoot
=
options
.
flavor
        
else
:
            
self
.
testRoot
=
self
.
TEST_PATH
        
self
.
testRootAbs
=
os
.
path
.
join
(
SCRIPT_DIR
self
.
testRoot
)
    
def
buildTestURL
(
self
options
scheme
=
"
http
"
)
:
        
if
scheme
=
=
"
https
"
:
            
testHost
=
"
https
:
/
/
example
.
com
:
443
"
        
elif
options
.
xOriginTests
:
            
testHost
=
"
http
:
/
/
mochi
.
xorigin
-
test
:
8888
"
        
else
:
            
testHost
=
"
http
:
/
/
mochi
.
test
:
8888
"
        
testURL
=
"
/
"
.
join
(
[
testHost
self
.
TEST_PATH
]
)
        
if
len
(
options
.
test_paths
)
=
=
1
:
            
if
os
.
path
.
isfile
(
                
os
.
path
.
join
(
                    
self
.
oldcwd
                    
os
.
path
.
dirname
(
__file__
)
                    
self
.
TEST_PATH
                    
options
.
test_paths
[
0
]
                
)
            
)
:
                
testURL
=
"
/
"
.
join
(
[
testURL
os
.
path
.
dirname
(
options
.
test_paths
[
0
]
)
]
)
            
else
:
                
testURL
=
"
/
"
.
join
(
[
testURL
options
.
test_paths
[
0
]
]
)
        
if
options
.
flavor
in
(
"
a11y
"
"
chrome
"
)
:
            
testURL
=
"
/
"
.
join
(
[
testHost
self
.
CHROME_PATH
]
)
        
elif
options
.
flavor
=
=
"
browser
"
:
            
testURL
=
"
about
:
blank
"
        
return
testURL
    
def
parseAndCreateTestsDirs
(
self
m
)
:
        
testsDirs
=
list
(
self
.
tests_dirs_by_manifest
[
m
]
)
[
0
]
        
self
.
extraTestsDirs
=
[
]
        
if
testsDirs
:
            
self
.
extraTestsDirs
=
testsDirs
.
strip
(
)
.
split
(
)
            
self
.
log
.
info
(
                
"
The
following
extra
test
directories
will
be
created
:
\
n
{
}
"
.
format
(
                    
"
\
n
"
.
join
(
self
.
extraTestsDirs
)
                
)
            
)
            
self
.
createExtraTestsDirs
(
self
.
extraTestsDirs
m
)
    
def
createExtraTestsDirs
(
self
extraTestsDirs
=
None
manifest
=
None
)
:
        
"
"
"
Take
a
list
of
directories
that
might
be
needed
to
exist
by
the
test
        
prior
to
even
the
main
process
be
executed
and
:
         
-
verify
it
does
not
already
exists
         
-
create
it
if
it
does
        
Removal
of
those
directories
is
handled
in
cleanup
(
)
        
"
"
"
        
if
type
(
extraTestsDirs
)
is
not
list
:
            
return
        
for
d
in
extraTestsDirs
:
            
if
os
.
path
.
exists
(
d
)
:
                
raise
FileExistsError
(
                    
f
"
Directory
'
{
d
}
'
already
exists
.
This
is
a
member
of
"
                    
f
"
test
-
directories
in
manifest
{
manifest
}
.
"
                
)
        
created
=
[
]
        
for
d
in
extraTestsDirs
:
            
os
.
makedirs
(
d
)
            
created
+
=
[
d
]
        
if
created
!
=
extraTestsDirs
:
            
raise
OSError
(
                
f
"
Not
all
directories
were
created
:
extraTestsDirs
=
{
extraTestsDirs
}
-
-
created
=
{
created
}
"
            
)
    
def
getTestsByScheme
(
        
self
options
testsToFilter
=
None
disabled
=
True
manifestToFilter
=
None
    
)
:
        
"
"
"
Build
the
url
path
to
the
specific
test
harness
and
test
file
or
directory
        
Build
a
manifest
of
tests
to
run
and
write
out
a
json
file
for
the
harness
to
read
        
testsToFilter
option
is
used
to
filter
/
keep
the
tests
provided
in
the
list
        
disabled
-
-
This
allows
to
add
all
disabled
tests
on
the
build
side
                    
and
then
on
the
run
side
to
only
run
the
enabled
ones
        
"
"
"
        
tests
=
self
.
getActiveTests
(
options
disabled
)
        
paths
=
[
]
        
for
test
in
tests
:
            
if
testsToFilter
and
(
test
[
"
path
"
]
not
in
testsToFilter
)
:
                
continue
            
if
manifestToFilter
and
(
test
[
"
manifest
"
]
not
in
manifestToFilter
)
:
                
continue
            
paths
.
append
(
test
)
        
for
scheme
grouped_tests
in
self
.
groupTestsByScheme
(
paths
)
.
items
(
)
:
            
with
open
(
                
os
.
path
.
join
(
SCRIPT_DIR
options
.
testRunManifestFile
)
"
w
"
            
)
as
manifestFile
:
                
manifestFile
.
write
(
json
.
dumps
(
{
"
tests
"
:
grouped_tests
}
)
)
            
options
.
manifestFile
=
options
.
testRunManifestFile
            
yield
(
scheme
grouped_tests
)
    
def
startWebSocketServer
(
self
options
debuggerInfo
)
:
        
"
"
"
Launch
the
websocket
server
"
"
"
        
self
.
wsserver
=
WebSocketServer
(
options
SCRIPT_DIR
self
.
log
debuggerInfo
)
        
self
.
wsserver
.
start
(
)
    
def
startWebServer
(
self
options
)
:
        
"
"
"
Create
the
webserver
and
start
it
up
"
"
"
        
self
.
server
=
MochitestServer
(
options
self
.
log
)
        
self
.
server
.
start
(
)
        
if
options
.
pidFile
!
=
"
"
:
            
with
open
(
options
.
pidFile
+
"
.
xpcshell
.
pid
"
"
w
"
)
as
f
:
                
f
.
write
(
str
(
self
.
server
.
_process
.
pid
)
)
    
def
startWebsocketProcessBridge
(
self
options
)
:
        
"
"
"
Create
a
websocket
server
that
can
launch
various
processes
that
        
JS
needs
(
eg
;
ICE
server
for
webrtc
testing
)
        
"
"
"
        
port
=
int
(
options
.
websocket_process_bridge_port
)
        
if
_port_in_use
(
port
)
:
            
new_port
=
self
.
findFreePort
(
socket
.
SOCK_STREAM
)
            
self
.
log
.
info
(
                
f
"
websocket
/
process
bridge
port
{
port
}
already
in
use
"
                
f
"
falling
back
to
port
{
new_port
}
"
            
)
            
port
=
new_port
            
options
.
websocket_process_bridge_port
=
str
(
port
)
        
self
.
profile
.
set_preferences
(
{
"
mochitest
.
websocketProcessBridgePort
"
:
port
}
)
        
command
=
[
            
sys
.
executable
            
os
.
path
.
join
(
"
websocketprocessbridge
"
"
websocketprocessbridge
.
py
"
)
            
"
-
-
port
"
            
options
.
websocket_process_bridge_port
        
]
        
self
.
websocketProcessBridge
=
subprocess
.
Popen
(
command
cwd
=
SCRIPT_DIR
)
        
self
.
log
.
info
(
            
f
"
runtests
.
py
|
websocket
/
process
bridge
pid
:
{
self
.
websocketProcessBridge
.
pid
}
"
        
)
        
for
i
in
range
(
1
100
)
:
            
if
self
.
websocketProcessBridge
.
poll
(
)
is
not
None
:
                
self
.
log
.
error
(
                    
"
runtests
.
py
|
websocket
/
process
bridge
failed
"
                    
"
to
launch
.
Are
all
the
dependencies
installed
?
"
                
)
                
return
            
try
:
                
sock
=
socket
.
create_connection
(
(
"
127
.
0
.
0
.
1
"
port
)
)
                
sock
.
close
(
)
                
break
            
except
Exception
:
                
time
.
sleep
(
0
.
1
)
        
else
:
            
self
.
log
.
error
(
                
"
runtests
.
py
|
Timed
out
while
waiting
for
"
                
"
websocket
/
process
bridge
startup
.
"
            
)
    
def
needsWebsocketProcessBridge
(
self
options
)
:
        
"
"
"
        
Returns
a
bool
indicating
if
the
current
test
configuration
needs
        
to
start
the
websocket
process
bridge
or
not
.
The
boils
down
to
if
        
WebRTC
tests
that
need
the
bridge
are
present
.
        
"
"
"
        
tests
=
self
.
getActiveTests
(
options
)
        
is_webrtc_tag_present
=
False
        
for
test
in
tests
:
            
if
"
webrtc
"
in
test
.
get
(
"
tags
"
"
"
)
:
                
is_webrtc_tag_present
=
True
                
break
        
return
is_webrtc_tag_present
and
options
.
subsuite
in
[
"
media
"
]
    
def
startParakeetModelServer
(
self
options
)
:
        
"
"
"
Start
the
local
model
-
hub
server
for
the
speech
-
recognition
        
(
parakeet
)
tests
.
It
serves
the
GGUF
models
fetched
into
MOZ_FETCHES_DIR
        
(
and
the
audio
/
transcript
from
the
source
tree
)
so
the
tests
never
hit
        
the
network
;
the
test
points
browser
.
ml
.
modelHubRootUrl
at
it
.
        
"
"
"
        
port
=
8766
        
env
=
dict
(
os
.
environ
)
        
env
[
"
PARAKEET_MODEL_SERVER_PORT
"
]
=
str
(
port
)
        
command
=
[
sys
.
executable
"
serve_model
.
py
"
]
        
self
.
parakeetModelServer
=
subprocess
.
Popen
(
command
cwd
=
SCRIPT_DIR
env
=
env
)
        
self
.
log
.
info
(
            
f
"
runtests
.
py
|
parakeet
model
server
pid
:
{
self
.
parakeetModelServer
.
pid
}
"
        
)
        
for
i
in
range
(
1
100
)
:
            
if
self
.
parakeetModelServer
.
poll
(
)
is
not
None
:
                
self
.
log
.
error
(
"
runtests
.
py
|
parakeet
model
server
failed
to
launch
.
"
)
                
return
            
try
:
                
with
urlopen
(
f
"
http
:
/
/
127
.
0
.
0
.
1
:
{
port
}
/
"
timeout
=
1
)
as
resp
:
                    
if
resp
.
headers
.
get
(
"
X
-
Parakeet
-
Model
-
Server
"
)
=
=
"
1
"
:
                        
break
                
self
.
log
.
error
(
                    
f
"
runtests
.
py
|
port
{
port
}
is
already
in
use
by
a
"
                    
"
process
that
isn
'
t
the
parakeet
model
server
;
kill
it
"
                    
"
and
re
-
run
.
"
                
)
                
return
            
except
Exception
:
                
time
.
sleep
(
0
.
1
)
        
else
:
            
self
.
log
.
error
(
                
"
runtests
.
py
|
Timed
out
while
waiting
for
parakeet
model
"
                
"
server
startup
.
"
            
)
    
def
needsParakeetModelServer
(
self
options
)
:
        
"
"
"
        
Returns
whether
the
active
tests
include
the
parakeet
speech
-
recognition
        
tests
which
need
the
local
model
hub
.
        
"
"
"
        
tests
=
self
.
getActiveTests
(
options
)
        
for
test
in
tests
:
            
if
"
parakeet
-
asr
"
in
test
.
get
(
"
tags
"
"
"
)
and
"
disabled
"
not
in
test
:
                
return
True
        
return
False
    
def
startHttp3Server
(
self
options
)
:
        
"
"
"
        
Start
a
Http3
test
server
.
        
"
"
"
        
http3ServerPath
=
os
.
path
.
join
(
            
options
.
utilityPath
"
http3server
"
+
mozinfo
.
info
[
"
bin_suffix
"
]
        
)
        
serverOptions
=
{
}
        
serverOptions
[
"
http3ServerPath
"
]
=
http3ServerPath
        
serverOptions
[
"
profilePath
"
]
=
options
.
profilePath
        
serverOptions
[
"
mochitestHttpPort
"
]
=
options
.
httpPort
        
serverOptions
[
"
isWin
"
]
=
mozinfo
.
isWin
        
serverOptions
[
"
proxyPort
"
]
=
options
.
http3ServerPort
        
env
=
test_environment
(
xrePath
=
options
.
xrePath
log
=
self
.
log
)
        
serverEnv
=
env
.
copy
(
)
        
serverLog
=
env
.
get
(
"
MOZHTTP3_SERVER_LOG
"
)
        
if
serverLog
is
not
None
:
            
serverEnv
[
"
RUST_LOG
"
]
=
serverLog
        
self
.
http3Server
=
Http3Server
(
serverOptions
serverEnv
self
.
log
)
        
self
.
http3Server
.
start
(
)
        
port
=
self
.
http3Server
.
ports
(
)
.
get
(
"
MOZHTTP3_PORT_PROXY
"
)
        
if
int
(
port
)
!
=
options
.
http3ServerPort
:
            
self
.
http3Server
=
None
            
raise
RuntimeError
(
"
Error
:
Unable
to
start
Http
/
3
server
"
)
    
def
findNodeBin
(
self
)
:
        
nodeBin
=
os
.
getenv
(
"
MOZ_NODE_PATH
"
None
)
        
if
nodeBin
:
            
self
.
log
.
info
(
f
"
Use
MOZ_NODE_PATH
at
{
nodeBin
}
"
)
        
elif
build
:
            
try
:
                
nodeBin
=
build
.
substs
.
get
(
"
NODEJS
"
)
            
except
Exception
:
                
nodeBin
=
None
            
if
nodeBin
:
                
self
.
log
.
info
(
f
"
Use
build
node
at
{
nodeBin
}
"
)
        
return
nodeBin
    
def
startHttp2Server
(
self
options
)
:
        
"
"
"
        
Start
a
Http2
test
server
.
        
"
"
"
        
serverOptions
=
{
}
        
serverOptions
[
"
serverPath
"
]
=
os
.
path
.
join
(
            
SCRIPT_DIR
"
Http2Server
"
"
http2_server
.
js
"
        
)
        
serverOptions
[
"
nodeBin
"
]
=
self
.
findNodeBin
(
)
        
serverOptions
[
"
isWin
"
]
=
mozinfo
.
isWin
        
serverOptions
[
"
port
"
]
=
options
.
http2ServerPort
        
serverOptions
[
"
dstServerPort
"
]
=
options
.
httpPort
        
env
=
test_environment
(
xrePath
=
options
.
xrePath
log
=
self
.
log
)
        
self
.
http2Server
=
Http2Server
(
serverOptions
env
self
.
log
)
        
self
.
http2Server
.
start
(
)
        
port
=
self
.
http2Server
.
port
(
)
        
if
port
!
=
options
.
http2ServerPort
:
            
raise
RuntimeError
(
"
Error
:
Unable
to
start
Http2
server
"
)
    
def
startMozHttp2Server
(
self
options
)
:
        
"
"
"
        
Start
a
moz
-
http2
test
server
.
        
"
"
"
        
nodeBin
=
self
.
findNodeBin
(
)
        
if
not
nodeBin
:
            
self
.
log
.
warning
(
"
Node
not
found
.
moz
-
http2
server
will
not
start
.
"
)
            
return
        
if
not
os
.
path
.
exists
(
nodeBin
)
or
not
os
.
path
.
isfile
(
nodeBin
)
:
            
self
.
log
.
warning
(
                
f
"
Node
binary
not
found
at
{
nodeBin
}
.
moz
-
http2
server
will
not
start
.
"
            
)
            
return
        
serverPath
=
os
.
path
.
join
(
SCRIPT_DIR
"
xpcshell
"
"
moz
-
http2
"
"
moz
-
http2
.
js
"
)
        
if
not
os
.
path
.
exists
(
serverPath
)
:
            
self
.
log
.
warning
(
f
"
moz
-
http2
.
js
not
found
at
{
serverPath
}
"
)
            
return
        
serverOptions
=
{
}
        
serverOptions
[
"
nodeBin
"
]
=
nodeBin
        
serverOptions
[
"
serverPath
"
]
=
serverPath
        
serverOptions
[
"
isWin
"
]
=
mozinfo
.
isWin
        
env
=
test_environment
(
xrePath
=
options
.
xrePath
log
=
self
.
log
)
        
self
.
mozHttp2Server
=
MozHttp2Server
(
serverOptions
env
self
.
log
)
        
self
.
mozHttp2Server
.
start
(
)
    
def
startDoHServer
(
self
options
dstServerPort
alpn
)
:
        
serverOptions
=
{
}
        
serverOptions
[
"
serverPath
"
]
=
os
.
path
.
join
(
            
SCRIPT_DIR
"
DoHServer
"
"
doh_server
.
js
"
        
)
        
serverOptions
[
"
nodeBin
"
]
=
self
.
findNodeBin
(
)
        
serverOptions
[
"
dstServerPort
"
]
=
dstServerPort
        
serverOptions
[
"
isWin
"
]
=
mozinfo
.
isWin
        
serverOptions
[
"
port
"
]
=
options
.
dohServerPort
        
serverOptions
[
"
alpn
"
]
=
alpn
        
env
=
test_environment
(
xrePath
=
options
.
xrePath
log
=
self
.
log
)
        
self
.
dohServer
=
DoHServer
(
serverOptions
env
self
.
log
)
        
self
.
dohServer
.
start
(
)
        
port
=
self
.
dohServer
.
port
(
)
        
if
port
!
=
options
.
dohServerPort
:
            
raise
RuntimeError
(
"
Error
:
Unable
to
start
DoH
server
"
)
    
def
startServers
(
self
options
debuggerInfo
public
=
None
)
:
        
port_attrs
=
[
            
(
"
httpPort
"
"
HTTP
test
server
"
)
            
(
"
sslPort
"
"
ssltunnel
"
)
            
(
"
webSocketPort
"
"
WebSocket
server
"
)
        
]
        
for
attr
name
in
port_attrs
:
            
port
=
int
(
getattr
(
options
attr
)
)
            
if
_port_in_use
(
port
)
:
                
new_port
=
self
.
findFreePort
(
socket
.
SOCK_STREAM
)
                
self
.
log
.
info
(
                    
f
"
{
name
}
port
{
port
}
already
in
use
"
                    
f
"
falling
back
to
port
{
new_port
}
"
                
)
                
setattr
(
options
attr
str
(
new_port
)
)
        
self
.
webServer
=
options
.
webServer
        
self
.
httpPort
=
options
.
httpPort
        
self
.
sslPort
=
options
.
sslPort
        
self
.
webSocketPort
=
options
.
webSocketPort
        
if
not
options
.
httpdPath
:
            
options
.
httpdPath
=
os
.
path
.
join
(
options
.
utilityPath
"
components
"
)
        
self
.
startWebServer
(
options
)
        
self
.
startWebSocketServer
(
options
debuggerInfo
)
        
if
self
.
needsWebsocketProcessBridge
(
options
)
:
            
self
.
startWebsocketProcessBridge
(
options
)
        
if
self
.
needsParakeetModelServer
(
options
)
:
            
self
.
startParakeetModelServer
(
options
)
        
self
.
sslTunnel
=
SSLTunnel
(
options
logger
=
self
.
log
)
        
self
.
sslTunnel
.
buildConfig
(
self
.
locations
public
=
public
)
        
self
.
sslTunnel
.
start
(
)
        
if
self
.
server
is
not
None
:
            
self
.
server
.
ensureReady
(
self
.
SERVER_STARTUP_TIMEOUT
)
        
self
.
log
.
info
(
f
"
use
http3
server
:
{
options
.
useHttp3Server
}
"
)
        
self
.
http3Server
=
None
        
self
.
http2Server
=
None
        
self
.
mozHttp2Server
=
None
        
self
.
dohServer
=
None
        
if
options
.
useHttp3Server
:
            
options
.
dohServerPort
=
self
.
findFreePort
(
socket
.
SOCK_STREAM
)
            
options
.
http3ServerPort
=
self
.
findFreePort
(
socket
.
SOCK_DGRAM
)
            
self
.
log
.
info
(
f
"
use
doh
server
at
port
:
{
options
.
dohServerPort
}
"
)
            
self
.
log
.
info
(
f
"
use
http3
server
at
port
:
{
options
.
http3ServerPort
}
"
)
            
self
.
startHttp3Server
(
options
)
            
self
.
startDoHServer
(
options
options
.
http3ServerPort
"
h3
"
)
        
elif
options
.
useHttp2Server
:
            
options
.
dohServerPort
=
self
.
findFreePort
(
socket
.
SOCK_STREAM
)
            
options
.
http2ServerPort
=
self
.
findFreePort
(
socket
.
SOCK_STREAM
)
            
self
.
log
.
info
(
f
"
use
doh
server
at
port
:
{
options
.
dohServerPort
}
"
)
            
self
.
log
.
info
(
f
"
use
http2
server
at
port
:
{
options
.
http2ServerPort
}
"
)
            
self
.
startHttp2Server
(
options
)
            
self
.
startDoHServer
(
options
options
.
http2ServerPort
"
h2
"
)
        
self
.
startMozHttp2Server
(
options
)
    
def
stopServers
(
self
)
:
        
"
"
"
Servers
are
no
longer
needed
and
perhaps
more
importantly
anything
they
        
might
spew
to
console
might
confuse
things
.
"
"
"
        
if
self
.
server
is
not
None
:
            
try
:
                
self
.
log
.
info
(
"
Stopping
web
server
"
)
                
self
.
server
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
when
stopping
web
server
"
)
        
if
self
.
wsserver
is
not
None
:
            
try
:
                
self
.
log
.
info
(
"
Stopping
web
socket
server
"
)
                
self
.
wsserver
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
when
stopping
web
socket
server
"
)
        
if
self
.
sslTunnel
is
not
None
:
            
try
:
                
self
.
log
.
info
(
"
Stopping
ssltunnel
"
)
                
self
.
sslTunnel
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
ssltunnel
"
)
        
if
self
.
websocketProcessBridge
is
not
None
:
            
try
:
                
self
.
websocketProcessBridge
.
kill
(
)
                
self
.
websocketProcessBridge
.
wait
(
)
                
self
.
log
.
info
(
"
Stopping
websocket
/
process
bridge
"
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
websocket
/
process
bridge
"
)
        
if
self
.
parakeetModelServer
is
not
None
:
            
try
:
                
self
.
parakeetModelServer
.
kill
(
)
                
self
.
parakeetModelServer
.
wait
(
)
                
self
.
log
.
info
(
"
Stopping
parakeet
model
server
"
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
parakeet
model
server
"
)
        
if
self
.
http3Server
is
not
None
:
            
try
:
                
self
.
http3Server
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
http3
server
"
)
        
if
self
.
http2Server
is
not
None
:
            
try
:
                
self
.
http2Server
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
http2
server
"
)
        
if
self
.
dohServer
is
not
None
:
            
try
:
                
self
.
dohServer
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
doh
server
"
)
        
if
self
.
mozHttp2Server
is
not
None
:
            
try
:
                
self
.
mozHttp2Server
.
stop
(
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
moz
-
http2
server
"
)
        
if
hasattr
(
self
"
gstForV4l2loopbackProcess
"
)
:
            
try
:
                
self
.
gstForV4l2loopbackProcess
.
kill
(
)
                
self
.
gstForV4l2loopbackProcess
.
wait
(
)
                
self
.
log
.
info
(
"
Stopping
gst
for
v4l2loopback
"
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Exception
stopping
gst
for
v4l2loopback
"
)
    
def
copyExtraFilesToProfile
(
self
options
)
:
        
"
Copy
extra
files
or
dirs
specified
on
the
command
line
to
the
testing
profile
.
"
        
for
f
in
options
.
extraProfileFiles
:
            
abspath
=
self
.
getFullPath
(
f
)
            
if
os
.
path
.
isfile
(
abspath
)
:
                
shutil
.
copy2
(
abspath
options
.
profilePath
)
            
elif
os
.
path
.
isdir
(
abspath
)
:
                
dest
=
os
.
path
.
join
(
options
.
profilePath
os
.
path
.
basename
(
abspath
)
)
                
shutil
.
copytree
(
abspath
dest
)
            
else
:
                
self
.
log
.
warning
(
f
"
runtests
.
py
|
Failed
to
copy
{
abspath
}
to
profile
"
)
    
def
getChromeTestDir
(
self
options
)
:
        
dir
=
os
.
path
.
join
(
os
.
path
.
abspath
(
"
.
"
)
SCRIPT_DIR
)
+
"
/
"
        
if
mozinfo
.
isWin
:
            
dir
=
"
file
:
/
/
/
"
+
dir
.
replace
(
"
\
\
"
"
/
"
)
        
return
dir
    
def
writeChromeManifest
(
self
options
)
:
        
manifest
=
os
.
path
.
join
(
options
.
profilePath
"
tests
.
manifest
"
)
        
with
open
(
manifest
"
w
"
)
as
manifestFile
:
            
chrometestDir
=
self
.
getChromeTestDir
(
options
)
            
manifestFile
.
write
(
                
f
"
content
mochitests
{
chrometestDir
}
contentaccessible
=
yes
\
n
"
            
)
            
if
options
.
testingModulesDir
is
not
None
:
                
modulesDir
=
options
.
testingModulesDir
                
if
not
modulesDir
.
startswith
(
"
/
"
)
:
                    
modulesDir
=
"
/
"
+
modulesDir
                
manifestFile
.
write
(
f
"
resource
testing
-
common
file
:
/
/
{
modulesDir
}
\
n
"
)
        
if
options
.
store_chrome_manifest
:
            
shutil
.
copyfile
(
manifest
options
.
store_chrome_manifest
)
        
return
manifest
    
def
addChromeToProfile
(
self
options
)
:
        
"
Adds
MochiKit
chrome
tests
to
the
profile
.
"
        
chromedir
=
os
.
path
.
join
(
options
.
profilePath
"
chrome
"
)
        
os
.
mkdir
(
chromedir
)
        
chrome
=
"
"
"
/
*
set
default
namespace
to
XUL
*
/
namespace
url
(
"
http
:
/
/
www
.
mozilla
.
org
/
keymaster
/
gatekeeper
/
there
.
is
.
only
.
xul
"
)
;
toolbar
toolbarpalette
{
  
background
-
color
:
rgb
(
235
235
235
)
!
important
;
}
toolbar
#
nav
-
bar
{
  
background
-
image
:
none
!
important
;
}
"
"
"
        
with
open
(
            
os
.
path
.
join
(
options
.
profilePath
"
userChrome
.
css
"
)
"
a
"
        
)
as
chromeFile
:
            
chromeFile
.
write
(
chrome
)
        
manifest
=
self
.
writeChromeManifest
(
options
)
        
return
manifest
    
def
getExtensionsToInstall
(
self
options
)
:
        
"
Return
a
list
of
extensions
to
install
in
the
profile
"
        
extensions
=
[
]
        
appDir
=
(
            
options
.
app
[
:
options
.
app
.
rfind
(
os
.
sep
)
]
            
if
options
.
app
            
else
options
.
utilityPath
        
)
        
extensionDirs
=
[
            
os
.
path
.
normpath
(
os
.
path
.
join
(
SCRIPT_DIR
"
extensions
"
)
)
        
]
        
if
appDir
:
            
extensionDirs
.
append
(
os
.
path
.
join
(
appDir
"
distribution
"
"
extensions
"
)
)
        
for
extensionDir
in
extensionDirs
:
            
if
os
.
path
.
isdir
(
extensionDir
)
:
                
for
dirEntry
in
os
.
listdir
(
extensionDir
)
:
                    
if
dirEntry
not
in
options
.
extensionsToExclude
:
                        
path
=
os
.
path
.
join
(
extensionDir
dirEntry
)
                        
if
os
.
path
.
isdir
(
path
)
or
(
                            
os
.
path
.
isfile
(
path
)
and
path
.
endswith
(
"
.
xpi
"
)
                        
)
:
                            
extensions
.
append
(
path
)
        
extensions
.
extend
(
options
.
extensionsToInstall
)
        
return
extensions
    
def
logPreamble
(
self
tests
)
:
        
"
"
"
Logs
a
suite_start
message
and
test_start
/
test_end
at
the
beginning
of
a
run
.
"
"
"
        
self
.
log
.
suite_start
(
self
.
tests_by_manifest
name
=
f
"
mochitest
-
{
self
.
flavor
}
"
)
        
for
test
in
tests
:
            
if
"
disabled
"
in
test
:
                
self
.
log
.
test_start
(
test
[
"
path
"
]
)
                
self
.
log
.
test_end
(
test
[
"
path
"
]
"
SKIP
"
message
=
test
[
"
disabled
"
]
)
    
def
loadFailurePatternFile
(
self
pat_file
)
:
        
if
pat_file
in
self
.
patternFiles
:
            
return
self
.
patternFiles
[
pat_file
]
        
if
not
os
.
path
.
isfile
(
pat_file
)
:
            
self
.
log
.
warning
(
                
"
runtests
.
py
|
Cannot
find
failure
pattern
file
"
+
pat_file
            
)
            
return
None
        
self
.
log
.
warning
(
            
f
"
[
runtests
.
py
:
error
]
Using
{
pat_file
}
to
filter
failures
.
If
there
"
            
"
is
any
number
mismatch
below
you
could
have
fixed
"
            
"
something
documented
in
that
file
.
Please
reduce
the
"
            
"
failure
count
appropriately
.
"
        
)
        
patternRE
=
re
.
compile
(
            
r
"
"
"
            
^
\
s
*
\
*
\
s
*
#
list
bullet
            
(
test_
\
S
+
|
\
.
{
3
}
)
#
test
name
            
(
?
:
\
s
*
(
.
+
?
|
asserts
)
)
?
#
failure
pattern
            
(
?
:
:
.
+
)
?
#
optional
description
            
\
s
*
\
[
(
\
d
+
|
\
*
)
\
]
#
expected
count
            
\
s
*
        
"
"
"
            
re
.
X
        
)
        
patterns
=
{
}
        
with
open
(
pat_file
)
as
f
:
            
last_name
=
None
            
for
line
in
f
:
                
match
=
patternRE
.
match
(
line
)
                
if
not
match
:
                    
continue
                
name
=
match
.
group
(
1
)
                
name
=
last_name
if
name
=
=
"
.
.
.
"
else
name
                
last_name
=
name
                
pat
=
match
.
group
(
2
)
                
if
pat
is
not
None
:
                    
pat
=
"
ASSERTION
"
if
pat
=
=
"
asserts
"
else
pat
[
1
:
-
1
]
                
count
=
match
.
group
(
3
)
                
count
=
None
if
count
=
=
"
*
"
else
int
(
count
)
                
if
name
not
in
patterns
:
                    
patterns
[
name
]
=
[
]
                
patterns
[
name
]
.
append
(
(
pat
count
)
)
        
self
.
patternFiles
[
pat_file
]
=
patterns
        
return
patterns
    
def
getFailurePatterns
(
self
pat_file
test_name
)
:
        
patterns
=
self
.
loadFailurePatternFile
(
pat_file
)
        
if
patterns
:
            
return
patterns
.
get
(
test_name
None
)
    
def
getActiveTests
(
self
options
disabled
=
True
)
:
        
"
"
"
        
This
method
is
used
to
parse
the
manifest
and
return
active
filtered
tests
.
        
"
"
"
        
if
self
.
_active_tests
:
            
return
self
.
_active_tests
        
tests
=
[
]
        
manifest
=
self
.
getTestManifest
(
options
)
        
if
manifest
:
            
if
options
.
extra_mozinfo_json
:
                
mozinfo
.
update
(
options
.
extra_mozinfo_json
)
            
info
=
mozinfo
.
info
            
filters
=
[
                
subsuite
(
options
.
subsuite
)
            
]
            
if
options
.
test_tags
:
                
filters
.
append
(
tags
(
options
.
test_tags
)
)
            
path_filter
=
None
            
if
options
.
test_paths
:
                
options
.
test_paths
=
self
.
normalize_paths
(
options
.
test_paths
)
                
path_filter
=
pathprefix
(
options
.
test_paths
)
                
filters
.
append
(
path_filter
)
            
noDefaultFilters
=
False
            
if
options
.
runFailures
:
                
filters
.
append
(
failures
(
options
.
runFailures
)
)
                
noDefaultFilters
=
True
            
if
info
[
"
os
"
]
=
=
"
mac
"
and
info
[
"
os_version
"
]
.
split
(
"
.
"
)
[
0
]
in
[
"
14
"
"
15
"
]
:
                
info
[
"
crashreporter
"
]
=
False
            
tests
=
manifest
.
active_tests
(
                
exists
=
False
                
disabled
=
disabled
                
filters
=
filters
                
noDefaultFilters
=
noDefaultFilters
                
strictExpressions
=
True
                
*
*
info
            
)
            
self
.
missing_manifests
=
set
(
)
            
if
path_filter
and
path_filter
.
missing
:
                
self
.
missing_manifests
=
path_filter
.
missing
                
self
.
log
.
warning
(
                    
"
The
following
path
(
s
)
didn
'
t
resolve
any
tests
:
\
n
{
}
"
.
format
(
                        
"
\
n
"
.
join
(
sorted
(
path_filter
.
missing
)
)
                    
)
                
)
            
if
len
(
tests
)
=
=
0
:
                
self
.
log
.
error
(
                    
NO_TESTS_FOUND
.
format
(
options
.
flavor
manifest
.
fmt_filters
(
)
)
                
)
        
paths
=
[
]
        
for
test
in
tests
:
            
if
len
(
tests
)
=
=
1
and
"
disabled
"
in
test
:
                
del
test
[
"
disabled
"
]
            
pathAbs
=
os
.
path
.
abspath
(
test
[
"
path
"
]
)
            
assert
os
.
path
.
normcase
(
pathAbs
)
.
startswith
(
                
os
.
path
.
normcase
(
self
.
testRootAbs
)
            
)
            
tp
=
pathAbs
[
len
(
self
.
testRootAbs
)
:
]
.
replace
(
"
\
\
"
"
/
"
)
.
strip
(
"
/
"
)
            
if
not
self
.
isTest
(
options
tp
)
:
                
self
.
log
.
warning
(
                    
f
"
Warning
:
{
test
[
'
name
'
]
}
from
manifest
{
test
[
'
manifest
'
]
}
is
not
a
valid
test
"
                
)
                
continue
            
manifest_key
=
test
[
"
manifest_relpath
"
]
            
if
"
ancestor_manifest
"
in
test
and
"
/
"
in
normsep
(
                
test
[
"
ancestor_manifest
"
]
            
)
:
                
manifest_key
=
"
{
}
:
{
}
"
.
format
(
test
[
"
ancestor_manifest
"
]
manifest_key
)
            
manifest_key
=
manifest_key
.
replace
(
"
\
\
"
"
/
"
)
            
self
.
tests_by_manifest
[
manifest_key
]
.
append
(
tp
)
            
self
.
args_by_manifest
[
manifest_key
]
.
add
(
test
.
get
(
"
args
"
)
)
            
self
.
prefs_by_manifest
[
manifest_key
]
.
add
(
test
.
get
(
"
prefs
"
)
)
            
self
.
env_vars_by_manifest
[
manifest_key
]
.
add
(
test
.
get
(
"
environment
"
)
)
            
self
.
tests_dirs_by_manifest
[
manifest_key
]
.
add
(
test
.
get
(
"
test
-
directories
"
)
)
            
self
.
profile_path_by_manifest
[
manifest_key
]
.
add
(
test
.
get
(
"
profile
-
path
"
)
)
            
for
key
in
[
                
"
args
"
                
"
prefs
"
                
"
environment
"
                
"
test
-
directories
"
                
"
profile
-
path
"
            
]
:
                
if
key
in
test
and
not
options
.
runByManifest
and
"
disabled
"
not
in
test
:
                    
self
.
log
.
error
(
                        
"
parsing
{
}
:
runByManifest
mode
must
be
enabled
to
"
                        
"
set
the
{
}
key
"
.
format
(
test
[
"
manifest_relpath
"
]
key
)
                    
)
                    
sys
.
exit
(
1
)
            
testob
=
{
"
path
"
:
tp
"
manifest
"
:
manifest_key
}
            
if
"
disabled
"
in
test
:
                
testob
[
"
disabled
"
]
=
test
[
"
disabled
"
]
            
if
"
expected
"
in
test
:
                
testob
[
"
expected
"
]
=
test
[
"
expected
"
]
            
if
"
https_first_disabled
"
in
test
:
                
testob
[
"
https_first_disabled
"
]
=
test
[
"
https_first_disabled
"
]
=
=
"
true
"
            
if
"
allow_xul_xbl
"
in
test
:
                
testob
[
"
allow_xul_xbl
"
]
=
test
[
"
allow_xul_xbl
"
]
=
=
"
true
"
            
if
"
scheme
"
in
test
:
                
testob
[
"
scheme
"
]
=
test
[
"
scheme
"
]
            
if
"
tags
"
in
test
:
                
testob
[
"
tags
"
]
=
test
[
"
tags
"
]
            
if
options
.
failure_pattern_file
:
                
pat_file
=
os
.
path
.
join
(
                    
os
.
path
.
dirname
(
test
[
"
manifest
"
]
)
options
.
failure_pattern_file
                
)
                
patterns
=
self
.
getFailurePatterns
(
pat_file
test
[
"
name
"
]
)
                
if
patterns
:
                    
testob
[
"
expected
"
]
=
patterns
            
paths
.
append
(
testob
)
        
args_not_default
=
[
m
for
m
p
in
self
.
args_by_manifest
.
items
(
)
if
len
(
p
)
>
1
]
        
if
args_not_default
:
            
self
.
log
.
error
(
                
"
The
'
args
'
key
must
be
set
in
the
DEFAULT
section
of
a
"
                
"
manifest
.
Fix
the
following
manifests
:
{
}
"
.
format
(
                    
"
\
n
"
.
join
(
args_not_default
)
                
)
            
)
            
sys
.
exit
(
1
)
        
pref_not_default
=
[
m
for
m
p
in
self
.
prefs_by_manifest
.
items
(
)
if
len
(
p
)
>
1
]
        
if
pref_not_default
:
            
self
.
log
.
error
(
                
"
The
'
prefs
'
key
must
be
set
in
the
DEFAULT
section
of
a
"
                
"
manifest
.
Fix
the
following
manifests
:
{
}
"
.
format
(
                    
"
\
n
"
.
join
(
pref_not_default
)
                
)
            
)
            
sys
.
exit
(
1
)
        
env_not_default
=
[
            
m
for
m
p
in
self
.
env_vars_by_manifest
.
items
(
)
if
len
(
p
)
>
1
        
]
        
if
env_not_default
:
            
self
.
log
.
error
(
                
"
The
'
environment
'
key
must
be
set
in
the
DEFAULT
section
of
a
"
                
"
manifest
.
Fix
the
following
manifests
:
{
}
"
.
format
(
                    
"
\
n
"
.
join
(
env_not_default
)
                
)
            
)
            
sys
.
exit
(
1
)
        
profile_path_not_default
=
[
            
m
for
m
p
in
self
.
profile_path_by_manifest
.
items
(
)
if
len
(
p
)
>
1
        
]
        
if
profile_path_not_default
:
            
self
.
log
.
error
(
                
"
The
'
profile
-
path
'
key
must
be
set
in
the
DEFAULT
section
of
a
"
                
"
manifest
.
Fix
the
following
manifests
:
{
}
"
.
format
(
                    
"
\
n
"
.
join
(
profile_path_not_default
)
                
)
            
)
            
sys
.
exit
(
1
)
        
paths
.
sort
(
key
=
lambda
p
:
p
[
"
path
"
]
.
split
(
"
/
"
)
)
        
if
options
.
dump_tests
:
            
options
.
dump_tests
=
os
.
path
.
expanduser
(
options
.
dump_tests
)
            
assert
os
.
path
.
exists
(
os
.
path
.
dirname
(
options
.
dump_tests
)
)
            
with
open
(
options
.
dump_tests
"
w
"
)
as
dumpFile
:
                
dumpFile
.
write
(
json
.
dumps
(
{
"
active_tests
"
:
paths
}
)
)
            
self
.
log
.
info
(
f
"
Dumping
active_tests
to
{
options
.
dump_tests
}
file
.
"
)
            
sys
.
exit
(
)
        
for
missing_path
in
self
.
missing_manifests
:
            
self
.
tests_by_manifest
[
missing_path
]
=
[
]
        
if
"
MOZ_UPLOAD_DIR
"
in
os
.
environ
:
            
artifact
=
os
.
path
.
join
(
os
.
environ
[
"
MOZ_UPLOAD_DIR
"
]
"
manifests
.
list
"
)
            
with
open
(
artifact
"
a
"
)
as
fh
:
                
fh
.
write
(
"
\
n
"
.
join
(
sorted
(
self
.
tests_by_manifest
.
keys
(
)
)
)
)
        
self
.
_active_tests
=
paths
        
return
self
.
_active_tests
    
def
getTestManifest
(
self
options
)
:
        
if
isinstance
(
options
.
manifestFile
TestManifest
)
:
            
manifest
=
options
.
manifestFile
        
elif
options
.
manifestFile
and
os
.
path
.
isfile
(
options
.
manifestFile
)
:
            
manifestFileAbs
=
os
.
path
.
abspath
(
options
.
manifestFile
)
            
assert
manifestFileAbs
.
startswith
(
SCRIPT_DIR
)
            
manifest
=
TestManifest
(
[
options
.
manifestFile
]
strict
=
False
)
        
elif
options
.
manifestFile
and
os
.
path
.
isfile
(
            
os
.
path
.
join
(
SCRIPT_DIR
options
.
manifestFile
)
        
)
:
            
manifestFileAbs
=
os
.
path
.
abspath
(
                
os
.
path
.
join
(
SCRIPT_DIR
options
.
manifestFile
)
            
)
            
assert
manifestFileAbs
.
startswith
(
SCRIPT_DIR
)
            
manifest
=
TestManifest
(
[
manifestFileAbs
]
strict
=
False
)
        
else
:
            
masterName
=
self
.
normflavor
(
options
.
flavor
)
+
"
.
toml
"
            
masterPath
=
os
.
path
.
join
(
SCRIPT_DIR
self
.
testRoot
masterName
)
            
if
not
os
.
path
.
exists
(
masterPath
)
:
                
masterName
=
self
.
normflavor
(
options
.
flavor
)
+
"
.
ini
"
                
masterPath
=
os
.
path
.
join
(
SCRIPT_DIR
self
.
testRoot
masterName
)
            
if
os
.
path
.
exists
(
masterPath
)
:
                
manifest
=
TestManifest
(
[
masterPath
]
strict
=
False
)
            
else
:
                
manifest
=
None
                
self
.
log
.
warning
(
f
"
TestManifest
masterPath
{
masterPath
}
does
not
exist
"
)
        
return
manifest
    
def
makeTestConfig
(
self
options
)
:
        
"
Creates
a
test
configuration
file
for
customizing
test
execution
.
"
        
options
.
logFile
=
options
.
logFile
.
replace
(
"
\
\
"
"
\
\
\
\
"
)
        
if
(
            
"
MOZ_HIDE_RESULTS_TABLE
"
in
os
.
environ
            
and
os
.
environ
[
"
MOZ_HIDE_RESULTS_TABLE
"
]
=
=
"
1
"
        
)
:
            
options
.
hideResultsTable
=
True
        
d
=
dict
(
            
(
k
v
)
            
for
k
v
in
options
.
__dict__
.
items
(
)
            
if
(
v
is
None
)
or
isinstance
(
v
(
str
numbers
.
Number
)
)
        
)
        
d
[
"
testRoot
"
]
=
self
.
testRoot
        
if
not
options
.
keep_open
:
            
d
[
"
closeWhenDone
"
]
=
"
1
"
        
d
[
"
runFailures
"
]
=
False
        
if
options
.
runFailures
:
            
d
[
"
runFailures
"
]
=
True
        
shutil
.
copy
(
            
os
.
path
.
join
(
SCRIPT_DIR
"
ignorePrefs
.
json
"
)
            
os
.
path
.
join
(
options
.
profilePath
"
ignorePrefs
.
json
"
)
        
)
        
d
[
"
ignorePrefsFile
"
]
=
"
ignorePrefs
.
json
"
        
content
=
json
.
dumps
(
d
)
        
with
open
(
os
.
path
.
join
(
options
.
profilePath
"
testConfig
.
js
"
)
"
w
"
)
as
config
:
            
config
.
write
(
content
)
    
def
buildBrowserEnv
(
self
options
debugger
=
False
env
=
None
)
:
        
"
"
"
build
the
environment
variables
for
the
specific
test
and
operating
system
"
"
"
        
if
mozinfo
.
info
[
"
asan
"
]
and
mozinfo
.
isLinux
and
mozinfo
.
bits
=
=
64
:
            
useLSan
=
True
        
else
:
            
useLSan
=
False
        
browserEnv
=
self
.
environment
(
            
xrePath
=
options
.
xrePath
env
=
env
debugger
=
debugger
useLSan
=
useLSan
        
)
        
if
options
.
headless
:
            
browserEnv
[
"
MOZ_HEADLESS
"
]
=
"
1
"
        
if
not
options
.
e10s
:
            
browserEnv
[
"
MOZ_FORCE_DISABLE_E10S
"
]
=
"
1
"
        
if
options
.
dmd
:
            
browserEnv
[
"
DMD
"
]
=
os
.
environ
.
get
(
"
DMD
"
"
1
"
)
        
if
(
            
options
.
flavor
=
=
"
browser
"
or
not
options
.
e10s
        
)
and
"
MOZ_CRASHREPORTER_SHUTDOWN
"
in
browserEnv
:
            
del
browserEnv
[
"
MOZ_CRASHREPORTER_SHUTDOWN
"
]
        
try
:
            
browserEnv
.
update
(
                
dict
(
                    
parse_key_value
(
                        
self
.
extraEnv
context
=
"
environment
variable
in
manifest
"
                    
)
                
)
            
)
        
except
KeyValueParseError
as
e
:
            
self
.
log
.
error
(
str
(
e
)
)
            
return
None
        
browserEnv
[
"
XPCOM_DEBUG_BREAK
"
]
=
"
stack
"
        
try
:
            
browserEnv
.
update
(
                
dict
(
parse_key_value
(
options
.
environment
context
=
"
-
-
setenv
"
)
)
            
)
        
except
KeyValueParseError
as
e
:
            
self
.
log
.
error
(
str
(
e
)
)
            
return
None
        
if
not
mozinfo
.
info
[
"
tsan
"
]
and
mozinfo
.
info
[
"
os
"
]
!
=
"
android
"
:
            
browserEnv
.
setdefault
(
"
MOZ_PROFILER_STARTUP
"
"
1
"
)
            
browserEnv
.
setdefault
(
                
"
MOZ_PROFILER_STARTUP_FEATURES
"
                
"
java
js
screenshots
processcpu
ipcmessages
memory
"
            
)
            
browserEnv
.
setdefault
(
"
MOZ_PROFILER_STARTUP_INTERVAL
"
"
10
"
)
        
if
(
            
"
MOZ_PROFILER_STARTUP_FEATURES
"
not
in
browserEnv
            
or
"
nativeallocations
"
            
not
in
browserEnv
[
"
MOZ_PROFILER_STARTUP_FEATURES
"
]
.
split
(
"
"
)
        
)
:
            
browserEnv
[
"
XPCOM_MEM_BLOAT_LOG
"
]
=
self
.
leak_report_file
        
if
options
.
profiler
or
options
.
profilerSaveOnly
:
            
if
"
MOZ_PROFILER_STARTUP_FEATURES
"
not
in
os
.
environ
:
                
browserEnv
[
"
MOZ_PROFILER_STARTUP_FEATURES
"
]
=
"
default
"
            
if
"
MOZ_PROFILER_STARTUP_INTERVAL
"
not
in
os
.
environ
:
                
browserEnv
.
pop
(
"
MOZ_PROFILER_STARTUP_INTERVAL
"
None
)
        
if
options
.
profiler
:
            
if
"
MOZ_PROFILER_SHUTDOWN
"
not
in
os
.
environ
:
                
self
.
profiler_tempdir
=
tempfile
.
mkdtemp
(
)
                
browserEnv
[
"
MOZ_PROFILER_SHUTDOWN
"
]
=
os
.
path
.
join
(
                    
self
.
profiler_tempdir
"
profile_mochitest
.
json
"
                
)
            
else
:
                
profile_path
=
Path
(
os
.
getenv
(
"
MOZ_PROFILER_SHUTDOWN
"
)
)
                
if
profile_path
.
suffix
=
=
"
"
:
                    
if
not
profile_path
.
exists
(
)
:
                        
profile_path
.
mkdir
(
parents
=
True
exist_ok
=
True
)
                    
profile_path
=
profile_path
/
"
profile_mochitest
.
json
"
                
elif
not
profile_path
.
parent
.
exists
(
)
:
                    
profile_path
.
parent
.
mkdir
(
parents
=
True
exist_ok
=
True
)
                
browserEnv
[
"
MOZ_PROFILER_SHUTDOWN
"
]
=
str
(
profile_path
)
            
browserEnv
[
"
MOZ_PROFILER_STARTUP
"
]
=
"
1
"
        
if
options
.
profilerSaveOnly
:
            
browserEnv
[
"
MOZ_PROFILER_STARTUP
"
]
=
"
1
"
            
if
"
MOZ_UPLOAD_DIR
"
in
browserEnv
:
                
browserEnv
[
"
MOZ_PROFILER_SHUTDOWN
"
]
=
os
.
path
.
join
(
                    
browserEnv
[
"
MOZ_UPLOAD_DIR
"
]
"
profile_mochitest
.
json
"
                
)
            
else
:
                
self
.
log
.
error
(
                    
"
-
-
profiler
-
save
-
only
was
specified
but
no
MOZ_UPLOAD_DIR
"
                    
"
environment
variable
was
provided
.
Please
set
this
"
                    
"
environment
variable
to
a
directory
path
in
order
to
save
"
                    
"
a
performance
profile
.
"
                
)
                
return
None
        
try
:
            
gmp_path
=
self
.
getGMPPluginPath
(
options
)
            
if
gmp_path
is
not
None
:
                
browserEnv
[
"
MOZ_GMP_PATH
"
]
=
gmp_path
        
except
OSError
:
            
self
.
log
.
error
(
"
Could
not
find
path
to
gmp
-
fake
plugin
!
"
)
            
return
None
        
if
options
.
fatalAssertions
:
            
browserEnv
[
"
XPCOM_DEBUG_BREAK
"
]
=
"
stack
-
and
-
abort
"
        
self
.
mozLogs
=
MOZ_LOG
and
"
MOZ_UPLOAD_DIR
"
in
os
.
environ
        
if
self
.
mozLogs
:
            
browserEnv
[
"
MOZ_LOG
"
]
=
MOZ_LOG
        
return
browserEnv
    
def
killNamedProc
(
self
pname
orphans
=
True
)
:
        
"
"
"
Kill
processes
matching
the
given
command
name
"
"
"
        
self
.
log
.
info
(
f
"
Checking
for
{
pname
}
processes
.
.
.
"
)
        
if
HAVE_PSUTIL
:
            
for
proc
in
psutil
.
process_iter
(
)
:
                
try
:
                    
if
proc
.
name
(
)
=
=
pname
:
                        
procd
=
proc
.
as_dict
(
attrs
=
[
"
pid
"
"
ppid
"
"
name
"
"
username
"
]
)
                        
if
proc
.
ppid
(
)
=
=
1
or
not
orphans
:
                            
self
.
log
.
info
(
f
"
killing
{
procd
}
"
)
                            
killPid
(
proc
.
pid
self
.
log
)
                        
else
:
                            
self
.
log
.
info
(
f
"
NOT
killing
{
procd
}
(
not
an
orphan
?
)
"
)
                
except
Exception
as
e
:
                    
self
.
log
.
info
(
f
"
Warning
:
Unable
to
kill
process
{
pname
}
:
{
str
(
e
)
}
"
)
                    
continue
        
else
:
            
def
_psInfo
(
_
line
)
:
                
if
pname
in
line
:
                    
self
.
log
.
info
(
line
)
            
mozprocess
.
run_and_wait
(
                
[
"
ps
"
"
-
f
"
]
                
output_line_handler
=
_psInfo
            
)
            
def
_psKill
(
_
line
)
:
                
parts
=
line
.
split
(
)
                
if
len
(
parts
)
=
=
3
and
parts
[
0
]
.
isdigit
(
)
:
                    
pid
=
int
(
parts
[
0
]
)
                    
ppid
=
int
(
parts
[
1
]
)
                    
if
parts
[
2
]
=
=
pname
:
                        
if
ppid
=
=
1
or
not
orphans
:
                            
self
.
log
.
info
(
f
"
killing
{
pname
}
(
pid
{
pid
}
)
"
)
                            
killPid
(
pid
self
.
log
)
                        
else
:
                            
self
.
log
.
info
(
                                
f
"
NOT
killing
{
pname
}
(
pid
{
pid
}
)
(
not
an
orphan
?
)
"
                            
)
            
mozprocess
.
run_and_wait
(
                
[
"
ps
"
"
-
o
"
"
pid
ppid
comm
"
]
                
output_line_handler
=
_psKill
            
)
    
def
execute_start_script
(
self
)
:
        
if
not
self
.
start_script
or
not
self
.
marionette
:
            
return
        
if
os
.
path
.
isfile
(
self
.
start_script
)
:
            
with
open
(
self
.
start_script
)
as
fh
:
                
script
=
fh
.
read
(
)
        
else
:
            
script
=
self
.
start_script
        
with
self
.
marionette
.
using_context
(
"
chrome
"
)
:
            
return
self
.
marionette
.
execute_script
(
                
script
script_args
=
(
self
.
start_script_kwargs
)
            
)
    
def
fillCertificateDB
(
self
options
)
:
        
pwfilePath
=
os
.
path
.
join
(
options
.
profilePath
"
.
crtdbpw
"
)
        
with
open
(
pwfilePath
"
w
"
)
as
pwfile
:
            
pwfile
.
write
(
"
\
n
"
)
        
env
=
self
.
environment
(
xrePath
=
options
.
xrePath
)
        
env
[
"
LD_LIBRARY_PATH
"
]
=
options
.
xrePath
        
bin_suffix
=
mozinfo
.
info
.
get
(
"
bin_suffix
"
"
"
)
        
certutil
=
os
.
path
.
join
(
options
.
utilityPath
"
certutil
"
+
bin_suffix
)
        
pk12util
=
os
.
path
.
join
(
options
.
utilityPath
"
pk12util
"
+
bin_suffix
)
        
toolsEnv
=
env
        
if
(
            
"
browser
.
newtabpage
.
trainhopAddonDeployment
.
version
=
any
"
            
in
options
.
extraPrefs
        
)
:
            
toolsEnv
[
"
LD_LIBRARY_PATH
"
]
=
os
.
path
.
join
(
os
.
path
.
dirname
(
here
)
"
bin
"
)
        
if
mozinfo
.
info
[
"
asan
"
]
:
            
toolsEnv
[
"
ASAN_OPTIONS
"
]
=
"
detect_leaks
=
0
"
        
if
mozinfo
.
info
[
"
tsan
"
]
:
            
toolsEnv
[
"
TSAN_OPTIONS
"
]
=
"
report_bugs
=
0
"
        
if
self
.
certdbNew
:
            
certdbPath
=
"
sql
:
"
+
options
.
profilePath
        
else
:
            
certdbPath
=
options
.
profilePath
        
status
=
call
(
            
[
certutil
"
-
N
"
"
-
d
"
certdbPath
"
-
f
"
pwfilePath
]
env
=
toolsEnv
        
)
        
if
status
:
            
return
status
        
files
=
os
.
listdir
(
options
.
certPath
)
        
for
item
in
files
:
            
root
ext
=
os
.
path
.
splitext
(
item
)
            
if
ext
=
=
"
.
ca
"
:
                
trustBits
=
"
CT
"
                
if
root
.
endswith
(
"
-
object
"
)
:
                    
trustBits
=
"
CT
CT
"
                
call
(
                    
[
                        
certutil
                        
"
-
A
"
                        
"
-
i
"
                        
os
.
path
.
join
(
options
.
certPath
item
)
                        
"
-
d
"
                        
certdbPath
                        
"
-
f
"
                        
pwfilePath
                        
"
-
n
"
                        
root
                        
"
-
t
"
                        
trustBits
                    
]
                    
env
=
toolsEnv
                
)
            
elif
ext
=
=
"
.
client
"
:
                
call
(
                    
[
                        
pk12util
                        
"
-
i
"
                        
os
.
path
.
join
(
options
.
certPath
item
)
                        
"
-
w
"
                        
pwfilePath
                        
"
-
d
"
                        
certdbPath
                    
]
                    
env
=
toolsEnv
                
)
        
os
.
unlink
(
pwfilePath
)
        
return
0
    
def
findFreePort
(
self
type
)
:
        
with
closing
(
socket
.
socket
(
socket
.
AF_INET
type
)
)
as
s
:
            
s
.
setsockopt
(
socket
.
SOL_SOCKET
socket
.
SO_REUSEADDR
1
)
            
s
.
bind
(
(
"
127
.
0
.
0
.
1
"
0
)
)
            
return
s
.
getsockname
(
)
[
1
]
    
def
proxy
(
self
options
)
:
        
proxyOptions
=
{
            
"
remote
"
:
options
.
webServer
            
"
http
"
:
options
.
httpPort
            
"
https
"
:
options
.
sslPort
            
"
ws
"
:
options
.
sslPort
        
}
        
if
getattr
(
options
"
dohServerPort
"
None
)
is
not
None
:
            
proxyOptions
[
"
dohServerPort
"
]
=
options
.
dohServerPort
        
return
proxyOptions
    
def
merge_base_profiles
(
self
options
category
)
:
        
"
"
"
Merge
extra
profile
data
from
testing
/
profiles
.
"
"
"
        
profile_data_dir
=
os
.
path
.
join
(
SCRIPT_DIR
"
profile_data
"
)
        
if
build_obj
:
            
path
=
os
.
path
.
join
(
build_obj
.
topsrcdir
"
testing
"
"
profiles
"
)
            
if
os
.
path
.
isdir
(
path
)
:
                
profile_data_dir
=
path
        
if
not
os
.
path
.
isdir
(
profile_data_dir
)
:
            
path
=
os
.
path
.
abspath
(
os
.
path
.
join
(
SCRIPT_DIR
"
.
.
"
"
profiles
"
)
)
            
if
os
.
path
.
isdir
(
path
)
:
                
profile_data_dir
=
path
        
with
open
(
os
.
path
.
join
(
profile_data_dir
"
profiles
.
json
"
)
)
as
fh
:
            
base_profiles
=
json
.
load
(
fh
)
[
category
]
        
interpolation
=
{
            
"
server
"
:
f
"
{
options
.
webServer
}
:
{
options
.
httpPort
}
"
        
}
        
for
profile
in
base_profiles
:
            
path
=
os
.
path
.
join
(
profile_data_dir
profile
)
            
self
.
profile
.
merge
(
path
interpolation
=
interpolation
)
    
property
    
def
conditioned_profile_copy
(
self
)
:
        
"
"
"
Returns
a
copy
of
the
original
conditioned
profile
that
was
created
.
"
"
"
        
condprof_copy
=
os
.
path
.
join
(
tempfile
.
mkdtemp
(
)
"
profile
"
)
        
shutil
.
copytree
(
            
self
.
conditioned_profile_dir
            
condprof_copy
            
ignore
=
shutil
.
ignore_patterns
(
"
lock
"
)
        
)
        
self
.
log
.
info
(
f
"
Created
a
conditioned
-
profile
copy
:
{
condprof_copy
}
"
)
        
return
condprof_copy
    
def
downloadConditionedProfile
(
self
profile_scenario
app
)
:
        
from
condprof
.
client
import
get_profile
        
from
condprof
.
util
import
get_current_platform
get_version
        
if
self
.
conditioned_profile_dir
:
            
return
self
.
conditioned_profile_copy
        
temp_download_dir
=
tempfile
.
mkdtemp
(
)
        
platform
=
get_current_platform
(
)
        
if
not
profile_scenario
:
            
profile_scenario
=
"
settled
"
        
version
=
get_version
(
app
)
        
try
:
            
cond_prof_target_dir
=
get_profile
(
                
temp_download_dir
                
platform
                
profile_scenario
                
repo
=
"
mozilla
-
central
"
                
version
=
version
                
retries
=
2
            
)
        
except
Exception
:
            
if
version
is
None
:
                
self
.
log
.
critical
(
"
Could
not
get
the
conditioned
profile
"
)
                
traceback
.
print_exc
(
)
                
raise
            
version
=
None
            
try
:
                
self
.
log
.
info
(
"
retrying
a
profile
with
no
version
specified
"
)
                
cond_prof_target_dir
=
get_profile
(
                    
temp_download_dir
                    
platform
                    
profile_scenario
                    
repo
=
"
mozilla
-
central
"
                    
version
=
version
                
)
            
except
Exception
:
                
self
.
log
.
critical
(
"
Could
not
get
the
conditioned
profile
"
)
                
traceback
.
print_exc
(
)
                
raise
        
self
.
conditioned_profile_dir
=
os
.
path
.
join
(
            
temp_download_dir
cond_prof_target_dir
        
)
        
if
not
os
.
path
.
exists
(
cond_prof_target_dir
)
:
            
self
.
log
.
critical
(
                
f
"
Can
'
t
find
target_dir
{
cond_prof_target_dir
}
from
get_profile
(
)
"
                
f
"
temp_download_dir
{
temp_download_dir
}
platform
{
platform
}
scenario
{
profile_scenario
}
"
            
)
            
raise
OSError
        
self
.
log
.
info
(
            
f
"
Original
self
.
conditioned_profile_dir
is
now
set
:
{
self
.
conditioned_profile_dir
}
"
        
)
        
return
self
.
conditioned_profile_copy
    
def
buildProfile
(
self
options
)
:
        
"
"
"
create
the
profile
and
add
optional
chrome
bits
and
files
if
requested
"
"
"
        
extensions
=
self
.
getExtensionsToInstall
(
options
)
        
tests_dir
=
os
.
path
.
dirname
(
os
.
path
.
dirname
(
SCRIPT_DIR
)
)
        
sandbox_allowlist_paths
=
[
tests_dir
]
+
options
.
sandboxReadWhitelist
        
if
platform
.
system
(
)
=
=
"
Linux
"
or
platform
.
system
(
)
in
(
            
"
Windows
"
            
"
Microsoft
"
        
)
:
            
sandbox_allowlist_paths
=
[
                
os
.
path
.
join
(
p
"
"
)
for
p
in
sandbox_allowlist_paths
            
]
        
if
options
.
conditionedProfile
:
            
if
options
.
profilePath
and
os
.
path
.
exists
(
options
.
profilePath
)
:
                
shutil
.
rmtree
(
options
.
profilePath
ignore_errors
=
True
)
            
options
.
profilePath
=
self
.
downloadConditionedProfile
(
"
full
"
options
.
app
)
            
try
:
                
os
.
remove
(
os
.
path
.
join
(
options
.
profilePath
"
key4
.
db
"
)
)
            
except
Exception
as
e
:
                
self
.
log
.
info
(
                    
"
Caught
exception
while
removing
key4
.
db
"
                    
f
"
during
setup
of
conditioned
profile
:
{
e
}
"
                
)
        
self
.
profile
=
Profile
(
            
profile
=
options
.
profilePath
            
addons
=
extensions
            
locations
=
self
.
locations
            
allowlistpaths
=
sandbox_allowlist_paths
        
)
        
options
.
profilePath
=
self
.
profile
.
profile
        
manifest
=
self
.
addChromeToProfile
(
options
)
        
self
.
copyExtraFilesToProfile
(
options
)
        
certificateStatus
=
self
.
fillCertificateDB
(
options
)
        
if
certificateStatus
:
            
self
.
log
.
error
(
                
"
TEST
-
UNEXPECTED
-
FAIL
|
runtests
.
py
|
Certificate
integration
failed
"
            
)
            
return
None
        
self
.
merge_base_profiles
(
options
"
mochitest
"
)
        
prefs
=
{
            
"
remote
.
log
.
level
"
:
"
Trace
"
            
"
gfx
.
font_rendering
.
fallback
.
async
"
:
False
        
}
        
test_timeout
=
None
        
if
options
.
flavor
=
=
"
browser
"
:
            
if
options
.
timeout
:
                
test_timeout
=
options
.
timeout
            
elif
mozinfo
.
info
[
"
asan
"
]
or
mozinfo
.
info
[
"
debug
"
]
:
                
self
.
log
.
info
(
                    
"
Increasing
default
timeout
to
90
seconds
(
asan
or
debug
)
"
                
)
                
test_timeout
=
90
            
elif
mozinfo
.
info
[
"
tsan
"
]
:
                
self
.
log
.
info
(
"
Increasing
default
timeout
to
120
seconds
(
tsan
)
"
)
                
test_timeout
=
120
            
else
:
                
test_timeout
=
45
        
elif
options
.
flavor
in
(
"
a11y
"
"
chrome
"
)
:
            
test_timeout
=
45
        
chaos_mode_features
=
getattr
(
options
"
chaosModeFeatures
"
None
)
        
if
chaos_mode_features
and
test_timeout
:
            
test_timeout
*
=
2
            
self
.
log
.
info
(
                
f
"
Increasing
default
timeout
to
{
test_timeout
}
seconds
(
chaos
mode
)
"
            
)
        
if
chaos_mode_features
and
self
.
deferChaosMode
:
            
prefs
[
"
mochitest
.
chaosModeFeatures
"
]
=
chaos_mode_features
        
if
test_timeout
:
            
prefs
[
"
testing
.
browserTestHarness
.
timeout
"
]
=
test_timeout
        
if
getattr
(
self
"
testRootAbs
"
None
)
:
            
prefs
[
"
mochitest
.
testRoot
"
]
=
self
.
testRootAbs
        
if
options
.
useTestMediaDevices
:
            
prefs
[
"
media
.
audio_loopback_dev
"
]
=
self
.
mediaDevices
[
"
audio
"
]
[
"
name
"
]
            
prefs
[
"
media
.
video_loopback_dev
"
]
=
self
.
mediaDevices
[
"
video
"
]
[
"
name
"
]
            
prefs
[
"
media
.
cubeb
.
output_device
"
]
=
self
.
mediaDevices
[
"
speaker
"
]
[
"
name
"
]
            
prefs
[
"
media
.
volume_scale
"
]
=
"
1
.
0
"
            
self
.
gstForV4l2loopbackProcess
=
self
.
mediaDevices
[
"
video
"
]
[
"
process
"
]
        
self
.
profile
.
set_preferences
(
prefs
)
        
self
.
profile
.
set_preferences
(
self
.
extraPrefs
)
        
return
manifest
    
def
getGMPPluginPath
(
self
options
)
:
        
if
options
.
gmp_path
:
            
return
options
.
gmp_path
        
gmp_parentdirs
=
[
            
options
.
xrePath
            
os
.
path
.
join
(
self
.
profile
.
profile
"
plugins
"
)
        
]
        
gmp_subdirs
=
[
            
os
.
path
.
join
(
"
gmp
-
fake
"
"
1
.
0
"
)
            
os
.
path
.
join
(
"
gmp
-
fakeopenh264
"
"
1
.
0
"
)
            
os
.
path
.
join
(
"
gmp
-
clearkey
"
"
0
.
1
"
)
        
]
        
gmp_paths
=
[
            
os
.
path
.
join
(
parent
sub
)
            
for
parent
in
gmp_parentdirs
            
for
sub
in
gmp_subdirs
            
if
os
.
path
.
isdir
(
os
.
path
.
join
(
parent
sub
)
)
        
]
        
if
not
gmp_paths
:
            
raise
OSError
(
"
Could
not
find
test
gmp
plugins
"
)
        
return
os
.
pathsep
.
join
(
gmp_paths
)
    
def
cleanup
(
self
options
final
=
False
)
:
        
"
"
"
remove
temporary
files
profile
and
virtual
audio
input
device
"
"
"
        
if
hasattr
(
self
"
manifest
"
)
and
self
.
manifest
is
not
None
:
            
if
os
.
path
.
exists
(
self
.
manifest
)
:
                
os
.
remove
(
self
.
manifest
)
        
if
hasattr
(
self
"
profile
"
)
:
            
del
self
.
profile
        
if
hasattr
(
self
"
extraTestsDirs
"
)
:
            
for
d
in
self
.
extraTestsDirs
:
                
if
os
.
path
.
exists
(
d
)
:
                    
shutil
.
rmtree
(
d
)
        
if
options
.
pidFile
!
=
"
"
and
os
.
path
.
exists
(
options
.
pidFile
)
:
            
try
:
                
os
.
remove
(
options
.
pidFile
)
                
if
os
.
path
.
exists
(
options
.
pidFile
+
"
.
xpcshell
.
pid
"
)
:
                    
os
.
remove
(
options
.
pidFile
+
"
.
xpcshell
.
pid
"
)
            
except
Exception
:
                
self
.
log
.
warning
(
                    
f
"
cleaning
up
pidfile
'
{
options
.
pidFile
}
'
was
unsuccessful
from
the
test
harness
"
                
)
        
options
.
manifestFile
=
None
        
if
hasattr
(
self
"
virtualDeviceIdList
"
)
:
            
pactl
=
which
(
"
pactl
"
)
            
if
not
pactl
:
                
self
.
log
.
error
(
"
Could
not
find
pactl
on
system
"
)
                
return
None
            
for
id
in
self
.
virtualDeviceIdList
:
                
try
:
                    
subprocess
.
check_call
(
[
pactl
"
unload
-
module
"
str
(
id
)
]
)
                
except
subprocess
.
CalledProcessError
:
                    
self
.
log
.
error
(
f
"
Could
not
remove
pulse
module
with
id
{
id
}
"
)
                    
return
None
            
self
.
virtualDeviceIdList
=
[
]
        
if
hasattr
(
self
"
virtualAudioNodeIdList
"
)
:
            
for
id
in
self
.
virtualAudioNodeIdList
:
                
try
:
                    
subprocess
.
check_output
(
[
"
pw
-
cli
"
"
destroy
"
str
(
id
)
]
)
                
except
(
OSError
subprocess
.
CalledProcessError
)
:
                    
self
.
log
.
error
(
f
"
Could
not
destroy
pipewire
node
with
id
{
id
}
"
)
            
self
.
virtualAudioNodeIdList
=
[
]
    
def
dumpScreen
(
self
utilityPath
)
:
        
if
self
.
message_logger
.
retry_mode
:
            
self
.
log
.
info
(
                
"
Not
taking
screenshot
here
:
screenshot
will
be
taken
on
retry
if
the
test
still
fails
"
            
)
            
return
        
if
self
.
haveDumpedScreen
:
            
self
.
log
.
info
(
                
"
Not
taking
screenshot
here
:
see
the
one
that
was
previously
logged
"
            
)
            
return
        
self
.
haveDumpedScreen
=
True
        
pid
=
self
.
appPid
if
mozinfo
.
isMac
else
None
        
if
pid
:
            
try
:
                
os
.
kill
(
pid
signal
.
SIGSTOP
)
            
except
OSError
:
                
pid
=
None
        
try
:
            
dump_screen
(
utilityPath
self
.
log
)
        
finally
:
            
if
pid
:
                
try
:
                    
os
.
kill
(
pid
signal
.
SIGCONT
)
                
except
OSError
:
                    
pass
    
def
killAndGetStack
(
self
processPID
utilityPath
debuggerInfo
dump_screen
=
False
)
:
        
"
"
"
        
Kill
the
process
preferrably
in
a
way
that
gets
us
a
stack
trace
.
        
Also
attempts
to
obtain
a
screenshot
before
killing
the
process
        
if
specified
.
        
"
"
"
        
self
.
log
.
info
(
f
"
Killing
process
:
{
processPID
}
"
)
        
if
dump_screen
:
            
self
.
dumpScreen
(
utilityPath
)
        
if
mozinfo
.
info
.
get
(
"
crashreporter
"
True
)
and
not
debuggerInfo
:
            
try
:
                
minidump_path
=
os
.
path
.
join
(
self
.
profile
.
profile
"
minidumps
"
)
                
mozcrash
.
kill_and_get_minidump
(
processPID
minidump_path
utilityPath
)
            
except
OSError
:
                
self
.
log
.
info
(
"
Can
'
t
trigger
Breakpad
process
no
longer
exists
"
)
            
return
        
self
.
log
.
info
(
"
Can
'
t
trigger
Breakpad
just
killing
process
"
)
        
killPid
(
processPID
self
.
log
)
    
def
extract_child_pids
(
self
process_log
parent_pid
=
None
)
:
        
"
"
"
Parses
the
given
log
file
for
the
pids
of
any
processes
launched
by
        
the
main
process
and
returns
them
as
a
list
.
        
If
parent_pid
is
provided
and
psutil
is
available
returns
children
of
        
parent_pid
according
to
psutil
.
        
"
"
"
        
rv
=
[
]
        
if
parent_pid
and
HAVE_PSUTIL
:
            
self
.
log
.
info
(
"
Determining
child
pids
from
psutil
.
.
.
"
)
            
try
:
                
rv
=
[
p
.
pid
for
p
in
psutil
.
Process
(
parent_pid
)
.
children
(
)
]
                
self
.
log
.
info
(
str
(
rv
)
)
            
except
psutil
.
NoSuchProcess
:
                
self
.
log
.
warning
(
f
"
Failed
to
lookup
children
of
pid
{
parent_pid
}
"
)
        
rv
=
set
(
rv
)
        
pid_re
=
re
.
compile
(
r
"
=
=
>
process
\
d
+
launched
child
process
(
\
d
+
)
"
)
        
with
open
(
process_log
)
as
fd
:
            
for
line
in
fd
:
                
self
.
log
.
info
(
line
.
rstrip
(
)
)
                
m
=
pid_re
.
search
(
line
)
                
if
m
:
                    
rv
.
add
(
int
(
m
.
group
(
1
)
)
)
        
return
rv
    
def
checkForZombies
(
self
processLog
utilityPath
debuggerInfo
)
:
        
"
"
"
Look
for
hung
processes
"
"
"
        
if
not
os
.
path
.
exists
(
processLog
)
:
            
self
.
log
.
info
(
f
"
Automation
Error
:
PID
log
not
found
:
{
processLog
}
"
)
            
return
True
        
self
.
log
.
info
(
f
"
zombiecheck
|
Reading
PID
log
:
{
processLog
}
"
)
        
processList
=
self
.
extract_child_pids
(
processLog
)
        
foundZombie
=
False
        
for
processPID
in
processList
:
            
self
.
log
.
info
(
                
f
"
zombiecheck
|
Checking
for
orphan
process
with
PID
:
{
processPID
}
"
            
)
            
if
isPidAlive
(
processPID
)
:
                
foundZombie
=
True
                
self
.
log
.
error
(
                    
"
TEST
-
UNEXPECTED
-
FAIL
|
zombiecheck
|
child
process
"
                    
f
"
{
processPID
}
still
alive
after
shutdown
"
                
)
                
self
.
killAndGetStack
(
                    
processPID
utilityPath
debuggerInfo
dump_screen
=
not
debuggerInfo
                
)
        
return
foundZombie
    
def
checkForRunningBrowsers
(
self
)
:
        
firefoxes
=
"
"
        
if
HAVE_PSUTIL
:
            
attrs
=
[
"
pid
"
"
ppid
"
"
name
"
"
cmdline
"
"
username
"
]
            
for
proc
in
psutil
.
process_iter
(
)
:
                
try
:
                    
if
"
firefox
"
in
proc
.
name
(
)
:
                        
firefoxes
=
f
"
{
firefoxes
}
{
proc
.
as_dict
(
attrs
=
attrs
)
}
\
n
"
                
except
Exception
:
                    
continue
        
if
len
(
firefoxes
)
>
0
:
            
self
.
log
.
warning
(
"
Found
'
firefox
'
running
before
starting
test
browser
!
"
)
            
self
.
log
.
warning
(
firefoxes
)
    
def
runApp
(
        
self
        
testUrl
        
env
        
app
        
profile
        
extraArgs
        
utilityPath
        
debuggerInfo
=
None
        
valgrindPath
=
None
        
valgrindArgs
=
None
        
valgrindSuppFiles
=
None
        
symbolsPath
=
None
        
timeout
=
-
1
        
detectShutdownLeaks
=
False
        
screenshotOnFail
=
False
        
bisectChunk
=
None
        
restartAfterFailure
=
False
        
marionette_args
=
None
        
e10s
=
True
        
runFailures
=
False
        
crashAsPass
=
False
        
currentManifest
=
None
    
)
:
        
"
"
"
        
Run
the
app
log
the
duration
it
took
to
execute
return
the
status
code
.
        
Kills
the
app
if
it
runs
for
longer
than
|
maxTime
|
seconds
or
outputs
nothing
        
for
|
timeout
|
seconds
.
        
"
"
"
        
assert
not
(
valgrindPath
and
debuggerInfo
)
        
interactive
=
False
        
debug_args
=
None
        
if
debuggerInfo
:
            
interactive
=
debuggerInfo
.
interactive
            
debug_args
=
[
debuggerInfo
.
path
]
+
debuggerInfo
.
args
        
if
valgrindPath
:
            
interactive
=
False
            
valgrindArgs_split
=
(
                
[
]
if
valgrindArgs
is
None
else
shlex
.
split
(
valgrindArgs
)
            
)
            
valgrindSuppFiles_final
=
[
]
            
if
valgrindSuppFiles
is
not
None
:
                
valgrindSuppFiles_final
=
[
                    
"
-
-
suppressions
=
"
+
path
for
path
in
valgrindSuppFiles
.
split
(
"
"
)
                
]
            
debug_args
=
(
                
[
valgrindPath
]
                
+
mozdebug
.
get_default_valgrind_args
(
)
                
+
valgrindArgs_split
                
+
valgrindSuppFiles_final
            
)
        
if
timeout
=
=
-
1
:
            
timeout
=
self
.
DEFAULT_TIMEOUT
        
if
valgrindPath
:
            
self
.
log
.
info
(
                
"
runtests
.
py
|
Running
on
Valgrind
.
"
                
+
f
"
Using
timeout
of
{
timeout
}
seconds
.
"
            
)
        
env
=
env
.
copy
(
)
        
marionette_exception
=
None
        
temp_file_paths
=
[
]
        
try
:
            
tmpfd
processLog
=
tempfile
.
mkstemp
(
suffix
=
"
pidlog
"
)
            
os
.
close
(
tmpfd
)
            
env
[
"
MOZ_PROCESS_LOG
"
]
=
processLog
            
if
debuggerInfo
:
                
timeout
=
None
                
signal
.
signal
(
signal
.
SIGINT
lambda
sigid
frame
:
None
)
            
cmd
=
os
.
path
.
abspath
(
app
)
            
args
=
list
(
extraArgs
)
            
args
.
append
(
"
-
marionette
"
)
            
env
[
"
MOZ_REMOTE_ALLOW_SYSTEM_ACCESS
"
]
=
"
1
"
            
args
.
append
(
"
-
foreground
"
)
            
self
.
start_script_kwargs
[
"
testUrl
"
]
=
testUrl
or
"
about
:
blank
"
            
env
[
"
MOZ_LOG
"
]
=
(
                
env
[
"
MOZ_LOG
"
]
+
"
"
if
env
.
get
(
"
MOZ_LOG
"
)
else
"
"
            
)
+
"
SlowChromeEvent
:
3
"
            
if
detectShutdownLeaks
:
                
env
[
"
MOZ_LOG
"
]
=
(
                    
env
[
"
MOZ_LOG
"
]
+
"
"
if
env
.
get
(
"
MOZ_LOG
"
)
else
"
"
                
)
+
"
DocShellAndDOMWindowLeak
:
3
"
                
shutdownLeaks
=
ShutdownLeaks
(
self
.
log
)
            
else
:
                
shutdownLeaks
=
None
            
if
mozinfo
.
info
[
"
asan
"
]
and
mozinfo
.
isLinux
and
mozinfo
.
bits
=
=
64
:
                
lsanLeaks
=
LSANLeaks
(
self
.
log
)
            
else
:
                
lsanLeaks
=
None
            
if
mozinfo
.
info
[
"
tsan
"
]
and
mozinfo
.
isLinux
and
mozinfo
.
bits
=
=
64
:
                
tsanErrors
=
TSANErrorParser
(
self
.
log
)
            
else
:
                
tsanErrors
=
None
            
assertionFailures
=
AssertionFailureParser
(
self
.
log
)
            
ubsanErrors
=
UBSanErrorParser
(
self
.
log
)
            
asanErrors
=
mozleak
.
ASanErrorParser
(
self
.
log
)
            
outputHandler
=
self
.
OutputHandler
(
                
harness
=
self
                
utilityPath
=
utilityPath
                
symbolsPath
=
symbolsPath
                
dump_screen_on_timeout
=
not
debuggerInfo
                
dump_screen_on_fail
=
screenshotOnFail
                
shutdownLeaks
=
shutdownLeaks
                
lsanLeaks
=
lsanLeaks
                
tsanErrors
=
tsanErrors
                
assertionFailures
=
assertionFailures
                
ubsanErrors
=
ubsanErrors
                
asanErrors
=
asanErrors
                
crashAsPass
=
crashAsPass
                
bisectChunk
=
bisectChunk
                
restartAfterFailure
=
restartAfterFailure
            
)
            
timed_out
=
False
            
def
timeoutHandler
(
)
:
                
nonlocal
timed_out
                
timed_out
=
True
                
browserProcessId
=
outputHandler
.
browserProcessId
                
self
.
handleTimeout
(
                    
timeout
                    
proc
                    
utilityPath
                    
debuggerInfo
                    
browserProcessId
                    
processLog
                    
symbolsPath
                
)
            
kp_kwargs
=
{
                
"
kill_on_timeout
"
:
False
                
"
cwd
"
:
SCRIPT_DIR
                
"
onTimeout
"
:
[
timeoutHandler
]
            
}
            
kp_kwargs
[
"
processOutputLine
"
]
=
[
outputHandler
]
            
self
.
checkForRunningBrowsers
(
)
            
self
.
lastTestSeen
=
self
.
test_name
            
self
.
lastTestFinished
=
False
            
self
.
lastManifest
=
currentManifest
            
startTime
=
datetime
.
now
(
)
            
runner_cls
=
mozrunner
.
runners
.
get
(
                
mozinfo
.
info
.
get
(
"
appname
"
"
firefox
"
)
mozrunner
.
Runner
            
)
            
runner
=
runner_cls
(
                
profile
=
self
.
profile
                
binary
=
cmd
                
cmdargs
=
args
                
env
=
env
                
process_class
=
mozprocess
.
ProcessHandlerMixin
                
process_args
=
kp_kwargs
            
)
            
marionette_port
=
(
                
marionette_args
.
get
(
"
port
"
2828
)
if
marionette_args
else
2828
            
)
            
if
_port_in_use
(
marionette_port
)
:
                
new_port
=
self
.
findFreePort
(
socket
.
SOCK_STREAM
)
                
self
.
log
.
info
(
                    
f
"
Marionette
port
{
marionette_port
}
already
in
use
"
                    
f
"
falling
back
to
port
{
new_port
}
"
                
)
                
marionette_port
=
new_port
                
if
marionette_args
is
None
:
                    
marionette_args
=
{
}
                
marionette_args
[
"
port
"
]
=
new_port
                
self
.
profile
.
set_preferences
(
{
"
marionette
.
port
"
:
new_port
}
)
            
try
:
                
runner
.
start
(
                    
debug_args
=
debug_args
                    
interactive
=
interactive
                    
outputTimeout
=
timeout
                
)
                
proc
=
runner
.
process_handler
                
self
.
appPid
=
proc
.
pid
                
self
.
log
.
info
(
f
"
runtests
.
py
|
Application
pid
:
{
proc
.
pid
}
"
)
                
gecko_id
=
f
"
GECKO
(
{
proc
.
pid
}
)
"
                
self
.
log
.
process_start
(
gecko_id
)
                
self
.
message_logger
.
gecko_id
=
gecko_id
            
except
PermissionError
:
                
return
TBPL_RETRY
"
Failure
to
launch
browser
"
            
except
Exception
as
e
:
                
raise
e
            
try
:
                
marionette_args
=
marionette_args
or
{
}
                
self
.
marionette
=
Marionette
(
*
*
marionette_args
)
                
self
.
marionette
.
start_session
(
)
                
addons
=
Addons
(
self
.
marionette
)
                
if
self
.
staged_addons
:
                    
for
addon_path
in
self
.
staged_addons
:
                        
if
not
os
.
path
.
isdir
(
addon_path
)
:
                            
self
.
log
.
error
(
                                
f
"
TEST
-
UNEXPECTED
-
FAIL
|
invalid
setup
:
missing
extension
at
{
addon_path
}
"
                            
)
                            
return
1
self
.
lastTestSeen
                        
temp_addon_path
=
create_zip
(
addon_path
)
                        
temp_file_paths
.
append
(
temp_addon_path
)
                        
addons
.
install
(
temp_addon_path
)
                
self
.
execute_start_script
(
)
                
self
.
marionette
.
delete_session
(
)
                
del
self
.
marionette
            
except
OSError
as
e
:
                
marionette_exception
=
e
            
self
.
log
.
info
(
"
runtests
.
py
|
Waiting
for
browser
.
.
.
"
)
            
status
=
proc
.
wait
(
)
            
self
.
appPid
=
None
            
if
status
is
None
:
                
self
.
log
.
warning
(
                    
"
runtests
.
py
|
Failed
to
get
app
exit
code
-
running
/
crashed
?
"
                
)
                
status
=
0
            
exit_code
=
status
            
self
.
log
.
process_exit
(
"
Main
app
process
"
status
)
            
runner
.
process_handler
=
None
            
if
not
status
and
self
.
message_logger
.
is_test_running
:
                
if
self
.
message_logger
.
retry_mode
:
                    
self
.
failedTests
.
add
(
self
.
lastTestSeen
)
                    
expected
=
"
FAIL
"
                
else
:
                    
expected
=
"
PASS
"
                
message
=
{
                    
"
action
"
:
"
test_end
"
                    
"
status
"
:
"
FAIL
"
                    
"
expected
"
:
expected
                    
"
thread
"
:
None
                    
"
pid
"
:
None
                    
"
source
"
:
"
mochitest
"
                    
"
time
"
:
int
(
time
.
time
(
)
*
1000
)
                    
"
test
"
:
self
.
lastTestSeen
                    
"
message
"
:
"
Application
shut
down
(
without
crashing
)
in
the
middle
of
a
test
!
"
                
}
                
self
.
message_logger
.
process_message
(
message
)
            
outputHandler
.
finish
(
)
            
if
status
:
                
status
=
1
                
self
.
message_logger
.
dump_buffered
(
)
                
msg
=
f
"
application
terminated
with
exit
code
{
exit_code
}
"
                
if
crashAsPass
and
self
.
message_logger
.
is_test_running
:
                    
message
=
{
                        
"
action
"
:
"
test_end
"
                        
"
status
"
:
"
CRASH
"
                        
"
expected
"
:
"
CRASH
"
                        
"
thread
"
:
None
                        
"
pid
"
:
None
                        
"
source
"
:
"
mochitest
"
                        
"
time
"
:
int
(
time
.
time
(
)
*
1000
)
                        
"
test
"
:
self
.
lastTestSeen
                        
"
message
"
:
msg
                    
}
                    
key
=
message
[
"
test
"
]
.
split
(
"
"
)
[
0
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
                    
if
key
not
in
self
.
expectedError
:
                        
self
.
expectedError
[
key
]
=
message
.
get
(
                            
"
message
"
message
[
"
message
"
]
                        
)
.
strip
(
)
                    
self
.
message_logger
.
process_message
(
message
)
            
else
:
                
self
.
log
.
info
(
"
runtests
.
py
|
Main
app
process
exited
normally
"
)
            
self
.
log
.
info
(
                
f
"
runtests
.
py
|
Application
ran
for
:
{
str
(
datetime
.
now
(
)
-
startTime
)
}
"
            
)
            
zombieProcesses
=
self
.
checkForZombies
(
                
processLog
utilityPath
debuggerInfo
            
)
            
quiet
=
False
            
if
crashAsPass
:
                
quiet
=
True
            
minidump_path
=
os
.
path
.
join
(
self
.
profile
.
profile
"
minidumps
"
)
            
crash_count
=
mozcrash
.
log_crashes
(
                
self
.
log
                
minidump_path
                
symbolsPath
                
test
=
self
.
lastTestSeen
                
quiet
=
quiet
                
group
=
currentManifest
            
)
            
expected
=
None
            
if
crashAsPass
:
                
if
self
.
message_logger
.
is_test_running
:
                    
expected
=
"
CRASH
"
                
status
=
0
            
elif
crash_count
or
zombieProcesses
or
status
:
                
if
self
.
message_logger
.
is_test_running
:
                    
expected
=
"
PASS
"
                
elif
status
and
not
crash_count
and
not
timed_out
:
                    
self
.
log
.
error
(
                        
f
"
TEST
-
UNEXPECTED
-
FAIL
|
{
self
.
lastTestSeen
}
|
"
                        
f
"
application
terminated
with
exit
code
{
exit_code
}
"
                    
)
                
status
=
1
            
if
expected
:
                
message
=
{
                    
"
action
"
:
"
test_end
"
                    
"
status
"
:
"
CRASH
"
                    
"
expected
"
:
expected
                    
"
thread
"
:
None
                    
"
pid
"
:
None
                    
"
source
"
:
"
mochitest
"
                    
"
time
"
:
int
(
time
.
time
(
)
*
1000
)
                    
"
test
"
:
self
.
lastTestSeen
                    
"
message
"
:
f
"
application
terminated
with
exit
code
{
exit_code
}
"
                
}
                
key
=
message
[
"
test
"
]
.
split
(
"
"
)
[
0
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
                
if
key
not
in
self
.
expectedError
:
                    
self
.
expectedError
[
key
]
=
message
.
get
(
                        
"
message
"
message
[
"
message
"
]
                    
)
.
strip
(
)
                
self
.
message_logger
.
process_message
(
message
)
        
finally
:
            
if
os
.
path
.
exists
(
processLog
)
:
                
os
.
remove
(
processLog
)
            
for
p
in
temp_file_paths
:
                
os
.
remove
(
p
)
        
if
marionette_exception
is
not
None
:
            
raise
marionette_exception
        
return
status
self
.
lastTestSeen
    
def
initializeLooping
(
self
options
)
:
        
"
"
"
        
This
method
is
used
to
clear
the
contents
before
each
run
of
for
loop
.
        
This
method
is
used
for
-
-
run
-
by
-
dir
and
-
-
bisect
-
chunk
.
        
"
"
"
        
if
options
.
conditionedProfile
:
            
if
options
.
profilePath
and
os
.
path
.
exists
(
options
.
profilePath
)
:
                
shutil
.
rmtree
(
options
.
profilePath
ignore_errors
=
True
)
                
if
options
.
manifestFile
and
os
.
path
.
exists
(
options
.
manifestFile
)
:
                    
os
.
remove
(
options
.
manifestFile
)
        
self
.
expectedError
.
clear
(
)
        
self
.
result
.
clear
(
)
        
options
.
manifestFile
=
None
        
if
(
            
not
options
.
runByManifest
            
or
options
.
restartAfterFailure
            
or
options
.
restartBetweenTests
        
)
:
            
options
.
profilePath
=
None
    
def
initializeVirtualAudioDevices
(
self
)
:
        
"
"
"
        
Configure
the
system
to
have
a
number
of
virtual
audio
devices
:
        
2
output
devices
and
        
4
input
devices
that
each
produce
a
tone
at
a
particular
frequency
.
        
This
method
is
only
currently
implemented
for
Linux
.
        
"
"
"
        
if
not
mozinfo
.
isLinux
:
            
return
        
INPUT_DEVICES_COUNT
=
4
        
DEVICES_BASE_FREQUENCY
=
110
        
output_devices
=
[
            
{
"
name
"
:
"
null
-
44100
"
"
description
"
:
"
44100Hz
Null
Output
"
"
rate
"
:
44100
}
            
{
"
name
"
:
"
null
-
48000
"
"
description
"
:
"
48000Hz
Null
Output
"
"
rate
"
:
48000
}
        
]
        
input_devices
=
[
]
        
for
i
in
range
(
1
INPUT_DEVICES_COUNT
+
1
)
:
            
freq
=
i
*
DEVICES_BASE_FREQUENCY
            
input_devices
.
append
(
{
                
"
name
"
:
f
"
sine
-
{
freq
}
"
                
"
description
"
:
f
"
{
freq
}
Hz
Sine
Source
"
                
"
frequency
"
:
freq
            
}
)
        
pactl
=
which
(
"
pactl
"
)
        
if
not
pactl
:
            
self
.
log
.
error
(
"
Could
not
find
pactl
on
system
"
)
            
return
        
o
=
subprocess
.
check_output
(
[
pactl
"
info
"
]
)
        
if
b
"
PipeWire
"
in
o
:
            
self
.
initializeVirtualAudioDevicesPipeWire
(
input_devices
output_devices
)
        
else
:
            
self
.
initializeVirtualAudioDevicesPulseAudio
(
                
pactl
input_devices
output_devices
            
)
    
def
initializeVirtualAudioDevicesPipeWire
(
self
input_devices
output_devices
)
:
        
required_commands
=
[
"
pw
-
cli
"
"
pw
-
dump
"
]
        
for
command
in
required_commands
:
            
cmd
=
which
(
command
)
            
if
not
cmd
:
                
self
.
log
.
error
(
f
"
Could
not
find
required
program
{
command
}
on
system
"
)
                
return
        
for
device
in
output_devices
:
            
cmd
=
[
"
pw
-
cli
"
"
create
-
node
"
"
adapter
"
]
            
device_spec
=
[
                
(
                    
"
{
{
factory
.
name
=
support
.
null
-
audio
-
sink
"
                    
'
node
.
name
=
"
{
}
"
'
                    
'
node
.
description
=
"
{
}
"
'
                    
"
media
.
class
=
Audio
/
Sink
"
                    
"
object
.
linger
=
true
"
                    
"
audio
.
position
=
[
FL
FR
]
"
                    
"
monitor
.
channel
-
volumes
=
true
"
                    
"
audio
.
rate
=
{
}
}
}
"
.
format
(
                        
device
[
"
name
"
]
device
[
"
description
"
]
device
[
"
rate
"
]
                    
)
                
)
            
]
            
subprocess
.
check_output
(
cmd
+
device_spec
)
        
for
device
in
input_devices
:
            
cmd
=
[
"
pw
-
cli
"
"
create
-
node
"
"
adapter
"
]
            
device_spec
=
[
                
(
                    
"
{
{
factory
.
name
=
audiotestsrc
"
                    
'
node
.
name
=
"
{
}
"
'
                    
'
node
.
description
=
"
{
}
"
'
                    
"
media
.
class
=
Audio
/
Source
"
                    
"
object
.
linger
=
true
"
                    
"
node
.
param
.
Props
=
{
{
frequency
:
{
}
}
}
}
}
"
.
format
(
                        
device
[
"
name
"
]
device
[
"
description
"
]
device
[
"
frequency
"
]
                    
)
                
)
            
]
            
subprocess
.
check_output
(
cmd
+
device_spec
)
        
virtual_node_ids
=
[
]
        
cmd
=
[
"
pw
-
dump
"
"
Node
"
]
        
try
:
            
nodes
=
json
.
loads
(
subprocess
.
check_output
(
cmd
)
)
        
except
json
.
JSONDecodeError
as
e
:
            
print
(
e
str
(
cmd
)
)
            
sys
.
exit
(
1
)
        
for
node
in
nodes
:
            
name
=
node
[
"
info
"
]
[
"
props
"
]
[
"
node
.
name
"
]
            
if
"
null
-
"
in
name
or
"
sine
-
"
in
name
:
                
virtual_node_ids
.
append
(
node
[
"
info
"
]
[
"
props
"
]
[
"
object
.
id
"
]
)
        
self
.
virtualAudioNodeIdList
=
virtual_node_ids
    
def
initializeVirtualAudioDevicesPulseAudio
(
        
self
pactl
input_devices
output_devices
    
)
:
        
def
getModuleIds
(
moduleName
)
:
            
o
=
subprocess
.
check_output
(
[
pactl
"
list
"
"
modules
"
"
short
"
]
)
            
list
=
[
]
            
for
input
in
o
.
splitlines
(
)
:
                
device
=
input
.
decode
(
)
.
split
(
"
\
t
"
)
                
if
device
[
1
]
=
=
moduleName
:
                    
list
.
append
(
int
(
device
[
0
]
)
)
            
return
list
        
outputDeviceIdList
=
getModuleIds
(
"
module
-
null
-
sink
"
)
        
inputDeviceIdList
=
getModuleIds
(
"
module
-
sine
-
source
"
)
        
if
len
(
outputDeviceIdList
)
=
=
len
(
output_devices
)
and
len
(
            
inputDeviceIdList
        
)
=
=
len
(
input_devices
)
:
            
self
.
virtualDeviceIdList
=
outputDeviceIdList
+
inputDeviceIdList
            
return
        
else
:
            
for
id
in
outputDeviceIdList
+
inputDeviceIdList
:
                
try
:
                    
subprocess
.
check_call
(
[
pactl
"
unload
-
module
"
str
(
id
)
]
)
                
except
subprocess
.
CalledProcessError
:
                    
log
.
error
(
f
"
Could
not
remove
pulse
module
with
id
{
id
}
"
)
                    
return
None
        
idList
=
[
]
        
command
=
[
pactl
"
load
-
module
"
"
module
-
null
-
sink
"
]
        
for
device
in
output_devices
:
            
try
:
                
o
=
subprocess
.
check_output
(
                    
command
                    
+
[
                        
"
rate
=
{
}
"
.
format
(
device
[
"
rate
"
]
)
                        
"
sink_name
=
'
\
"
{
}
\
"
'
"
.
format
(
device
[
"
name
"
]
)
                        
"
sink_properties
=
'
device
.
description
=
\
"
{
}
\
"
'
"
.
format
(
                            
device
[
"
description
"
]
                        
)
                    
]
                
)
                
idList
.
append
(
int
(
o
)
)
            
except
subprocess
.
CalledProcessError
:
                
self
.
log
.
error
(
                    
"
Could
not
load
module
-
null
-
sink
at
rate
=
{
}
"
.
format
(
device
[
"
rate
"
]
)
                
)
        
command
=
[
pactl
"
load
-
module
"
"
module
-
sine
-
source
"
"
rate
=
44100
"
]
        
for
device
in
input_devices
:
            
complete_command
=
command
+
[
                
'
source_name
=
"
{
}
"
'
.
format
(
device
[
"
name
"
]
)
                
"
frequency
=
{
}
"
.
format
(
device
[
"
frequency
"
]
)
            
]
            
try
:
                
o
=
subprocess
.
check_output
(
complete_command
)
                
idList
.
append
(
int
(
o
)
)
            
except
subprocess
.
CalledProcessError
:
                
self
.
log
.
error
(
                    
"
Could
not
create
device
with
module
-
sine
-
source
(
freq
=
{
}
)
"
.
format
(
                        
device
[
"
frequency
"
]
                    
)
                
)
        
self
.
virtualDeviceIdList
=
idList
    
def
normalize_paths
(
self
paths
)
:
        
norm_paths
=
[
]
        
for
p
in
paths
:
            
abspath
=
os
.
path
.
abspath
(
os
.
path
.
join
(
self
.
oldcwd
p
)
)
            
if
abspath
.
startswith
(
self
.
testRootAbs
)
:
                
norm_paths
.
append
(
os
.
path
.
relpath
(
abspath
self
.
testRootAbs
)
)
            
else
:
                
norm_paths
.
append
(
p
)
        
return
norm_paths
    
def
notStartedTests
(
self
tests
)
:
        
"
"
"
Returns
the
tests
that
didn
'
t
start
or
[
]
if
none
of
the
tests
started
.
"
"
"
        
remaining
=
[
t
for
t
in
tests
if
t
not
in
self
.
tests_started
]
        
return
remaining
if
len
(
remaining
)
<
len
(
tests
)
else
[
]
    
def
runMochitests
(
self
options
testsToRun
manifestToFilter
=
None
)
:
        
"
This
is
a
base
method
for
calling
other
methods
in
this
class
for
-
-
bisect
-
chunk
.
"
        
bisect
=
bisection
.
Bisect
(
self
)
        
finished
=
False
        
status
=
0
        
result
=
0
        
bisection_log
=
0
        
retry
=
(
            
type
(
self
)
is
MochitestDesktop
            
and
os
.
environ
.
get
(
"
MOZ_AUTOMATION
"
)
is
not
None
            
and
not
(
options
.
verify
or
options
.
verify_fission
)
        
)
        
if
retry
:
            
self
.
message_logger
.
retry_mode
=
True
            
self
.
failedTests
=
set
(
)
            
allTests
=
list
(
testsToRun
)
        
while
not
finished
:
            
if
options
.
bisectChunk
:
                
testsToRun
=
bisect
.
pre_test
(
options
testsToRun
status
)
                
if
options
.
bisectChunk
!
=
"
default
"
and
not
bisection_log
:
                    
self
.
log
.
error
(
                        
"
TEST
-
UNEXPECTED
-
FAIL
|
Bisection
|
Please
ignore
repeats
"
                        
"
and
look
for
'
Bleedthrough
'
(
if
any
)
at
the
end
of
"
                        
"
the
failure
list
"
                    
)
                    
bisection_log
=
1
            
self
.
tests_started
=
set
(
)
            
if
options
.
restartBetweenTests
:
                
res
=
self
.
doTests
(
options
testsToRun
[
:
1
]
manifestToFilter
)
            
else
:
                
res
=
self
.
doTests
(
options
testsToRun
manifestToFilter
)
            
if
res
=
=
TBPL_RETRY
:
                
return
res
            
if
res
=
=
-
1
:
                
return
res
            
result
=
result
or
res
            
if
options
.
bisectChunk
:
                
status
=
bisect
.
post_test
(
options
self
.
expectedError
self
.
result
)
            
elif
options
.
restartAfterFailure
:
                
if
not
self
.
expectedError
:
                    
status
=
-
1
                
else
:
                    
firstFail
=
len
(
testsToRun
)
                    
for
key
in
self
.
expectedError
:
                        
full_key
=
[
x
for
x
in
testsToRun
if
key
in
x
]
                        
if
full_key
:
                            
firstFail
=
min
(
firstFail
testsToRun
.
index
(
full_key
[
0
]
)
)
                    
testsToRun
=
testsToRun
[
firstFail
+
1
:
]
                    
if
testsToRun
=
=
[
]
:
                        
status
=
-
1
            
elif
options
.
restartBetweenTests
:
                
testsToRun
=
testsToRun
[
1
:
]
                
if
not
testsToRun
:
                    
status
=
-
1
            
elif
retry
and
(
remaining
:
=
self
.
notStartedTests
(
testsToRun
)
)
:
                
testsToRun
=
remaining
            
else
:
                
status
=
-
1
            
if
status
=
=
-
1
:
                
finished
=
True
        
if
retry
:
            
self
.
message_logger
.
retry_mode
=
False
            
if
self
.
failedTests
:
                
self
.
countretry
+
=
len
(
self
.
failedTests
)
                
self
.
log
.
info
(
"
Retrying
tests
that
failed
during
initial
run
.
"
)
                
self
.
log
.
group_start
(
name
=
"
retry
"
)
                
if
options
.
restartBetweenTests
:
                    
res
=
0
                    
for
test
in
self
.
getActiveTests
(
options
)
:
                        
if
test
[
"
path
"
]
not
in
self
.
failedTests
:
                            
continue
                        
testRes
=
self
.
doTests
(
                            
options
{
test
[
"
path
"
]
}
manifestToFilter
                        
)
                        
if
testRes
=
=
TBPL_RETRY
:
                            
return
testRes
                        
res
=
res
or
testRes
                
else
:
                    
res
=
0
                    
retryTests
=
[
t
for
t
in
allTests
if
t
in
self
.
failedTests
]
                    
while
retryTests
:
                        
self
.
tests_started
=
set
(
)
                        
testRes
=
self
.
doTests
(
options
retryTests
manifestToFilter
)
                        
if
testRes
=
=
TBPL_RETRY
:
                            
return
testRes
                        
res
=
res
or
testRes
                        
retryTests
=
self
.
notStartedTests
(
retryTests
)
                
self
.
log
.
group_end
(
name
=
"
retry
"
)
                
if
res
=
=
TBPL_RETRY
:
                    
return
res
                
result
=
result
or
res
        
if
options
.
bisectChunk
and
options
.
bisectChunk
in
self
.
result
:
            
bisect
.
print_summary
(
)
        
return
result
    
def
groupTestsByScheme
(
self
tests
)
:
        
"
"
"
        
split
tests
into
groups
by
schemes
.
test
is
classified
as
http
if
        
no
scheme
specified
        
"
"
"
        
httpTests
=
[
]
        
httpsTests
=
[
]
        
for
test
in
tests
:
            
if
not
test
.
get
(
"
scheme
"
)
or
test
.
get
(
"
scheme
"
)
=
=
"
http
"
:
                
httpTests
.
append
(
test
)
            
elif
test
.
get
(
"
scheme
"
)
=
=
"
https
"
:
                
httpsTests
.
append
(
test
)
        
return
{
"
http
"
:
httpTests
"
https
"
:
httpsTests
}
    
def
getVerifiedTestPath
(
self
options
)
:
        
"
"
"
Returns
the
source
path
of
the
test
to
verify
.
test
-
verify
tasks
        
verify
one
test
per
harness
run
but
a
local
run
can
verify
several
        
e
.
g
.
a
whole
directory
and
its
verification
steps
then
run
them
        
together
:
this
returns
None
then
.
"
"
"
        
if
isinstance
(
options
.
manifestFile
TestManifest
)
:
            
paths
=
[
t
.
get
(
"
srcdir_relpath
"
)
for
t
in
options
.
manifestFile
.
tests
]
        
else
:
            
paths
=
options
.
test_paths
or
[
]
        
return
paths
[
0
]
if
len
(
paths
)
=
=
1
else
None
    
def
verifyTests
(
self
options
)
:
        
"
"
"
        
Support
-
-
verify
mode
:
Run
test
(
s
)
many
times
in
a
variety
of
        
configurations
/
environments
in
an
effort
to
find
intermittent
        
failures
.
        
"
"
"
        
VERIFY_REPEAT
=
10
        
VERIFY_REPEAT_SINGLE_BROWSER
=
5
        
CHAOS_MODE_FEATURES
=
0xFB
        
chaos_env
=
[
]
if
self
.
deferChaosMode
else
[
"
MOZ_CHAOSMODE
=
0xfb
"
]
        
def
step1
(
)
:
            
options
.
repeat
=
VERIFY_REPEAT
            
options
.
keep_open
=
False
            
options
.
runUntilFailure
=
True
            
options
.
profilePath
=
None
            
result
=
self
.
runTests
(
options
)
            
result
=
result
or
(
-
2
if
self
.
countfail
>
0
else
0
)
            
self
.
message_logger
.
finish
(
)
            
return
result
        
def
step2
(
)
:
            
options
.
repeat
=
0
            
options
.
keep_open
=
False
            
options
.
runUntilFailure
=
False
            
for
i
in
range
(
VERIFY_REPEAT_SINGLE_BROWSER
)
:
                
options
.
profilePath
=
None
                
result
=
self
.
runTests
(
options
)
                
result
=
result
or
(
-
2
if
self
.
countfail
>
0
else
0
)
                
self
.
message_logger
.
finish
(
)
                
if
result
!
=
0
:
                    
break
            
return
result
        
def
step3
(
)
:
            
options
.
repeat
=
VERIFY_REPEAT
            
options
.
keep_open
=
False
            
options
.
runUntilFailure
=
True
            
options
.
environment
.
extend
(
chaos_env
)
            
options
.
chaosModeFeatures
=
CHAOS_MODE_FEATURES
            
options
.
profilePath
=
None
            
result
=
self
.
runTests
(
options
)
            
for
var
in
chaos_env
:
                
options
.
environment
.
remove
(
var
)
            
options
.
chaosModeFeatures
=
None
            
result
=
result
or
(
-
2
if
self
.
countfail
>
0
else
0
)
            
self
.
message_logger
.
finish
(
)
            
return
result
        
def
step4
(
)
:
            
options
.
repeat
=
0
            
options
.
keep_open
=
False
            
options
.
runUntilFailure
=
False
            
options
.
environment
.
extend
(
chaos_env
)
            
options
.
chaosModeFeatures
=
CHAOS_MODE_FEATURES
            
for
i
in
range
(
VERIFY_REPEAT_SINGLE_BROWSER
)
:
                
options
.
profilePath
=
None
                
result
=
self
.
runTests
(
options
)
                
result
=
result
or
(
-
2
if
self
.
countfail
>
0
else
0
)
                
self
.
message_logger
.
finish
(
)
                
if
result
!
=
0
:
                    
break
            
for
var
in
chaos_env
:
                
options
.
environment
.
remove
(
var
)
            
options
.
chaosModeFeatures
=
None
            
return
result
        
def
fission_step
(
fission_pref
)
:
            
if
fission_pref
not
in
options
.
extraPrefs
:
                
options
.
extraPrefs
.
append
(
fission_pref
)
            
options
.
keep_open
=
False
            
options
.
runUntilFailure
=
True
            
options
.
profilePath
=
None
            
result
=
self
.
runTests
(
options
)
            
result
=
result
or
(
-
2
if
self
.
countfail
>
0
else
0
)
            
self
.
message_logger
.
finish
(
)
            
return
result
        
def
fission_step1
(
)
:
            
return
fission_step
(
"
fission
.
autostart
=
false
"
)
        
def
fission_step2
(
)
:
            
return
fission_step
(
"
fission
.
autostart
=
true
"
)
        
if
options
.
verify_fission
:
            
steps
=
[
                
(
"
no
fission
"
"
1
.
Run
each
test
without
fission
.
"
fission_step1
)
                
(
"
fission
"
"
2
.
Run
each
test
with
fission
.
"
fission_step2
)
            
]
        
else
:
            
steps
=
[
                
(
                    
"
repeat
"
                    
f
"
1
.
Run
each
test
{
VERIFY_REPEAT
}
times
in
one
browser
.
"
                    
step1
                
)
                
(
                    
"
standalone
"
                    
f
"
2
.
Run
each
test
{
VERIFY_REPEAT_SINGLE_BROWSER
}
times
in
a
new
browser
each
time
.
"
                    
step2
                
)
                
(
                    
"
repeat
"
                    
f
"
3
.
Run
each
test
{
VERIFY_REPEAT
}
times
in
one
browser
in
chaos
mode
.
"
                    
step3
                
)
                
(
                    
"
standalone
"
                    
f
"
4
.
Run
each
test
{
VERIFY_REPEAT_SINGLE_BROWSER
}
times
in
a
new
browser
each
time
in
chaos
mode
.
"
                    
step4
                
)
            
]
        
def
_match_skip_if
(
value
*
*
values
)
:
            
return
any
(
parse
(
e
strict
=
True
*
*
values
)
for
e
in
value
.
splitlines
(
)
if
e
)
        
def
_must_not_repeat
(
test
)
:
            
"
"
"
Whether
the
skip
-
if
of
a
test
disables
it
only
when
it
runs
            
repeatedly
in
one
browser
.
"
"
"
            
if
"
skip
-
if
"
not
in
test
:
                
return
False
            
info
=
dict
(
mozinfo
.
info
*
*
(
options
.
extra_mozinfo_json
or
{
}
)
)
            
return
_match_skip_if
(
                
test
[
"
skip
-
if
"
]
*
*
dict
(
info
repeat
=
True
)
            
)
and
not
_match_skip_if
(
test
[
"
skip
-
if
"
]
*
*
dict
(
info
repeat
=
False
)
)
        
def
_verified_test
(
)
:
            
"
"
"
Returns
the
manifest
entry
of
the
test
to
verify
if
there
is
only
one
.
"
"
"
            
if
not
self
.
getVerifiedTestPath
(
options
)
:
                
return
None
            
self
.
setTestRoot
(
options
)
            
manifest
=
self
.
getTestManifest
(
options
)
            
if
not
manifest
:
                
return
None
            
filters
=
[
]
            
if
options
.
test_paths
:
                
filters
.
append
(
pathprefix
(
self
.
normalize_paths
(
options
.
test_paths
)
)
)
            
tests
=
manifest
.
active_tests
(
                
exists
=
False
disabled
=
True
filters
=
filters
noDefaultFilters
=
True
            
)
            
return
tests
[
0
]
if
len
(
tests
)
=
=
1
else
None
        
mustNotRepeat
=
False
        
if
not
options
.
verify_fission
:
            
self
.
updateMozinfo
(
options
)
            
verifiedTest
=
_verified_test
(
)
            
mustNotRepeat
=
verifiedTest
is
not
None
and
_must_not_repeat
(
verifiedTest
)
        
stepResults
=
{
}
        
for
_
descr
_
in
steps
:
            
stepResults
[
descr
]
=
"
not
run
/
incomplete
"
        
startTime
=
datetime
.
now
(
)
        
maxTime
=
timedelta
(
seconds
=
options
.
verify_max_time
)
        
testPath
=
self
.
getVerifiedTestPath
(
options
)
        
testGroup
=
f
"
{
testPath
}
-
-
verify
"
if
testPath
else
None
        
if
testGroup
:
            
self
.
log
.
group_start
(
name
=
testGroup
)
        
finalResult
=
"
PASSED
"
        
in_chaos_group
=
False
        
for
name
descr
step
in
steps
:
            
if
(
datetime
.
now
(
)
-
startTime
)
>
maxTime
:
                
self
.
log
.
info
(
"
:
:
:
Test
verification
is
taking
too
long
:
Giving
up
!
"
)
                
self
.
log
.
info
(
                    
"
:
:
:
So
far
all
checks
passed
but
not
all
checks
were
run
.
"
                
)
                
break
            
if
step
in
(
step1
step3
)
and
mustNotRepeat
:
                
stepResults
[
descr
]
=
"
Skipped
due
to
repeat
skip
-
if
condition
"
                
continue
            
if
step
in
(
step3
step4
)
and
not
in_chaos_group
:
                
self
.
log
.
group_start
(
name
=
"
chaos
"
)
                
in_chaos_group
=
True
            
self
.
log
.
group_start
(
name
=
name
)
            
self
.
log
.
info
(
"
:
:
:
"
)
            
self
.
log
.
info
(
f
'
:
:
:
Running
test
verification
step
"
{
descr
}
"
.
.
.
'
)
            
self
.
log
.
info
(
"
:
:
:
"
)
            
result
=
step
(
)
            
self
.
log
.
group_end
(
name
=
name
)
            
if
result
!
=
0
:
                
stepResults
[
descr
]
=
"
FAIL
"
                
finalResult
=
"
FAILED
!
"
                
break
            
stepResults
[
descr
]
=
"
Pass
"
        
if
in_chaos_group
:
            
self
.
log
.
group_end
(
name
=
"
chaos
"
)
        
self
.
logPreamble
(
[
]
)
        
self
.
log
.
info
(
"
:
:
:
"
)
        
self
.
log
.
info
(
"
:
:
:
Test
verification
summary
for
:
"
)
        
self
.
log
.
info
(
"
:
:
:
"
)
        
tests
=
self
.
getActiveTests
(
options
)
        
for
test
in
tests
:
            
self
.
log
.
info
(
"
:
:
:
"
+
test
[
"
path
"
]
)
        
self
.
log
.
info
(
"
:
:
:
"
)
        
for
descr
in
sorted
(
stepResults
.
keys
(
)
)
:
            
self
.
log
.
info
(
f
"
:
:
:
{
descr
}
:
{
stepResults
[
descr
]
}
"
)
        
self
.
log
.
info
(
"
:
:
:
"
)
        
self
.
log
.
info
(
f
"
:
:
:
Test
verification
{
finalResult
}
"
)
        
self
.
log
.
info
(
"
:
:
:
"
)
        
if
testGroup
:
            
self
.
log
.
group_end
(
name
=
testGroup
)
        
return
0
    
def
updateMozinfo
(
self
options
)
:
        
"
"
"
Updates
mozinfo
for
test
manifest
parsing
.
"
"
"
        
self
.
extraPrefs
=
parse_preferences
(
options
.
extraPrefs
)
        
self
.
extraPrefs
[
"
fission
.
autostart
"
]
=
not
options
.
disable_fission
        
mozinfo
.
update
(
{
            
"
a11y_checks
"
:
options
.
a11y_checks
            
"
e10s
"
:
options
.
e10s
            
"
fission
"
:
not
options
.
disable_fission
            
"
headless
"
:
options
.
headless
            
"
http3
"
:
options
.
useHttp3Server
            
"
http2
"
:
options
.
useHttp2Server
            
"
inc_origin_init
"
:
os
.
environ
.
get
(
"
MOZ_ENABLE_INC_ORIGIN_INIT
"
)
=
=
"
1
"
            
"
repeat
"
:
options
.
repeat
>
0
and
not
options
.
verify
            
"
sessionHistoryInParent
"
:
True
            
"
standalone
"
:
options
.
restartBetweenTests
            
"
swgl
"
:
self
.
extraPrefs
.
get
(
"
gfx
.
webrender
.
software
"
False
)
            
"
verify
"
:
options
.
verify
            
"
verify_fission
"
:
options
.
verify_fission
            
"
vertical_tab
"
:
self
.
extraPrefs
.
get
(
"
sidebar
.
verticalTabs
"
False
)
            
"
wmfme
"
:
(
                
self
.
extraPrefs
.
get
(
"
media
.
wmf
.
media
-
engine
.
enabled
"
0
)
                
and
self
.
extraPrefs
.
get
(
                    
"
media
.
wmf
.
media
-
engine
.
channel
-
decoder
.
enabled
"
False
                
)
            
)
            
"
mda_gpu
"
:
self
.
extraPrefs
.
get
(
                
"
media
.
hardware
-
video
-
decoding
.
force
-
enabled
"
False
            
)
            
"
xorigin
"
:
options
.
xOriginTests
            
"
condprof
"
:
options
.
conditionedProfile
            
"
msix
"
:
"
WindowsApps
"
in
options
.
app
            
"
android
"
:
mozinfo
.
info
.
get
(
"
android
"
False
)
            
"
is_emulator
"
:
mozinfo
.
info
.
get
(
"
is_emulator
"
False
)
            
"
coverage
"
:
mozinfo
.
info
.
get
(
"
coverage
"
False
)
            
"
nogpu
"
:
mozinfo
.
info
.
get
(
"
nogpu
"
False
)
            
"
isolated_process
"
:
options
.
isolated_process
        
}
)
    
def
runTests
(
self
options
)
:
        
"
"
"
Prepare
configure
run
tests
and
cleanup
"
"
"
        
self
.
updateMozinfo
(
options
)
        
if
not
self
.
mozinfo_variables_shown
:
            
self
.
mozinfo_variables_shown
=
True
            
self
.
log
.
info
(
                
"
These
variables
are
available
in
the
mozinfo
environment
and
"
                
"
can
be
used
to
skip
tests
conditionally
:
"
            
)
            
for
info
in
sorted
(
mozinfo
.
info
.
items
(
)
key
=
lambda
item
:
item
[
0
]
)
:
                
self
.
log
.
info
(
f
"
{
info
[
0
]
}
:
{
info
[
1
]
}
"
)
        
self
.
setTestRoot
(
options
)
        
self
.
killNamedProc
(
"
ssltunnel
"
)
        
self
.
killNamedProc
(
"
xpcshell
"
)
        
if
options
.
cleanupCrashes
:
            
mozcrash
.
cleanup_pending_crash_reports
(
)
        
tests
=
self
.
getActiveTests
(
options
)
        
self
.
logPreamble
(
tests
)
        
if
mozinfo
.
info
[
"
fission
"
]
and
not
mozinfo
.
info
[
"
e10s
"
]
:
            
self
.
log
.
error
(
"
Fission
is
not
supported
without
e10s
.
"
)
            
return
1
        
tests
=
[
t
for
t
in
tests
if
"
disabled
"
not
in
t
]
        
if
not
options
.
runByManifest
:
            
result
=
self
.
runMochitests
(
options
[
t
[
"
path
"
]
for
t
in
tests
]
)
            
self
.
handleShutdownProfile
(
options
)
            
return
result
        
manifests
=
set
(
t
[
"
manifest
"
]
.
replace
(
"
\
\
"
"
/
"
)
for
t
in
tests
)
        
result
=
0
        
origPrefs
=
self
.
extraPrefs
.
copy
(
)
        
for
m
in
sorted
(
manifests
)
:
            
self
.
log
.
group_start
(
name
=
m
)
            
self
.
log
.
info
(
f
"
Running
manifest
:
{
m
}
"
)
            
self
.
message_logger
.
setManifest
(
m
)
            
args
=
list
(
self
.
args_by_manifest
[
m
]
)
[
0
]
            
self
.
extraArgs
=
[
]
            
if
args
:
                
for
arg
in
args
.
strip
(
)
.
split
(
)
:
                    
self
.
extraArgs
.
extend
(
arg
.
split
(
"
=
"
)
)
                
self
.
log
.
info
(
                    
"
The
following
arguments
will
be
set
:
\
n
{
}
"
.
format
(
                        
"
\
n
"
.
join
(
self
.
extraArgs
)
                    
)
                
)
            
prefs
=
list
(
self
.
prefs_by_manifest
[
m
]
)
[
0
]
            
self
.
extraPrefs
=
origPrefs
.
copy
(
)
            
if
prefs
:
                
prefs
=
split_manifest_list
(
prefs
)
                
self
.
log
.
info
(
                    
"
The
following
extra
prefs
will
be
set
:
\
n
{
}
"
.
format
(
                        
"
\
n
"
.
join
(
prefs
)
                    
)
                
)
                
self
.
extraPrefs
.
update
(
parse_preferences
(
prefs
)
)
            
envVars
=
list
(
self
.
env_vars_by_manifest
[
m
]
)
[
0
]
            
self
.
extraEnv
=
{
}
            
if
envVars
:
                
self
.
extraEnv
=
split_manifest_list
(
envVars
)
                
env_list
=
"
\
n
"
.
join
(
self
.
extraEnv
)
                
self
.
log
.
info
(
                    
f
"
The
following
extra
environment
variables
will
be
set
:
\
n
{
env_list
}
"
                
)
            
tests_in_manifest
=
[
t
[
"
path
"
]
for
t
in
tests
if
t
[
"
manifest
"
]
=
=
m
]
            
res
=
self
.
runMochitests
(
options
tests_in_manifest
manifestToFilter
=
m
)
            
if
res
=
=
TBPL_RETRY
:
                
return
res
            
result
=
result
or
res
            
self
.
message_logger
.
dump_buffered
(
)
            
self
.
log
.
group_end
(
name
=
m
)
            
if
res
=
=
-
1
:
                
break
        
if
self
.
manifest
is
not
None
:
            
self
.
cleanup
(
options
True
)
        
e10s_mode
=
"
e10s
"
if
options
.
e10s
else
"
non
-
e10s
"
        
if
(
            
self
.
countpass
=
=
self
.
countfail
=
=
self
.
counttodo
=
=
0
            
and
options
.
crashAsPass
        
)
:
            
self
.
countpass
=
1
            
self
.
result
=
0
        
if
options
.
flavor
=
=
"
browser
"
:
            
print
(
"
TEST
-
INFO
|
checking
window
state
"
)
            
print
(
"
Browser
Chrome
Test
Summary
"
)
            
print
(
f
"
\
tPassed
:
{
self
.
countpass
}
"
)
            
print
(
f
"
\
tFailed
:
{
self
.
countfail
}
"
)
            
print
(
f
"
\
tTodo
:
{
self
.
counttodo
}
"
)
            
print
(
f
"
\
tRetried
:
{
self
.
countretry
}
"
)
            
print
(
f
"
\
tMode
:
{
e10s_mode
}
"
)
            
print
(
"
*
*
*
End
BrowserChrome
Test
Results
*
*
*
"
)
        
else
:
            
print
(
"
0
INFO
TEST
-
START
|
Shutdown
"
)
            
print
(
f
"
1
INFO
Passed
:
{
self
.
countpass
}
"
)
            
print
(
f
"
2
INFO
Failed
:
{
self
.
countfail
}
"
)
            
print
(
f
"
3
INFO
Todo
:
{
self
.
counttodo
}
"
)
            
print
(
f
"
4
INFO
Retried
:
{
self
.
countretry
}
"
)
            
print
(
f
"
5
INFO
Mode
:
{
e10s_mode
}
"
)
            
print
(
"
6
INFO
SimpleTest
FINISHED
"
)
        
if
os
.
getenv
(
"
MOZ_AUTOMATION
"
)
and
self
.
perfherder_data
:
            
upload_dir
=
Path
(
os
.
getenv
(
"
MOZ_UPLOAD_DIR
"
)
)
            
for
i
data
in
enumerate
(
self
.
perfherder_data
)
:
                
out_path
=
upload_dir
/
f
"
perfherder
-
data
-
mochitest
-
{
i
}
.
json
"
                
with
out_path
.
open
(
"
w
"
encoding
=
"
utf
-
8
"
)
as
f
:
                    
f
.
write
(
json
.
dumps
(
data
)
)
        
if
"
MOZ_AUTOMATION
"
in
os
.
environ
:
            
symbolicate_profiles
(
symbol_dir
=
options
.
symbolsPath
)
        
self
.
handleShutdownProfile
(
options
)
        
if
not
result
:
            
if
self
.
countfail
or
not
(
self
.
countpass
or
self
.
counttodo
)
:
                
result
=
1
        
return
result
    
def
handleShutdownProfile
(
self
options
)
:
        
if
self
.
browserEnv
and
"
MOZ_PROFILER_SHUTDOWN
"
in
self
.
browserEnv
:
            
profile_path
=
self
.
browserEnv
[
"
MOZ_PROFILER_SHUTDOWN
"
]
            
profiler_logger
=
get_proxy_logger
(
"
profiler
"
)
            
profiler_logger
.
info
(
"
Shutdown
performance
profiling
was
enabled
"
)
            
if
options
.
profilerSaveOnly
or
options
.
profiler
:
                
profile_path
=
symbolicate_profile_json
(
                    
profile_path
options
.
symbolsPath
                
)
                
profiler_logger
.
info
(
f
"
Profile
saved
locally
to
:
{
profile_path
}
"
)
                
view_gecko_profile_from_mochitest
(
                    
profile_path
options
profiler_logger
                
)
            
else
:
                
profiler_logger
.
info
(
f
"
Profile
saved
locally
to
:
{
profile_path
}
"
)
                
profiler_logger
.
info
(
                    
"
The
profiler
was
enabled
outside
of
the
mochitests
.
"
                    
"
Use
-
-
profiler
instead
of
MOZ_PROFILER_SHUTDOWN
to
"
                    
"
symbolicate
and
open
the
profile
automatically
.
"
                
)
            
if
self
.
profiler_tempdir
:
                
shutil
.
rmtree
(
self
.
profiler_tempdir
)
    
def
doTests
(
self
options
testsToFilter
=
None
manifestToFilter
=
None
)
:
        
if
(
            
options
.
bisectChunk
            
or
options
.
runByManifest
            
or
options
.
restartAfterFailure
            
or
options
.
restartBetweenTests
        
)
:
            
self
.
initializeLooping
(
options
)
        
if
manifestToFilter
:
            
self
.
parseAndCreateTestsDirs
(
manifestToFilter
)
            
profilePath
=
list
(
self
.
profile_path_by_manifest
[
manifestToFilter
]
)
[
0
]
            
if
profilePath
:
                
options
.
profilePath
=
os
.
path
.
expanduser
(
profilePath
.
strip
(
)
)
                
self
.
log
.
info
(
                    
f
"
The
following
profile
path
will
be
set
:
\
n
{
options
.
profilePath
}
"
                
)
            
else
:
                
options
.
profilePath
=
None
        
debuggerInfo
=
None
        
if
options
.
debugger
:
            
debuggerInfo
=
mozdebug
.
get_debugger_info
(
                
options
.
debugger
options
.
debuggerArgs
options
.
debuggerInteractive
            
)
        
if
options
.
useTestMediaDevices
:
            
self
.
initializeVirtualAudioDevices
(
)
            
devices
=
findTestMediaDevices
(
self
.
log
)
            
if
not
devices
:
                
self
.
log
.
error
(
"
Could
not
find
test
media
devices
to
use
"
)
                
return
1
            
self
.
mediaDevices
=
devices
        
valgrindPath
=
None
        
valgrindArgs
=
None
        
valgrindSuppFiles
=
None
        
if
options
.
valgrind
:
            
valgrindPath
=
options
.
valgrind
        
if
options
.
valgrindArgs
:
            
valgrindArgs
=
options
.
valgrindArgs
        
if
options
.
valgrindSuppFiles
:
            
valgrindSuppFiles
=
options
.
valgrindSuppFiles
        
if
(
valgrindArgs
or
valgrindSuppFiles
)
and
not
valgrindPath
:
            
self
.
log
.
error
(
                
"
Specified
-
-
valgrind
-
args
or
-
-
valgrind
-
supp
-
files
but
not
-
-
valgrind
"
            
)
            
return
1
        
if
valgrindPath
and
debuggerInfo
:
            
self
.
log
.
error
(
"
Can
'
t
use
both
-
-
debugger
and
-
-
valgrind
together
"
)
            
return
1
        
if
valgrindPath
and
not
valgrindSuppFiles
:
            
valgrindSuppFiles
=
"
"
.
join
(
get_default_valgrind_suppression_files
(
)
)
        
self
.
manifest
=
self
.
buildProfile
(
options
)
        
if
self
.
manifest
is
None
:
            
return
1
        
self
.
leak_report_file
=
os
.
path
.
join
(
options
.
profilePath
"
runtests_leaks
.
log
"
)
        
self
.
browserEnv
=
self
.
buildBrowserEnv
(
options
debuggerInfo
is
not
None
)
        
if
self
.
browserEnv
is
None
:
            
return
1
        
if
self
.
mozLogs
:
            
self
.
browserEnv
[
"
MOZ_LOG_FILE
"
]
=
"
{
}
/
moz
-
pid
=
%
PID
-
uid
=
{
}
.
log
"
.
format
(
                
self
.
browserEnv
[
"
MOZ_UPLOAD_DIR
"
]
str
(
uuid
.
uuid4
(
)
)
            
)
        
status
=
0
        
try
:
            
if
self
.
startServers
(
options
debuggerInfo
)
is
False
:
                
return
1
            
self
.
profile
.
set_proxy
(
self
.
proxy
(
options
)
)
            
if
self
.
mozHttp2Server
is
not
None
:
                
for
key
value
in
self
.
mozHttp2Server
.
ports
(
)
.
items
(
)
:
                    
self
.
browserEnv
[
key
]
=
value
            
if
options
.
jsconsole
:
                
options
.
browserArgs
.
extend
(
[
"
-
-
jsconsole
"
]
)
            
if
options
.
jsdebugger
:
                
options
.
browserArgs
.
extend
(
[
"
-
wait
-
for
-
jsdebugger
"
"
-
jsdebugger
"
]
)
            
if
options
.
jsdebuggerPath
:
                
options
.
browserArgs
.
extend
(
[
options
.
jsdebuggerPath
]
)
            
if
os
.
path
.
exists
(
self
.
leak_report_file
)
:
                
os
.
remove
(
self
.
leak_report_file
)
            
if
options
.
timeout
:
                
timeout
=
options
.
timeout
+
30
            
elif
options
.
debugger
or
options
.
jsdebugger
or
not
options
.
autorun
:
                
timeout
=
None
            
else
:
                
timeout
=
370
.
0
            
if
getattr
(
options
"
chaosModeFeatures
"
None
)
and
timeout
:
                
timeout
*
=
2
            
detectShutdownLeaks
=
(
                
mozinfo
.
info
[
"
debug
"
]
                
and
options
.
flavor
=
=
"
browser
"
                
and
options
.
subsuite
!
=
"
thunderbird
"
                
and
not
options
.
crashAsPass
            
)
            
self
.
start_script_kwargs
[
"
flavor
"
]
=
self
.
normflavor
(
options
.
flavor
)
            
marionette_args
=
{
                
"
symbols_path
"
:
options
.
symbolsPath
                
"
socket_timeout
"
:
options
.
marionette_socket_timeout
                
"
startup_timeout
"
:
options
.
marionette_startup_timeout
            
}
            
if
options
.
marionette
:
                
host
port
=
options
.
marionette
.
split
(
"
:
"
)
                
marionette_args
[
"
host
"
]
=
host
                
marionette_args
[
"
port
"
]
=
int
(
port
)
            
for
scheme
tests
in
self
.
getTestsByScheme
(
                
options
testsToFilter
True
manifestToFilter
            
)
:
                
if
not
tests
:
                    
continue
                
self
.
currentTests
=
[
t
[
"
path
"
]
for
t
in
tests
]
                
testURL
=
self
.
buildTestURL
(
options
scheme
=
scheme
)
                
self
.
buildURLOptions
(
options
self
.
browserEnv
)
                
if
self
.
urlOpts
:
                    
testURL
+
=
"
?
"
+
"
&
"
.
join
(
self
.
urlOpts
)
                
if
options
.
runFailures
:
                    
testURL
+
=
"
&
runFailures
=
true
"
                
if
options
.
timeoutAsPass
:
                    
testURL
+
=
"
&
timeoutAsPass
=
true
"
                
if
options
.
conditionedProfile
:
                    
testURL
+
=
"
&
conditionedProfile
=
true
"
                
self
.
log
.
info
(
f
"
runtests
.
py
|
Running
with
scheme
:
{
scheme
}
"
)
                
self
.
log
.
info
(
f
"
runtests
.
py
|
Running
with
e10s
:
{
options
.
e10s
}
"
)
                
self
.
log
.
info
(
                    
"
runtests
.
py
|
Running
with
fission
:
{
}
"
.
format
(
                        
mozinfo
.
info
.
get
(
"
fission
"
True
)
                    
)
                
)
                
self
.
log
.
info
(
                    
"
runtests
.
py
|
Running
with
cross
-
origin
iframes
:
{
}
"
.
format
(
                        
mozinfo
.
info
.
get
(
"
xorigin
"
False
)
                    
)
                
)
                
self
.
log
.
info
(
f
"
runtests
.
py
|
Running
{
scheme
}
tests
:
start
.
\
n
"
)
                
ret
_
=
self
.
runApp
(
                    
testURL
                    
self
.
browserEnv
                    
options
.
app
                    
profile
=
self
.
profile
                    
extraArgs
=
options
.
browserArgs
+
self
.
extraArgs
                    
utilityPath
=
options
.
utilityPath
                    
debuggerInfo
=
debuggerInfo
                    
valgrindPath
=
valgrindPath
                    
valgrindArgs
=
valgrindArgs
                    
valgrindSuppFiles
=
valgrindSuppFiles
                    
symbolsPath
=
options
.
symbolsPath
                    
timeout
=
timeout
                    
detectShutdownLeaks
=
detectShutdownLeaks
                    
screenshotOnFail
=
options
.
screenshotOnFail
                    
bisectChunk
=
options
.
bisectChunk
                    
restartAfterFailure
=
options
.
restartAfterFailure
                    
marionette_args
=
marionette_args
                    
e10s
=
options
.
e10s
                    
runFailures
=
options
.
runFailures
                    
crashAsPass
=
options
.
crashAsPass
                    
currentManifest
=
manifestToFilter
                
)
                
self
.
log
.
info
(
                    
f
"
runtests
.
py
|
Running
{
scheme
}
tests
:
end
.
status
:
{
ret
}
"
                
)
                
status
=
ret
or
status
        
except
KeyboardInterrupt
:
            
self
.
log
.
info
(
"
runtests
.
py
|
Received
keyboard
interrupt
.
\
n
"
)
            
status
=
-
1
        
except
Exception
as
e
:
            
traceback
.
print_exc
(
)
            
self
.
log
.
error
(
                
"
Automation
Error
:
Received
unexpected
exception
while
running
application
\
n
"
            
)
            
if
"
ADBTimeoutError
"
in
repr
(
e
)
:
                
self
.
log
.
info
(
"
runtests
.
py
|
Device
disconnected
.
Aborting
test
.
\
n
"
)
                
raise
            
status
=
1
        
finally
:
            
self
.
stopServers
(
)
        
ignoreMissingLeaks
=
options
.
ignoreMissingLeaks
        
leakThresholds
=
options
.
leakThresholds
        
if
options
.
crashAsPass
:
            
ignoreMissingLeaks
.
append
(
"
tab
"
)
            
ignoreMissingLeaks
.
append
(
"
socket
"
)
        
if
options
.
flavor
=
=
"
chrome
"
and
mozinfo
.
isWin
:
            
leakThresholds
[
"
default
"
]
+
=
1296
        
utilityPath
=
options
.
utilityPath
or
options
.
xrePath
        
if
status
=
=
0
:
            
mozleak
.
process_leak_log
(
                
self
.
leak_report_file
                
leak_thresholds
=
leakThresholds
                
ignore_missing_leaks
=
ignoreMissingLeaks
                
log
=
self
.
log
                
stack_fixer
=
get_stack_fixer_function
(
utilityPath
options
.
symbolsPath
)
                
scope
=
manifestToFilter
            
)
        
if
self
.
manifest
is
not
None
:
            
self
.
cleanup
(
options
False
)
        
return
status
    
def
handleTimeout
(
        
self
        
timeout
        
proc
        
utilityPath
        
debuggerInfo
        
browser_pid
        
processLog
        
symbolsPath
    
)
:
        
"
"
"
handle
process
output
timeout
"
"
"
        
message
=
{
            
"
action
"
:
"
test_end
"
            
"
status
"
:
"
TIMEOUT
"
            
"
expected
"
:
"
PASS
"
            
"
thread
"
:
None
            
"
pid
"
:
None
            
"
source
"
:
"
mochitest
"
            
"
time
"
:
int
(
time
.
time
(
)
*
1000
)
            
"
test
"
:
self
.
lastTestSeen
            
"
message
"
:
f
"
application
timed
out
after
{
timeout
}
seconds
with
no
output
"
        
}
        
key
=
message
[
"
test
"
]
.
split
(
"
"
)
[
0
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
        
if
key
not
in
self
.
expectedError
:
            
self
.
expectedError
[
key
]
=
message
.
get
(
"
message
"
message
[
"
message
"
]
)
.
strip
(
)
        
self
.
message_logger
.
process_message
(
message
)
        
self
.
message_logger
.
dump_buffered
(
)
        
self
.
message_logger
.
buffering
=
False
        
self
.
log
.
warning
(
"
Force
-
terminating
active
process
(
es
)
.
"
)
        
browser_pid
=
browser_pid
or
proc
.
pid
        
profiler_logger
=
get_proxy_logger
(
"
profiler
"
)
        
if
mozinfo
.
isLinux
or
mozinfo
.
isMac
:
            
profiler_logger
.
warning
(
                
"
Attempting
to
start
the
profiler
to
help
with
diagnosing
the
hang
.
"
            
)
            
profiler_logger
.
info
(
                
f
"
Sending
SIGUSR1
to
pid
{
browser_pid
}
start
the
profiler
.
"
            
)
            
os
.
kill
(
browser_pid
signal
.
SIGUSR1
)
            
profiler_logger
.
info
(
"
Waiting
10s
to
capture
a
profile
.
.
.
"
)
            
time
.
sleep
(
10
)
            
profiler_logger
.
info
(
                
f
"
Sending
SIGUSR2
to
pid
{
browser_pid
}
stop
the
profiler
.
"
            
)
            
os
.
kill
(
browser_pid
signal
.
SIGUSR2
)
            
profiler_logger
.
info
(
"
Wait
10s
for
Firefox
to
write
the
profile
to
disk
.
"
)
            
time
.
sleep
(
10
)
        
else
:
            
profiler_logger
.
info
(
                
"
Not
sending
a
signal
to
start
the
profiler
-
not
on
MacOS
or
Linux
.
See
Bug
1823370
.
"
            
)
        
child_pids
=
self
.
extract_child_pids
(
processLog
browser_pid
)
        
self
.
log
.
info
(
f
"
Found
child
pids
:
{
child_pids
}
"
)
        
if
HAVE_PSUTIL
:
            
try
:
                
browser_proc
=
[
psutil
.
Process
(
browser_pid
)
]
            
except
Exception
:
                
self
.
log
.
info
(
f
"
Failed
to
get
proc
for
pid
{
browser_pid
}
"
)
                
browser_proc
=
[
]
            
try
:
                
child_procs
=
[
psutil
.
Process
(
pid
)
for
pid
in
child_pids
]
            
except
Exception
:
                
self
.
log
.
info
(
"
Failed
to
get
child
procs
"
)
                
child_procs
=
[
]
            
for
pid
in
child_pids
:
                
self
.
killAndGetStack
(
                    
pid
utilityPath
debuggerInfo
dump_screen
=
not
debuggerInfo
                
)
            
gone
alive
=
psutil
.
wait_procs
(
child_procs
timeout
=
30
)
            
for
p
in
gone
:
                
self
.
log
.
info
(
f
"
psutil
found
pid
{
p
.
pid
}
dead
"
)
            
for
p
in
alive
:
                
self
.
log
.
warning
(
f
"
failed
to
kill
pid
{
p
.
pid
}
after
30s
"
)
            
self
.
killAndGetStack
(
                
browser_pid
utilityPath
debuggerInfo
dump_screen
=
not
debuggerInfo
            
)
            
gone
alive
=
psutil
.
wait_procs
(
browser_proc
timeout
=
30
)
            
for
p
in
gone
:
                
self
.
log
.
info
(
f
"
psutil
found
pid
{
p
.
pid
}
dead
"
)
            
for
p
in
alive
:
                
self
.
log
.
warning
(
f
"
failed
to
kill
pid
{
p
.
pid
}
after
30s
"
)
        
else
:
            
self
.
log
.
error
(
                
"
psutil
not
available
!
Will
wait
30s
before
"
                
"
attempting
to
kill
parent
process
.
This
should
"
                
"
not
occur
in
mozilla
automation
.
See
bug
1143547
.
"
            
)
            
for
pid
in
child_pids
:
                
self
.
killAndGetStack
(
                    
pid
utilityPath
debuggerInfo
dump_screen
=
not
debuggerInfo
                
)
            
if
child_pids
:
                
time
.
sleep
(
30
)
            
self
.
killAndGetStack
(
                
browser_pid
utilityPath
debuggerInfo
dump_screen
=
not
debuggerInfo
            
)
    
def
archiveMozLogs
(
self
)
:
        
if
self
.
mozLogs
:
            
with
zipfile
.
ZipFile
(
                
"
{
}
/
mozLogs
.
zip
"
.
format
(
os
.
environ
[
"
MOZ_UPLOAD_DIR
"
]
)
                
"
w
"
                
zipfile
.
ZIP_DEFLATED
            
)
as
logzip
:
                
for
logfile
in
glob
.
glob
(
                    
"
{
}
/
moz
*
.
log
*
"
.
format
(
os
.
environ
[
"
MOZ_UPLOAD_DIR
"
]
)
                
)
:
                    
logzip
.
write
(
logfile
os
.
path
.
basename
(
logfile
)
)
                    
os
.
remove
(
logfile
)
                
logzip
.
close
(
)
    
class
OutputHandler
:
        
"
"
"
line
output
handler
for
mozrunner
"
"
"
        
def
__init__
(
            
self
            
harness
            
utilityPath
            
symbolsPath
=
None
            
dump_screen_on_timeout
=
True
            
dump_screen_on_fail
=
False
            
shutdownLeaks
=
None
            
lsanLeaks
=
None
            
tsanErrors
=
None
            
assertionFailures
=
None
            
ubsanErrors
=
None
            
asanErrors
=
None
            
crashAsPass
=
False
            
bisectChunk
=
None
            
restartAfterFailure
=
None
        
)
:
            
"
"
"
            
harness
-
-
harness
instance
            
dump_screen_on_timeout
-
-
whether
to
dump
the
screen
on
timeout
            
"
"
"
            
self
.
harness
=
harness
            
self
.
utilityPath
=
utilityPath
            
self
.
symbolsPath
=
symbolsPath
            
self
.
dump_screen_on_timeout
=
dump_screen_on_timeout
            
self
.
dump_screen_on_fail
=
dump_screen_on_fail
            
self
.
shutdownLeaks
=
shutdownLeaks
            
self
.
lsanLeaks
=
lsanLeaks
            
self
.
tsanErrors
=
tsanErrors
            
self
.
assertionFailures
=
assertionFailures
            
self
.
ubsanErrors
=
ubsanErrors
            
self
.
asanErrors
=
asanErrors
            
self
.
crashAsPass
=
crashAsPass
            
self
.
bisectChunk
=
bisectChunk
            
self
.
restartAfterFailure
=
restartAfterFailure
            
self
.
browserProcessId
=
None
            
self
.
stackFixerFunction
=
self
.
stackFixer
(
)
            
self
.
current_test
=
None
            
if
shutdownLeaks
:
                
harness
.
message_logger
.
enable_saved_buffers
(
)
        
def
processOutputLine
(
self
line
)
:
            
"
"
"
per
line
handler
of
output
for
mozprocess
"
"
"
            
messages
=
self
.
harness
.
message_logger
.
parse_line
(
line
)
            
for
message
in
messages
:
                
msg
=
message
                
for
handler
in
self
.
outputHandlers
(
)
:
                    
msg
=
handler
(
msg
)
                
self
.
harness
.
message_logger
.
process_message
(
msg
)
                
self
.
parse_perfherder_data
(
msg
)
        
__call__
=
processOutputLine
        
def
outputHandlers
(
self
)
:
            
"
"
"
returns
ordered
list
of
output
handlers
"
"
"
            
handlers
=
[
                
self
.
fix_stack
                
self
.
record_last_test
                
self
.
dumpScreenOnTimeout
                
self
.
dumpScreenOnFail
                
self
.
trackShutdownLeaks
                
self
.
trackLSANLeaks
                
self
.
trackTSanErrors
                
self
.
trackAssertionFailures
                
self
.
trackASanErrors
                
self
.
trackUBSanErrors
                
self
.
count_structured
            
]
            
if
self
.
bisectChunk
or
self
.
restartAfterFailure
:
                
handlers
.
append
(
self
.
record_result
)
                
handlers
.
append
(
self
.
first_error
)
            
return
handlers
        
def
stackFixer
(
self
)
:
            
"
"
"
            
return
get_stack_fixer_function
if
any
to
use
on
the
output
lines
            
"
"
"
            
return
get_stack_fixer_function
(
self
.
utilityPath
self
.
symbolsPath
)
        
def
finish
(
self
)
:
            
if
self
.
shutdownLeaks
:
                
unattributedFailures
leakErrors
=
self
.
shutdownLeaks
.
process
(
)
                
self
.
harness
.
countfail
+
=
unattributedFailures
                
for
error
in
leakErrors
:
                    
if
error
[
"
test
"
]
not
in
self
.
harness
.
failedTests
:
                        
if
self
.
harness
.
message_logger
.
retry_mode
:
                            
self
.
harness
.
failedTests
.
add
(
error
[
"
test
"
]
)
                        
else
:
                            
self
.
harness
.
countfail
+
=
1
                    
msg
=
{
                        
"
action
"
:
"
test_status
"
                        
"
subtest
"
:
"
Shutdown
"
                        
"
status
"
:
"
FAIL
"
                        
"
expected
"
:
"
PASS
"
                        
"
thread
"
:
None
                        
"
pid
"
:
None
                        
"
source
"
:
"
mochitest
"
                        
"
time
"
:
error
.
get
(
"
time
"
)
or
int
(
time
.
time
(
)
*
1000
)
                        
"
test
"
:
error
[
"
test
"
]
                        
"
message
"
:
error
[
"
msg
"
]
                    
}
                    
self
.
harness
.
message_logger
.
process_message
(
msg
)
            
if
self
.
lsanLeaks
:
                
self
.
harness
.
countfail
+
=
self
.
lsanLeaks
.
process
(
)
            
if
self
.
tsanErrors
:
                
self
.
tsanErrors
.
flush
(
)
            
if
self
.
assertionFailures
:
                
self
.
assertionFailures
.
flush
(
)
            
if
self
.
ubsanErrors
:
                
self
.
ubsanErrors
.
flush
(
)
            
if
self
.
asanErrors
:
                
self
.
asanErrors
.
flush
(
)
        
def
record_result
(
self
message
)
:
            
if
message
[
"
action
"
]
=
=
"
test_start
"
:
                
key
=
message
[
"
test
"
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
                
self
.
harness
.
result
[
key
]
=
"
PASS
"
            
elif
message
[
"
action
"
]
=
=
"
test_status
"
:
                
if
"
expected
"
in
message
:
                    
key
=
message
[
"
test
"
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
                    
self
.
harness
.
result
[
key
]
=
"
FAIL
"
                
elif
message
[
"
status
"
]
=
=
"
FAIL
"
:
                    
key
=
message
[
"
test
"
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
                    
self
.
harness
.
result
[
key
]
=
"
TODO
"
            
return
message
        
def
first_error
(
self
message
)
:
            
if
(
                
message
[
"
action
"
]
=
=
"
test_status
"
                
and
"
expected
"
in
message
                
and
message
[
"
status
"
]
=
=
"
FAIL
"
            
)
:
                
key
=
message
[
"
test
"
]
.
split
(
"
/
"
)
[
-
1
]
.
strip
(
)
                
if
key
not
in
self
.
harness
.
expectedError
:
                    
error_msg
=
message
.
get
(
"
message
"
)
or
message
.
get
(
"
subtest
"
)
or
"
"
                    
self
.
harness
.
expectedError
[
key
]
=
error_msg
.
strip
(
)
            
return
message
        
def
count_structured
(
self
message
)
:
            
if
message
[
"
action
"
]
=
=
"
test_start
"
:
                
self
.
harness
.
tests_started
.
add
(
message
[
"
test
"
]
)
                
self
.
current_test
=
message
[
"
test
"
]
            
elif
message
[
"
action
"
]
=
=
"
test_status
"
:
                
if
"
expected
"
in
message
:
                    
if
self
.
harness
.
message_logger
.
retry_mode
:
                        
self
.
harness
.
failedTests
.
add
(
message
[
"
test
"
]
)
                    
else
:
                        
self
.
harness
.
countfail
+
=
1
                
elif
message
[
"
status
"
]
=
=
"
FAIL
"
:
                    
self
.
harness
.
counttodo
+
=
1
                
else
:
                    
self
.
harness
.
countpass
+
=
1
            
elif
message
[
"
action
"
]
=
=
"
log
"
and
message
.
get
(
"
level
"
)
=
=
"
ERROR
"
:
                
if
self
.
harness
.
message_logger
.
retry_mode
and
self
.
current_test
:
                    
self
.
harness
.
failedTests
.
add
(
self
.
current_test
)
                
else
:
                    
self
.
harness
.
countfail
+
=
1
            
elif
message
[
"
action
"
]
=
=
"
test_end
"
:
                
self
.
current_test
=
None
                
if
(
                    
self
.
harness
.
message_logger
.
retry_mode
                    
and
message
[
"
test
"
]
in
self
.
harness
.
failedTests
                
)
:
                    
message
[
"
message
"
]
=
"
Test
had
failures
will
retry
"
                    
message
[
"
expected
"
]
=
message
.
get
(
"
status
"
"
PASS
"
)
                    
message
[
"
will_retry
"
]
=
True
            
return
message
        
def
fix_stack
(
self
message
)
:
            
if
self
.
stackFixerFunction
:
                
if
message
[
"
action
"
]
=
=
"
log
"
:
                    
message
[
"
message
"
]
=
self
.
stackFixerFunction
(
message
[
"
message
"
]
)
                
elif
message
[
"
action
"
]
=
=
"
process_output
"
:
                    
message
[
"
data
"
]
=
self
.
stackFixerFunction
(
message
[
"
data
"
]
)
            
return
message
        
def
record_last_test
(
self
message
)
:
            
"
"
"
record
last
test
on
harness
"
"
"
            
if
message
[
"
action
"
]
=
=
"
test_start
"
:
                
self
.
harness
.
lastTestSeen
=
message
[
"
test
"
]
                
self
.
harness
.
lastTestFinished
=
False
            
elif
message
[
"
action
"
]
=
=
"
test_end
"
:
                
self
.
harness
.
lastTestSeen
=
message
[
"
test
"
]
                
self
.
harness
.
lastTestFinished
=
True
            
return
message
        
def
dumpScreenOnTimeout
(
self
message
)
:
            
if
(
                
not
self
.
dump_screen_on_fail
                
and
self
.
dump_screen_on_timeout
                
and
message
[
"
action
"
]
=
=
"
test_status
"
                
and
"
expected
"
in
message
                
and
message
[
"
subtest
"
]
is
not
None
                
and
"
Test
timed
out
"
in
message
[
"
subtest
"
]
            
)
:
                
self
.
harness
.
dumpScreen
(
self
.
utilityPath
)
            
return
message
        
def
dumpScreenOnFail
(
self
message
)
:
            
if
(
                
self
.
dump_screen_on_fail
                
and
"
expected
"
in
message
                
and
message
[
"
status
"
]
=
=
"
FAIL
"
            
)
:
                
self
.
harness
.
dumpScreen
(
self
.
utilityPath
)
            
return
message
        
def
trackLSANLeaks
(
self
message
)
:
            
if
self
.
lsanLeaks
and
message
[
"
action
"
]
in
(
"
log
"
"
process_output
"
)
:
                
line
=
(
                    
message
.
get
(
"
message
"
"
"
)
                    
if
message
[
"
action
"
]
=
=
"
log
"
                    
else
message
[
"
data
"
]
                
)
                
if
self
.
harness
.
lastTestFinished
:
                    
self
.
lsanLeaks
.
log
(
line
self
.
harness
.
lastManifest
)
                
else
:
                    
self
.
lsanLeaks
.
log
(
line
self
.
harness
.
lastTestSeen
)
            
return
message
        
def
currentScopeAndTest
(
self
)
:
            
"
"
"
The
manifest
or
test
a
sanitizer
report
belongs
to
and
the
            
test
that
was
running
when
it
was
printed
.
"
"
"
            
if
self
.
harness
.
lastTestFinished
:
                
scope
=
self
.
harness
.
lastManifest
            
else
:
                
scope
=
self
.
harness
.
lastTestSeen
            
test
=
self
.
harness
.
lastTestSeen
            
if
test
.
endswith
(
"
(
finished
)
"
)
:
                
test
=
test
[
:
-
len
(
"
(
finished
)
"
)
]
            
return
scope
test
        
def
trackTSanErrors
(
self
message
)
:
            
if
self
.
tsanErrors
and
message
[
"
action
"
]
in
(
"
log
"
"
process_output
"
)
:
                
line
=
(
                    
message
.
get
(
"
message
"
"
"
)
                    
if
message
[
"
action
"
]
=
=
"
log
"
                    
else
message
[
"
data
"
]
                
)
                
pid
=
message
.
get
(
"
process
"
)
                
scope
_
=
self
.
currentScopeAndTest
(
)
                
self
.
tsanErrors
.
log
(
line
pid
=
pid
scope
=
scope
)
            
return
message
        
def
trackAssertionFailures
(
self
message
)
:
            
if
self
.
assertionFailures
and
message
[
"
action
"
]
=
=
"
process_output
"
:
                
_
test
=
self
.
currentScopeAndTest
(
)
                
self
.
assertionFailures
.
log
(
                    
message
[
"
data
"
]
pid
=
message
.
get
(
"
process
"
)
test
=
test
                
)
            
return
message
        
def
trackUBSanErrors
(
self
message
)
:
            
if
self
.
ubsanErrors
and
message
[
"
action
"
]
=
=
"
process_output
"
:
                
scope
test
=
self
.
currentScopeAndTest
(
)
                
self
.
ubsanErrors
.
log
(
                    
message
[
"
data
"
]
                    
pid
=
message
.
get
(
"
process
"
)
                    
scope
=
scope
                    
test
=
test
                
)
            
return
message
        
def
trackASanErrors
(
self
message
)
:
            
if
self
.
asanErrors
and
message
[
"
action
"
]
=
=
"
process_output
"
:
                
scope
test
=
self
.
currentScopeAndTest
(
)
                
self
.
asanErrors
.
log
(
                    
message
[
"
data
"
]
                    
pid
=
message
.
get
(
"
process
"
)
                    
scope
=
scope
                    
test
=
test
                    
quiet
=
self
.
crashAsPass
                
)
            
return
message
        
def
trackShutdownLeaks
(
self
message
)
:
            
if
self
.
shutdownLeaks
:
                
self
.
shutdownLeaks
.
log
(
message
)
            
return
message
        
def
parse_perfherder_data
(
self
message
)
:
            
PERFHERDER_MATCHER
=
re
.
compile
(
r
"
PERFHERDER_DATA
:
\
s
*
(
\
{
.
*
\
}
)
\
s
*
"
)
            
match
=
PERFHERDER_MATCHER
.
search
(
message
.
get
(
"
message
"
"
"
)
)
            
if
match
:
                
data
=
json
.
loads
(
match
.
group
(
1
)
)
                
self
.
harness
.
perfherder_data
.
append
(
data
)
def
view_gecko_profile_from_mochitest
(
profile_path
options
profiler_logger
)
:
    
"
"
"
Getting
shutdown
performance
profiles
from
just
the
command
line
arguments
is
    
difficult
.
This
function
makes
the
developer
ergonomics
a
bit
easier
by
taking
the
    
generated
Gecko
profile
and
automatically
serving
it
to
profiler
.
firefox
.
com
.
The
    
Gecko
profile
during
shutdown
is
dumped
to
disk
at
:
    
{
objdir
}
/
_tests
/
testing
/
mochitest
/
{
profilename
}
    
This
function
takes
that
file
and
launches
a
local
webserver
and
then
points
    
a
browser
to
profiler
.
firefox
.
com
to
view
it
.
From
there
it
'
s
easy
to
publish
    
or
save
the
profile
.
    
"
"
"
    
if
options
.
profilerSaveOnly
:
        
return
    
if
not
os
.
path
.
exists
(
profile_path
)
:
        
profiler_logger
.
error
(
            
"
No
profile
was
found
at
the
profile
path
cannot
"
            
"
launch
profiler
.
firefox
.
com
.
"
        
)
        
return
    
profiler_logger
.
info
(
"
Loading
this
profile
in
the
Firefox
Profiler
"
)
    
view_gecko_profile
(
profile_path
)
def
run_test_harness
(
parser
options
)
:
    
parser
.
validate
(
options
)
    
if
"
WindowsApps
"
in
options
.
app
:
        
install_dir
=
os
.
path
.
dirname
(
options
.
app
)
        
for
f
in
os
.
listdir
(
install_dir
)
:
            
if
f
.
endswith
(
"
.
dll
"
)
:
                
shutil
.
copy
(
os
.
path
.
join
(
install_dir
f
)
options
.
utilityPath
)
    
logger_options
=
{
        
key
:
value
        
for
key
value
in
vars
(
options
)
.
items
(
)
        
if
key
.
startswith
(
"
log
"
)
or
key
=
=
"
valgrind
"
    
}
    
runner
=
MochitestDesktop
(
        
options
.
flavor
logger_options
options
.
stagedAddons
quiet
=
options
.
quiet
    
)
    
options
.
runByManifest
=
False
    
if
options
.
flavor
in
(
"
plain
"
"
a11y
"
"
browser
"
"
chrome
"
)
:
        
options
.
runByManifest
=
True
    
if
options
.
restartAfterFailure
:
        
options
.
runUntilFailure
=
True
    
result
=
1
    
try
:
        
with
handle_termination
(
            
runner
.
log
            
"
Received
SIGTERM
aborting
the
test
run
(
the
task
is
probably
"
            
"
about
to
exceed
its
maxRunTime
)
"
        
)
:
            
if
options
.
verify
or
options
.
verify_fission
:
                
result
=
runner
.
verifyTests
(
options
)
            
else
:
                
result
=
runner
.
runTests
(
options
)
    
finally
:
        
runner
.
archiveMozLogs
(
)
        
runner
.
message_logger
.
finish
(
)
    
return
result
def
cli
(
args
=
sys
.
argv
[
1
:
]
)
:
    
parser
=
MochitestArgumentParser
(
app
=
"
generic
"
)
    
options
=
parser
.
parse_args
(
args
)
    
if
options
is
None
:
        
sys
.
exit
(
1
)
    
return
run_test_harness
(
parser
options
)
if
__name__
=
=
"
__main__
"
:
    
sys
.
exit
(
cli
(
)
)
