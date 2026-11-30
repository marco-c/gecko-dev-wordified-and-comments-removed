import
codecs
import
io
import
json
import
os
import
shutil
import
signal
import
sys
import
tempfile
import
time
import
traceback
from
copy
import
deepcopy
import
mozversion
from
mozprofile
import
Profile
from
mozrunner
import
FennecEmulatorRunner
Runner
from
.
import
errors
if
sys
.
platform
.
startswith
(
"
darwin
"
)
:
    
from
.
processhandler
import
UNKNOWN_RETURNCODE
ProcessHandler
class
GeckoInstance
:
    
kill_signal
=
getattr
(
signal
"
SIGKILL
"
None
)
    
required_prefs
=
{
        
"
app
.
normandy
.
api_url
"
:
"
"
        
"
apz
.
axis_lock
.
mode
"
:
0
        
"
apz
.
content_response_timeout
"
:
60000
        
"
apz
.
touch_move_tolerance
"
:
"
0
.
0
"
        
"
apz
.
touch_start_tolerance
"
:
"
0
.
0
"
        
"
browser
.
discovery
.
enabled
"
:
False
        
"
browser
.
http
.
blank_page_with_error_response
.
enabled
"
:
True
        
"
browser
.
newtabpage
.
activity
-
stream
.
asrouter
.
userprefs
.
cfr
.
features
"
:
False
        
"
browser
.
newtabpage
.
activity
-
stream
.
showSponsoredTopSites
"
:
False
        
"
browser
.
region
.
network
.
url
"
:
"
"
        
"
browser
.
topsites
.
contile
.
enabled
"
:
False
        
"
browser
.
translations
.
enable
"
:
False
        
"
browser
.
uitour
.
enabled
"
:
False
        
"
datareporting
.
healthreport
.
documentServerURI
"
:
"
http
:
/
/
%
(
server
)
s
/
dummy
/
healthreport
/
"
        
"
datareporting
.
healthreport
.
logging
.
consoleEnabled
"
:
False
        
"
datareporting
.
healthreport
.
service
.
enabled
"
:
False
        
"
datareporting
.
healthreport
.
service
.
firstRun
"
:
False
        
"
datareporting
.
healthreport
.
uploadEnabled
"
:
False
        
"
datareporting
.
usage
.
uploadEnabled
"
:
False
        
"
telemetry
.
fog
.
test
.
localhost_port
"
:
-
1
        
"
datareporting
.
policy
.
dataSubmissionEnabled
"
:
False
        
"
datareporting
.
policy
.
dataSubmissionPolicyBypassNotification
"
:
True
        
"
dom
.
disable_open_during_load
"
:
False
        
"
dom
.
file
.
createInChild
"
:
True
        
"
dom
.
input_events
.
security
.
minNumTicks
"
:
0
        
"
dom
.
input_events
.
security
.
minTimeElapsedInMS
"
:
0
        
"
dom
.
ipc
.
reportProcessHangs
"
:
False
        
"
dom
.
max_chrome_script_run_time
"
:
0
        
"
dom
.
max_script_run_time
"
:
0
        
"
dom
.
navigation
.
navigationRateLimit
.
count
"
:
0
        
"
dom
.
permissions
.
testing
.
enabled
"
:
True
        
"
dom
.
push
.
connection
.
enabled
"
:
False
        
"
dom
.
screenorientation
.
allow
-
lock
"
:
True
        
"
dom
.
successive_dialog_time_limit
"
:
0
        
"
extensions
.
autoDisableScopes
"
:
0
        
"
extensions
.
enabledScopes
"
:
5
        
"
extensions
.
formautofill
.
addresses
.
enabled
"
:
False
        
"
extensions
.
formautofill
.
creditCards
.
enabled
"
:
False
        
"
extensions
.
getAddons
.
cache
.
enabled
"
:
False
        
"
extensions
.
installDistroAddons
"
:
False
        
"
extensions
.
update
.
enabled
"
:
False
        
"
extensions
.
update
.
notifyUser
"
:
False
        
"
extensions
.
blocklist
.
detailsURL
"
:
(
            
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
blocklistDetailsURL
"
        
)
        
"
extensions
.
blocklist
.
itemURL
"
:
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
blocklistItemURL
"
        
"
extensions
.
hotfix
.
url
"
:
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
hotfixURL
"
        
"
extensions
.
systemAddon
.
update
.
enabled
"
:
False
        
"
extensions
.
update
.
background
.
url
"
:
(
            
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
updateBackgroundURL
"
        
)
        
"
extensions
.
update
.
url
"
:
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
updateURL
"
        
"
extensions
.
getAddons
.
discovery
.
api_url
"
:
"
data
:
"
        
"
extensions
.
getAddons
.
get
.
url
"
:
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
repositoryGetURL
"
        
"
extensions
.
getAddons
.
search
.
browseURL
"
:
(
            
"
http
:
/
/
%
(
server
)
s
/
extensions
-
dummy
/
repositoryBrowseURL
"
        
)
        
"
focusmanager
.
testmode
"
:
True
        
"
general
.
useragent
.
updates
.
enabled
"
:
False
        
"
geo
.
prompt
.
open_system_prefs
"
:
False
        
"
geo
.
provider
.
network
.
url
"
:
"
"
        
"
geo
.
provider
.
testing
"
:
True
        
"
geo
.
wifi
.
scan
"
:
False
        
"
gfx
.
webrender
.
all
"
:
True
        
"
idle
.
lastDailyNotification
"
:
-
1
        
"
identity
.
fxaccounts
.
auth
.
uri
"
:
"
https
:
/
/
{
server
}
/
dummy
/
fxa
"
        
"
media
.
gmp
-
manager
.
updateEnabled
"
:
False
        
"
media
.
sanity
-
test
.
disabled
"
:
True
        
"
media
.
volume_scale
"
:
"
0
.
01
"
        
"
mousewheel
.
allow_scrolling_more_than_one_page
"
:
True
        
"
network
.
captive
-
portal
-
service
.
enabled
"
:
False
        
"
network
.
connectivity
-
service
.
enabled
"
:
False
        
"
network
.
http
.
prompt
-
temp
-
redirect
"
:
False
        
"
network
.
manage
-
offline
-
status
"
:
False
        
"
network
.
sntp
.
pools
"
:
"
%
(
server
)
s
"
        
"
network
.
dns
.
native_https_query
"
:
False
        
"
privacy
.
trackingprotection
.
enabled
"
:
False
        
"
privacy
.
trackingprotection
.
pbmode
.
enabled
"
:
False
        
"
remote
.
prefs
.
recommended
"
:
False
        
"
security
.
certerrors
.
mitm
.
priming
.
enabled
"
:
False
        
"
security
.
notification_enable_delay
"
:
0
        
"
security
.
remote_settings
.
intermediates
.
enabled
"
:
False
        
"
services
.
settings
.
loglevel
"
:
"
off
"
        
"
security
.
webauthn
.
related_origin_requests_mode
"
:
1
        
"
services
.
settings
.
server
"
:
"
data
:
#
remote
-
settings
-
dummy
/
v1
"
        
"
signon
.
rememberSignons
"
:
False
        
"
signon
.
management
.
page
.
breach
-
alerts
.
enabled
"
:
False
        
"
signon
.
management
.
page
.
vulnerable
-
passwords
.
enabled
"
:
False
        
"
termsofuse
.
bypassNotification
"
:
True
        
"
toolkit
.
startup
.
max_resumed_crashes
"
:
-
1
        
"
toolkit
.
telemetry
.
server
"
:
"
https
:
/
/
%
(
server
)
s
/
telemetry
-
dummy
/
"
        
"
widget
.
windows
.
window_occlusion_tracking
.
enabled
"
:
False
    
}
    
