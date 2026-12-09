"
"
"
Functions
to
download
install
setup
and
use
the
mitmproxy
playback
tool
"
"
"
import
os
import
sys
from
pathlib
import
Path
import
mozinfo
from
mozproxy
.
backends
.
mitm
.
mitm
import
Mitmproxy
from
mozproxy
.
utils
import
LOG
POLICIES_CONTENT_ON
=
"
"
"
{
  
"
policies
"
:
{
    
"
Certificates
"
:
{
      
"
Install
"
:
[
"
%
(
cert
)
s
"
]
    
}
    
"
Proxy
"
:
{
      
"
Mode
"
:
"
manual
"
      
"
HTTPProxy
"
:
"
%
(
host
)
s
:
%
(
port
)
d
"
      
"
SSLProxy
"
:
"
%
(
host
)
s
:
%
(
port
)
d
"
      
"
Passthrough
"
:
"
%
(
host
)
s
"
      
"
Locked
"
:
true
    
}
  
}
}
"
"
"
POLICIES_CONTENT_DIRECT
=
"
"
"
{
  
"
policies
"
:
{
    
"
Certificates
"
:
{
      
"
Install
"
:
[
"
%
(
cert
)
s
"
]
    
}
    
"
Proxy
"
:
{
      
"
Mode
"
:
"
none
"
      
"
Locked
"
:
true
    
}
  
}
}
"
"
"
POLICIES_CONTENT_OFF
=
"
"
"
{
  
"
policies
"
:
{
    
"
Proxy
"
:
{
      
"
Mode
"
:
"
none
"
      
"
Locked
"
:
false
    
}
  
}
}
"
"
"
try
:
    
DEFAULT_CERT_PATH
=
str
(
        
Path
(
os
.
getenv
(
"
HOME
"
)
"
.
mitmproxy
"
"
mitmproxy
-
ca
-
cert
.
cer
"
)
    
)
except
Exception
:
    
