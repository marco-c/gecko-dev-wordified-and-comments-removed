import
os
import
subprocess
import
sys
from
pathlib
import
Path
import
etlparser
import
xtalos
from
xperf_analyzer
import
(
    
ProcessStart
    
SessionStoreWindowRestored
    
XPerfAttribute
    
XPerfFile
    
XPerfInterval
)
def
run_session_restore_analysis
(
debug
=
False
*
*
kwargs
)
:
    
required
=
(
"
csv_filename
"
"
outputFile
"
)
    
for
r
in
required
:
        
if
r
not
in
kwargs
:
            
raise
xtalos
.
XTalosError
(
f
"
{
r
}
required
"
)
    
output_path
=
Path
(
kwargs
[
"
outputFile
"
]
)
    
final_output_file
=
str
(
        
output_path
.
with_name
(
            
f
"
{
output_path
.
stem
}
_session_restore_stats
{
output_path
.
suffix
}
"
        
)
    
)
    
output
=
"
time_to_session_store_window_restored_ms
\
n
"
    
with
XPerfFile
(
csvfile
=
kwargs
[
"
csv_filename
"
]
debug
=
debug
)
as
xperf
:
        
fx_start
=
ProcessStart
(
"
firefox
.
exe
"
)
        
ss_window_restored
=
SessionStoreWindowRestored
(
)
        
interval
=
XPerfInterval
(
fx_start
ss_window_restored
)
        
xperf
.
add_attr
(
interval
)
        
xperf
.
analyze
(
)
        
results
=
interval
.
get_results
(
)
        
if
results
!
=
{
}
:
            
output
+
=
f
"
{
results
[
XPerfAttribute
.
RESULT
]
:
.
3f
}
\
n
"
    
with
open
(
final_output_file
"
w
"
)
as
out
:
        
out
.
write
(
output
)
    
if
debug
:
        
etlparser
.
uploadFile
(
final_output_file
)
def
stop
(
xperf_path
debug
=
False
)
:
    
xperf_cmd
=
[
xperf_path
"
-
stop
"
"
-
stop
"
"
talos_ses
"
]
    
if
debug
:
        
print
(
f
"
executing
'
{
subprocess
.
list2cmdline
(
xperf_cmd
)
}
'
"
)
    
subprocess
.
call
(
xperf_cmd
)
def
stop_from_config
(
config_file
=
None
debug
=
False
*
*
kwargs
)
:
    
"
"
"
stop
xperf
and
parse
its
output
using
a
JSON
config
file
"
"
"
    
required
=
{
        
"
xperf_path
"
:
"
xperf_path
not
given
"
        
"
etl_filename
"
:
"
No
etl_filename
given
"
    
}
    
for
key
in
required
:
        
if
key
not
in
kwargs
:
            
kwargs
[
key
]
=
None
    
if
config_file
:
        
kwargs
=
xtalos
.
options_from_config
(
kwargs
config_file
)
    
for
key
msg
in
required
.
items
(
)
:
        
if
not
kwargs
.
get
(
key
)
:
            
raise
xtalos
.
XTalosError
(
msg
)
    
if
not
Path
(
kwargs
[
"
xperf_path
"
]
)
.
exists
(
)
:
        
raise
xtalos
.
XTalosError
(
            
f
"
ERROR
:
xperf_path
'
{
kwargs
[
'
xperf_path
'
]
}
'
does
not
exist
"
        
)
    
stopargs
=
{
}
    
stopargs
[
"
xperf_path
"
]
=
kwargs
[
"
xperf_path
"
]
    
stopargs
[
"
debug
"
]
=
debug
    
stop
(
*
*
stopargs
)
    
etlparser
.
etlparser_from_config
(
        
config_file
        
approot
=
kwargs
[
"
approot
"
]
        
error_filename
=
kwargs
[
"
error_filename
"
]
        
processID
=
kwargs
[
"
processID
"
]
    
)
    
csv_base
=
f
"
{
kwargs
[
'
etl_filename
'
]
}
.
csv
"
    
run_session_restore_analysis
(
csv_filename
=
csv_base
debug
=
debug
*
*
kwargs
)
    
if
not
debug
:
        
os
.
remove
(
csv_base
)
def
main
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
xtalos
.
XtalosOptions
(
)
    
args
=
parser
.
parse_args
(
args
)
    
try
:
        
stop_from_config
(
            
config_file
=
args
.
configFile
            
debug
=
args
.
debug_level
>
=
xtalos
.
DEBUG_INFO
            
*
*
args
.
__dict__
        
)
    
except
xtalos
.
XTalosError
as
e
:
        
parser
.
error
(
str
(
e
)
)
if
__name__
=
=
"
__main__
"
:
    
main
(
)