_appdata_tmpdir
=
None
    
def
__init__
(
        
self
        
host
=
None
        
port
=
None
        
bin
=
None
        
profile
=
None
        
addons
=
None
        
app_args
=
None
        
debugger_info
=
None
        
symbols_path
=
None
        
gecko_log
=
None
        
prefs
=
None
        
workspace
=
None
        
verbose
=
0
        
headless
=
False
    
)
:
        
self
.
runner_class
=
Runner
        
self
.
app_args
=
app_args
or
[
]
        
self
.
debugger_info
=
debugger_info
        
self
.
runner
=
None
        
self
.
symbols_path
=
symbols_path
        
self
.
binary
=
bin
        
self
.
marionette_host
=
host
        
self
.
marionette_port
=
port
        
self
.
addons
=
addons
        
self
.
prefs
=
prefs
        
self
.
required_prefs
=
deepcopy
(
self
.
required_prefs
)
        
if
prefs
:
            
self
.
required_prefs
.
update
(
prefs
)
        
self
.
_gecko_log_option
=
gecko_log
        
self
.
_gecko_log
=
None
        
self
.
verbose
=
verbose
        
self
.
headless
=
headless
        
self
.
unresponsive_count
=
0
        
self
.
workspace
=
workspace
        
self
.
_profile
=
profile
    