DEFAULT_CERT_PATH
=
str
(
        
Path
(
            
os
.
getenv
(
"
HOMEDRIVE
"
)
            
os
.
getenv
(
"
HOMEPATH
"
)
            
"
.
mitmproxy
"
            
"
mitmproxy
-
ca
-
cert
.
cer
"
        
)
    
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
and
"
/
"
in
DEFAULT_CERT_PATH
:
    
DEFAULT_CERT_PATH
=
DEFAULT_CERT_PATH
.
replace
(
"
/
"
"
\
\
"
)
class
MitmproxyDesktop
(
Mitmproxy
)
:
    
def
setup
(
self
)
:
        
"
"
"
        
Installs
certificates
.
        
For
Firefox
we
need
to
install
the
generated
mitmproxy
CA
cert
.
For
        
Chromium
this
is
not
necessary
as
it
will
be
started
with
the
        
-
-
ignore
-
certificate
-
errors
cmd
line
arg
.
        
"
"
"
        
if
not
self
.
config
[
"
app
"
]
=
=
"
firefox
"
:
            
return
        
self
.
install_mitmproxy_cert
(
self
.
browser_path
)
    
def
install_mitmproxy_cert
(
self
browser_path
)
:
        
"
"
"
Install
the
CA
certificate
generated
by
mitmproxy
into
Firefox
        
1
.
Create
a
dir
called
'
distribution
'
in
the
same
directory
as
the
Firefox
executable
        
2
.
Create
the
policies
.
json
file
inside
that
folder
;
which
points
to
the
certificate
           
location
and
turns
on
the
the
browser
proxy
settings
        
"
"
"
        
LOG
.
info
(
"
Installing
mitmproxy
CA
certificate
into
Firefox
"
)
        
self
.
wait_for_ca_cert
(
DEFAULT_CERT_PATH
)
        
self
.
policies_dir
=
str
(
Path
(
browser_path
)
.
parent
)
        
if
"
mac
"
in
self
.
config
[
"
platform
"
]
:
            
self
.
policies_dir
=
str
(
Path
(
self
.
policies_dir
[
:
-
6
]
"
Resources
"
)
)
        
self
.
policies_dir
=
str
(
Path
(
self
.
policies_dir
"
distribution
"
)
)
        
self
.
cert_path
=
DEFAULT_CERT_PATH
        
if
mozinfo
.
os
=
=
"
win
"
:
            
self
.
cert_path
=
self
.
cert_path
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
not
Path
(
self
.
policies_dir
)
.
exists
(
)
:
            
LOG
.
info
(
f
"
creating
folder
:
{
self
.
policies_dir
}
"
)
            
Path
(
self
.
policies_dir
)
.
mkdir
(
parents
=
True
)
        
else
:
            
LOG
.
info
(
f
"
folder
already
exists
:
{
self
.
policies_dir
}
"
)
        
self
.
write_policies_json
(
            
self
.
policies_dir
policies_content
=
self
.
_policies_content
(
)
        
)
        
if
not
self
.
is_mitmproxy_cert_installed
(
)
:
            
LOG
.
error
(
                
"
Aborting
:
failed
to
install
mitmproxy
CA
cert
into
Firefox
desktop
"
            
)
            
self
.
stop_mitmproxy_playback
(
)
            
sys
.
exit
(
)
    
def
_policies_content
(
self
)
:
        
if
self
.
playback_mode
=
=
"
direct
"
:
            
return
POLICIES_CONTENT_DIRECT
%
{
"
cert
"
:
self
.
cert_path
}
        
return
POLICIES_CONTENT_ON
%
{
            
"
cert
"
:
self
.
cert_path
            
"
host
"
:
self
.
host
            
"
port
"
:
self
.
port
        
}
    
def
write_policies_json
(
self
location
policies_content
)
:
        
policies_file
=
Path
(
location
"
policies
.
json
"
)
        
LOG
.
info
(
f
"
writing
:
{
policies_file
}
"
)
        
with
open
(
policies_file
"
w
"
)
as
fd
:
            
fd
.
write
(
policies_content
)
    
def
read_policies_json
(
self
location
)
:
        
policies_file
=
Path
(
location
"
policies
.
json
"
)
        
LOG
.
info
(
f
"
reading
:
{
policies_file
}
"
)
        
with
open
(
policies_file
)
as
fd
:
            
return
fd
.
read
(
)
    
def
is_mitmproxy_cert_installed
(
self
)
:
        
"
"
"
Verify
mitmxproy
CA
cert
was
added
to
Firefox
"
"
"
        
try
:
            
contents
=
self
.
read_policies_json
(
self
.
policies_dir
)
            
LOG
.
info
(
"
Firefox
policies
file
contents
:
"
)
            
LOG
.
info
(
contents
)
            
if
self
.
_policies_content
(
)
in
contents
:
                
LOG
.
info
(
"
Verified
mitmproxy
CA
certificate
is
installed
in
Firefox
"
)
            
else
:
                
return
False
        
except
Exception
as
e
:
            
LOG
.
info
(
f
"
failed
to
read
Firefox
policies
file
exeption
:
{
e
}
"
)
            
return
False
        
return
True
    
def
stop
(
self
)
:
        
LOG
.
info
(
"
MitmproxyDesktop
stop
!
!
"
)
        
super
(
)
.
stop
(
)
        
self
.
turn_off_browser_proxy
(
)
    
def
turn_off_browser_proxy
(
self
)
:
        
"
"
"
Turn
off
the
browser
proxy
that
was
used
for
mitmproxy
playback
.
In
Firefox
        
we
need
to
change
the
autoconfig
files
to
revert
the
proxy
;
for
Chromium
the
proxy
        
was
setup
on
the
cmd
line
so
nothing
is
required
here
.
"
"
"
        
if
self
.
config
[
"
app
"
]
=
=
"
firefox
"
and
self
.
policies_dir
is
not
None
:
            
LOG
.
info
(
"
Turning
off
the
browser
proxy
"
)
            
self
.
write_policies_json
(
                
self
.
policies_dir
policies_content
=
POLICIES_CONTENT_OFF
            
)
