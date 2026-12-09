import
os
import
sys
from
types
import
SimpleNamespace
import
mozunit
import
pytest
from
mozlog
.
structuredlog
import
StructuredLogger
sys
.
path
.
insert
(
0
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
os
.
path
.
abspath
(
__file__
)
)
)
)
import
runreftest
MANIFEST_A
=
"
file
:
/
/
/
tests
/
a
/
reftest
.
list
"
MANIFEST_B
=
"
file
:
/
/
/
tests
/
b
/
reftest
.
list
"
pytest
.
fixture
def
reftest
(
request
)
:
    
reftest
=
runreftest
.
RefTest
(
"
reftest
"
)
    
reftest
.
log
=
StructuredLogger
(
request
.
node
.
name
)
    
reftest
.
records
=
[
]
    
reftest
.
log
.
add_handler
(
reftest
.
records
.
append
)
    
reftest
.
outputHandler
=
SimpleNamespace
(
results
=
{
}
)
    
reftest
.
getGtkTheme
=
lambda
:
"
"
    
reftest
.
gtkTheme
=
"
"
    
reftest
.
getActiveTests
=
lambda
manifests
options
:
[
        
{
            
"
manifest
"
:
MANIFEST_A
            
"
manifestID
"
:
"
a
/
reftest
.
list
"
            
"
identifier
"
:
"
a
.
html
"
        
}
        
{
            
"
manifest
"
:
MANIFEST_B
            
"
manifestID
"
:
"
b
/
reftest
.
list
"
            
"
identifier
"
:
"
b
.
html
"
        
}
    
]
    
reftest
.
options
=
SimpleNamespace
(
        
debugger
=
None
        
timeout
=
300
        
symbolsPath
=
None
        
suite
=
"
reftest
"
    
)
    
return
reftest
def
test_browser_launch_is_attributed_to_its_manifest
(
reftest
)
:
    
"
"
"
Crashes
before
a
manifest
'
s
first
test
are
logged
with
that
manifest
'
s
    
group
and
name
not
with
what
the
previous
manifest
left
behind
.
"
"
"
    
launches
=
[
]
    
def
run_app
(
options
tests
*
*
kwargs
)
:
        
launches
.
append
(
(
reftest
.
lastTestSeen
reftest
.
currentManifestID
)
)
        
reftest
.
lastTestSeen
=
tests
[
-
1
]
[
"
identifier
"
]
        
return
1
    
reftest
.
runApp
=
run_app
    
reftest
.
runSerialTests
(
[
]
reftest
.
options
)
    
assert
launches
=
=
[
        
(
"
a
/
reftest
.
list
"
"
a
/
reftest
.
list
"
)
        
(
"
b
/
reftest
.
list
"
"
b
/
reftest
.
list
"
)
    
]
def
test_group_and_suite_are_ended_when_the_run_aborts
(
reftest
)
:
    
def
run_app
(
options
tests
*
*
kwargs
)
:
        
raise
OSError
(
"
no
connection
"
)
    
reftest
.
runApp
=
run_app
    
with
pytest
.
raises
(
OSError
)
:
        
reftest
.
runSerialTests
(
[
]
reftest
.
options
)
    
assert
[
r
[
"
action
"
]
for
r
in
reftest
.
records
]
=
=
[
        
"
suite_start
"
        
"
group_start
"
        
"
log
"
        
"
group_end
"
        
"
suite_end
"
    
]
if
__name__
=
=
"
__main__
"
:
    
mozunit
.
main
(
)