property
    
def
gecko_log
(
self
)
:
        
if
self
.
_gecko_log
:
            
return
self
.
_gecko_log
        
path
=
self
.
_gecko_log_option
        
if
path
!
=
"
-
"
:
            
if
path
is
None
:
                
path
=
"
gecko
.
log
"
            
elif
os
.
path
.
isdir
(
path
)
:
                
fname
=
f
"
gecko
-
{
time
.
time
(
)
}
.
log
"
                
path
=
os
.
path
.
join
(
path
fname
)
            
path
=
os
.
path
.
realpath
(
path
)
            
if
os
.
access
(
path
os
.
F_OK
)
:
                
os
.
remove
(
path
)
        
self
.
_gecko_log
=
path
        
return
self
.
_gecko_log
    
property
    
def
profile
(
self
)
:
        
return
self
.
_profile
    
profile
.
setter
    
def
profile
(
self
value
)
:
        
self
.
_update_profile
(
value
)
    
def
_update_profile
(
self
profile
=
None
profile_name
=
None
)
:
        
"
"
"
Check
if
the
profile
has
to
be
created
or
replaced
.
        
:
param
profile
:
A
Profile
instance
to
be
used
.
        
:
param
name
:
Profile
name
to
be
used
in
the
path
.
        
"
"
"
        
if
self
.
runner
and
self
.
runner
.
is_running
(
)
:
            
raise
errors
.
MarionetteException
(
                
"
The
current
profile
can
only
be
updated
"
                
"
when
the
instance
is
not
running
"
            
)
        
if
isinstance
(
profile
Profile
)
:
            
if
hasattr
(
self
"
_profile
"
)
and
profile
is
self
.
_profile
:
                
return
        
else
:
            
profile_args
=
self
.
profile_args
            
profile_path
=
profile
            
if
isinstance
(
profile_path
str
)
:
                
profile_args
[
"
path_from
"
]
=
profile_path
                
profile_args
[
"
path_to
"
]
=
tempfile
.
mkdtemp
(
                    
suffix
=
f
"
.
{
profile_name
or
os
.
path
.
basename
(
profile_path
)
}
"
                    
dir
=
self
.
workspace
                
)
                
os
.
rmdir
(
profile_args
[
"
path_to
"
]
)
                
profile
=
Profile
.
clone
(
*
*
profile_args
)
            
else
:
                
profile_args
[
"
profile
"
]
=
tempfile
.
mkdtemp
(
                    
suffix
=
"
.
{
}
"
.
format
(
profile_name
or
"
mozrunner
"
)
                    
dir
=
self
.
workspace
                
)
                
profile
=
Profile
(
*
*
profile_args
)
                
profile
.
create_new
=
True
        
if
isinstance
(
self
.
profile
Profile
)
:
            
self
.
profile
.
cleanup
(
)
        
self
.
_profile
=
profile
    
def
switch_profile
(
self
profile_name
=
None
clone_from
=
None
)
:
        
"
"
"
Switch
the
profile
by
using
the
given
name
and
optionally
clone
it
.
        
Compared
to
:
attr
:
profile
this
method
allows
to
switch
the
profile
        
by
giving
control
over
the
profile
name
as
used
for
the
new
profile
.
It
        
also
always
creates
a
new
blank
profile
or
as
clone
of
an
existent
one
.
        
:
param
profile_name
:
Optional
name
of
the
profile
which
will
be
used
            
as
part
of
the
profile
path
(
folder
name
containing
the
profile
)
.
        
:
clone_from
:
Optional
if
specified
the
new
profile
will
be
cloned
            
based
on
the
given
profile
.
This
argument
can
be
an
instance
of
            
mozprofile
.
Profile
or
the
path
of
the
profile
.
        
"
"
"
        
if
isinstance
(
clone_from
Profile
)
:
            
clone_from
=
clone_from
.
profile
        
self
.
_update_profile
(
clone_from
profile_name
=
profile_name
)
    
property
    
def
profile_args
(
self
)
:
        
args
=
{
"
preferences
"
:
deepcopy
(
self
.
required_prefs
)
}
        
args
[
"
preferences
"
]
[
"
marionette
.
port
"
]
=
self
.
marionette_port
        
args
[
"
preferences
"
]
[
"
marionette
.
defaultPrefs
.
port
"
]
=
self
.
marionette_port
        
if
self
.
prefs
:
            
args
[
"
preferences
"
]
.
update
(
self
.
prefs
)
        
if
self
.
verbose
:
            
level
=
"
Trace
"
if
self
.
verbose
>
=
2
else
"
Debug
"
            
args
[
"
preferences
"
]
[
"
remote
.
log
.
level
"
]
=
level
        
if
"
-
jsdebugger
"
in
self
.
app_args
:
            
args
[
"
preferences
"
]
.
update
(
{
                
"
devtools
.
browsertoolbox
.
panel
"
:
"
jsdebugger
"
                
"
devtools
.
chrome
.
enabled
"
:
True
                
"
devtools
.
debugger
.
prompt
-
connection
"
:
False
                
"
devtools
.
debugger
.
remote
-
enabled
"
:
True
                
"
devtools
.
testing
"
:
True
            
}
)
        
if
self
.
addons
:
            
args
[
"
addons
"
]
=
self
.
addons
        
return
args
    
classmethod
    
def
create
(
cls
app
=
None
*
args
*
*
kwargs
)
:
        
try
:
            
if
not
app
and
kwargs
[
"
bin
"
]
is
not
None
:
                
app_id
=
mozversion
.
get_version
(
binary
=
kwargs
[
"
bin
"
]
)
[
"
application_id
"
]
                
app
=
app_ids
[
app_id
]
            
instance_class
=
apps
[
app
]
        
except
(
OSError
KeyError
)
:
            
exc
val
tb
=
sys
.
exc_info
(
)
            
msg
=
f
'
Application
"
{
app
}
"
unknown
(
should
be
one
of
{
list
(
apps
.
keys
(
)
)
}
)
'
            
raise
NotImplementedError
(
msg
)
.
with_traceback
(
tb
)
        
return
instance_class
(
*
args
*
*
kwargs
)
    
def
start
(
self
)
:
        
self
.
_update_profile
(
self
.
profile
)
        
self
.
runner
=
self
.
runner_class
(
*
*
self
.
_get_runner_args
(
)
)
        
debug_args
=
None
        
interactive
=
False
        
if
self
.
debugger_info
:
            
debug_args
=
[
self
.
debugger_info
.
path
]
+
self
.
debugger_info
.
args
            
interactive
=
self
.
debugger_info
.
interactive
        
self
.
runner
.
start
(
debug_args
interactive
)
    
def
_get_runner_args
(
self
)
:
        
process_args
=
{
            
"
processOutputLine
"
:
[
NullOutput
(
)
]
            
"
storeOutput
"
:
False
            
"
universal_newlines
"
:
True
        
}
        
if
self
.
gecko_log
=
=
"
-
"
:
            
if
getattr
(
sys
.
stdout
"
encoding
"
)
=
=
"
utf
-
8
"
:
                
process_args
[
"
stream
"
]
=
sys
.
stdout
            
elif
hasattr
(
sys
.
stdout
"
buffer
"
)
:
                
process_args
[
"
stream
"
]
=
codecs
.
getwriter
(
"
utf
-
8
"
)
(
sys
.
stdout
.
buffer
)
            
elif
isinstance
(
sys
.
stdout
io
.
TextIOBase
)
:
                
process_args
[
"
stream
"
]
=
sys
.
stdout
            
else
:
                
process_args
[
"
stream
"
]
=
codecs
.
getwriter
(
"
utf
-
8
"
)
(
sys
.
stdout
)
        
else
:
            
process_args
[
"
logfile
"
]
=
self
.
gecko_log
        
env
=
os
.
environ
.
copy
(
)
        
required_prefs_keys
=
list
(
self
.
required_prefs
.
keys
(
)
)
        
env
[
"
MOZ_MARIONETTE_REQUIRED_PREFS
"
]
=
json
.
dumps
(
required_prefs_keys
)
        
if
self
.
headless
:
            
env
[
"
MOZ_HEADLESS
"
]
=
"
1
"
            
env
[
"
DISPLAY
"
]
=
"
77
"
        
env
.
update
(
{
            
"
MOZ_CRASHREPORTER
"
:
"
1
"
            
"
MOZ_CRASHREPORTER_NO_REPORT
"
:
"
1
"
            
"
MOZ_CRASHREPORTER_SHUTDOWN
"
:
"
1
"
        
}
)
        
if
"
MOZ_APP_DATA
"
not
in
env
:
            
if
not
self
.
_appdata_tmpdir
:
                
self
.
_appdata_tmpdir
=
tempfile
.
mkdtemp
(
                    
suffix
=
"
.
moz
-
appdata
"
dir
=
self
.
workspace
                
)
            
env
[
"
MOZ_APP_DATA
"
]
=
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
_appdata_tmpdir
"
AppData
"
"
Roaming
"
)
            
)
            
env
[
"
MOZ_LOCAL_APP_DATA
"
]
=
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
_appdata_tmpdir
"
Local
"
)
            
)
        
if
env
.
get
(
"
MOZ_REMOTE_ALLOW_SYSTEM_ACCESS
"
)
is
None
:
            
env
.
update
(
{
"
MOZ_REMOTE_ALLOW_SYSTEM_ACCESS
"
:
"
1
"
}
)
        
args
=
{
            
"
binary
"
:
self
.
binary
            
"
profile
"
:
self
.
profile
            
"
cmdargs
"
:
self
.
app_args
+
[
"
-
marionette
"
]
            
"
env
"
:
env
            
"
symbols_path
"
:
self
.
symbols_path
            
"
process_args
"
:
process_args
        
}
        
if
sys
.
platform
.
startswith
(
"
darwin
"
)
:
            
args
[
"
process_class
"
]
=
ProcessHandler
        
return
args
    
def
close
(
self
clean
=
False
)
:
        
"
"
"
        
Kill
the
managed
Gecko
process
.
        
Depending
on
self
.
runner_class
setting
clean
to
True
may
also
kill
        
the
emulator
process
in
which
this
instance
is
running
.
        
:
param
clean
:
If
True
also
perform
runner
cleanup
.
        
"
"
"
        
if
self
.
runner
:
            
self
.
runner
.
stop
(
sig
=
self
.
kill_signal
)
            
if
clean
:
                
self
.
runner
.
cleanup
(
)
        
if
clean
:
            
if
isinstance
(
self
.
profile
Profile
)
:
                
self
.
profile
.
cleanup
(
)
            
self
.
profile
=
None
    
def
__del__
(
self
)
:
        
if
self
.
_appdata_tmpdir
and
os
.
path
.
exists
(
self
.
_appdata_tmpdir
)
:
            
shutil
.
rmtree
(
self
.
_appdata_tmpdir
ignore_errors
=
True
)
            
self
.
_appdata_tmpdir
=
None
    
def
restart
(
self
prefs
=
None
clean
=
True
)
:
        
"
"
"
        
Close
then
start
the
managed
Gecko
process
.
        
:
param
prefs
:
Dictionary
of
preference
names
and
values
.
        
:
param
clean
:
If
True
reset
the
profile
before
starting
.
        
"
"
"
        
if
prefs
:
            
self
.
prefs
=
prefs
        
else
:
            
self
.
prefs
=
None
        
self
.
close
(
clean
=
clean
)
        
self
.
start
(
)
    
def
update_process
(
self
pid
timeout
=
None
)
:
        
"
"
"
Update
the
process
to
track
when
the
application
re
-
launched
itself
"
"
"
        
if
sys
.
platform
.
startswith
(
"
darwin
"
)
:
            
returncode
=
self
.
runner
.
process_handler
.
update_process
(
pid
timeout
)
            
if
returncode
not
in
[
0
UNKNOWN_RETURNCODE
]
:
                
raise
OSError
(
                    
f
"
Old
process
inappropriately
quit
with
exit
code
:
{
returncode
}
"
                
)
        
else
:
            
returncode
=
self
.
runner
.
process_handler
.
check_for_detached
(
pid
)
class
FennecInstance
(
GeckoInstance
)
:
    
kill_signal
=
None
    
fennec_prefs
=
{
        
"
browser
.
dom
.
window
.
dump
.
enabled
"
:
True
        
"
devtools
.
console
.
stdout
.
chrome
"
:
True
        
"
browser
.
safebrowsing
.
update
.
enabled
"
:
False
        
"
browser
.
sessionstore
.
resume_from_crash
"
:
False
    
}
    
def
__init__
(
        
self
        
emulator_binary
=
None
        
avd_home
=
None
        
avd
=
None
        
adb_path
=
None
        
serial
=
None
        
connect_to_running_emulator
=
False
        
package_name
=
None
        
env
=
None
        
*
args
        
*
*
kwargs
    
)
:
        
required_prefs
=
deepcopy
(
FennecInstance
.
fennec_prefs
)
        
required_prefs
.
update
(
kwargs
.
get
(
"
prefs
"
{
}
)
)
        
super
(
)
.
__init__
(
*
args
*
*
kwargs
)
        
self
.
required_prefs
.
update
(
required_prefs
)
        
self
.
runner_class
=
FennecEmulatorRunner
        
self
.
_package_name
=
package_name
        
self
.
emulator_binary
=
emulator_binary
        
self
.
avd_home
=
avd_home
        
self
.
adb_path
=
adb_path
        
self
.
avd
=
avd
        
self
.
env
=
env
        
self
.
serial
=
serial
        
self
.
connect_to_running_emulator
=
connect_to_running_emulator
    
property
    
def
package_name
(
self
)
:
        
"
"
"
        
Name
of
app
to
run
on
emulator
.
        
Note
that
FennecInstance
does
not
use
self
.
binary
        
"
"
"
        
if
self
.
_package_name
is
None
:
            
self
.
_package_name
=
"
org
.
mozilla
.
fennec
"
            
user
=
os
.
getenv
(
"
USER
"
)
            
if
user
:
                
self
.
_package_name
+
=
"
_
"
+
user
        
return
self
.
_package_name
    
def
start
(
self
)
:
        
self
.
_update_profile
(
self
.
profile
)
        
self
.
runner
=
self
.
runner_class
(
*
*
self
.
_get_runner_args
(
)
)
        
try
:
            
if
self
.
connect_to_running_emulator
:
                
self
.
runner
.
device
.
connect
(
)
            
self
.
runner
.
start
(
)
        
except
Exception
:
            
exc_cls
exc
tb
=
sys
.
exc_info
(
)
            
raise
exc_cls
(
                
f
"
Error
possibly
due
to
runner
or
device
args
:
{
exc
}
"
            
)
.
with_traceback
(
tb
)
        
self
.
runner
.
device
.
device
.
forward
(
            
local
=
f
"
tcp
:
{
self
.
marionette_port
}
"
            
remote
=
f
"
tcp
:
{
self
.
marionette_port
}
"
        
)
    
def
_get_runner_args
(
self
)
:
        
process_args
=
{
            
"
processOutputLine
"
:
[
NullOutput
(
)
]
            
"
storeOutput
"
:
False
            
"
universal_newlines
"
:
True
        
}
        
env
=
{
}
if
self
.
env
is
None
else
self
.
env
.
copy
(
)
        
runner_args
=
{
            
"
app
"
:
self
.
package_name
            
"
avd_home
"
:
self
.
avd_home
            
"
adb_path
"
:
self
.
adb_path
            
"
binary
"
:
self
.
emulator_binary
            
"
env
"
:
env
            
"
profile
"
:
self
.
profile
            
"
cmdargs
"
:
[
"
-
marionette
"
]
+
self
.
app_args
            
"
symbols_path
"
:
self
.
symbols_path
            
"
process_args
"
:
process_args
            
"
logdir
"
:
self
.
workspace
or
os
.
getcwd
(
)
            
"
serial
"
:
self
.
serial
        
}
        
if
self
.
avd
:
            
runner_args
[
"
avd
"
]
=
self
.
avd
        
return
runner_args
    
def
close
(
self
clean
=
False
)
:
        
"
"
"
        
Kill
the
managed
Gecko
process
.
        
If
clean
is
True
and
the
Fennec
instance
is
running
in
an
        
emulator
managed
by
mozrunner
this
will
stop
the
emulator
.
        
:
param
clean
:
If
True
also
perform
runner
cleanup
.
        
"
"
"
        
super
(
)
.
close
(
clean
)
        
if
clean
and
self
.
runner
and
self
.
runner
.
device
.
connected
:
            
try
:
                
self
.
runner
.
device
.
device
.
remove_forwards
(
f
"
tcp
:
{
self
.
marionette_port
}
"
)
                
self
.
unresponsive_count
=
0
            
except
Exception
:
                
self
.
unresponsive_count
+
=
1
                
traceback
.
print_exception
(
*
sys
.
exc_info
(
)
)
class
DesktopInstance
(
GeckoInstance
)
:
    
desktop_prefs
=
{
        
"
app
.
update
.
checkInstallTime
"
:
False
        
"
app
.
update
.
disabledForTesting
"
:
True
        
"
app
.
update
.
auto
"
:
False
        
"
browser
.
backup
.
enabled
"
:
False
        
"
browser
.
dom
.
window
.
dump
.
enabled
"
:
True
        
"
devtools
.
console
.
stdout
.
chrome
"
:
True
        
"
browser
.
download
.
focusPanelOnOpen
"
:
False
        
"
browser
.
download
.
panel
.
shown
"
:
True
        
"
browser
.
EULA
.
override
"
:
True
        
"
browser
.
ml
.
enable
"
:
False
        
"
browser
.
newtabpage
.
activity
-
stream
.
testing
.
shouldInitializeFeeds
"
:
False
        
"
browser
.
newtabpage
.
activity
-
stream
.
widgets
.
enabled
"
:
False
        
"
browser
.
pagethumbnails
.
capturing_disabled
"
:
True
        
"
browser
.
preonboarding
.
enabled
"
:
False
        
"
browser
.
safebrowsing
.
update
.
enabled
"
:
False
        
"
browser
.
search
.
update
"
:
False
        
"
browser
.
sessionstore
.
resume_from_crash
"
:
False
        
"
browser
.
shell
.
checkDefaultBrowser
"
:
False
        
"
browser
.
startup
.
couldRestoreSession
.
count
"
:
-
1
        
"
browser
.
startup
.
homepage_override
.
mstone
"
:
"
ignore
"
        
"
browser
.
startup
.
page
"
:
0
        
"
browser
.
tabs
.
remote
.
unloadDelayMs
"
:
0
        
"
browser
.
tabs
.
unloadOnLowMemory
"
:
False
        
"
browser
.
tabs
.
warnOnClose
"
:
False
        
"
browser
.
tabs
.
warnOnCloseOtherTabs
"
:
False
        
"
browser
.
tabs
.
warnOnOpen
"
:
False
        
"
browser
.
toolbars
.
bookmarks
.
visibility
"
:
"
never
"
        
"
browser
.
uitour
.
enabled
"
:
False
        
"
browser
.
urlbar
.
merino
.
endpointURL
"
:
"
"
        
"
browser
.
urlbar
.
merino
.
ohttpConfigURL
"
:
"
"
        
"
browser
.
urlbar
.
merino
.
ohttpRelayURL
"
:
"
"
        
"
browser
.
urlbar
.
suggest
.
searches
"
:
False
        
"
browser
.
warnOnQuit
"
:
False
        
"
threads
.
lower_mainthread_priority_in_background
.
enabled
"
:
False
        
"
dom
.
ipc
.
processPriorityManager
.
enabled
"
:
False
        
"
places
.
semanticHistory
.
featureGate
"
:
False
        
"
startup
.
homepage_welcome_url
"
:
"
about
:
blank
"
        
"
startup
.
homepage_welcome_url
.
additional
"
:
"
"
    
}
    
def
__init__
(
self
*
args
*
*
kwargs
)
:
        
required_prefs
=
deepcopy
(
DesktopInstance
.
desktop_prefs
)
        
required_prefs
.
update
(
kwargs
.
get
(
"
prefs
"
{
}
)
)
        
super
(
)
.
__init__
(
*
args
*
*
kwargs
)
        
self
.
required_prefs
.
update
(
required_prefs
)
class
ThunderbirdInstance
(
GeckoInstance
)
:
    
def
__init__
(
self
*
args
*
*
kwargs
)
:
        
super
(
)
.
__init__
(
*
args
*
*
kwargs
)
        
try
:
            
from
.
thunderbirdinstance
import
thunderbird_prefs
        
except
ImportError
:
            
try
:
                
here
=
os
.
path
.
dirname
(
__file__
)
                
sys
.
path
.
append
(
                    
os
.
path
.
join
(
here
"
.
.
/
.
.
/
.
.
/
.
.
/
comm
/
testing
/
marionette
"
)
                
)
                
from
thunderbirdinstance
import
thunderbird_prefs
            
except
ImportError
:
                
thunderbird_prefs
=
{
}
        
self
.
required_prefs
.
update
(
thunderbird_prefs
)
class
NullOutput
:
    
def
__call__
(
self
line
)
:
        
pass
apps
=
{
    
"
fennec
"
:
FennecInstance
    
"
fxdesktop
"
:
DesktopInstance
    
"
thunderbird
"
:
ThunderbirdInstance
}
app_ids
=
{
    
"
{
aa3c5121
-
dab2
-
40e2
-
81ca
-
7ea25febc110
}
"
:
"
fennec
"
    
"
{
ec8030f7
-
c20a
-
464f
-
9b0e
-
13a3a9e97384
}
"
:
"
fxdesktop
"
    
"
{
3550f703
-
e582
-
4d05
-
9a08
-
453d09bdfdc6
}
"
:
"
thunderbird
"
}
