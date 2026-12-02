import
json
from
argparse
import
ArgumentParser
ALL_HARNESSES
=
[
    
"
common
"
    
"
condprof
"
    
"
mochitest
"
    
"
mochitest
-
perftest
"
    
"
reftest
"
    
"
xpcshell
"
    
"
cppunittest
"
    
"
jittest
"
    
"
mozbase
"
    
"
web
-
platform
"
    
"
talos
"
    
"
raptor
"
    
"
awsy
"
    
"
gtest
"
    
"
updater
-
dep
"
    
"
jsreftest
"
    
"
perftests
"
    
"
fuzztest
"
    
"
trainhop
"
]
PACKAGE_SPECIFIED_HARNESSES
=
[
    
"
condprof
"
    
"
cppunittest
"
    
"
mochitest
"
    
"
mochitest
-
perftest
"
    
"
reftest
"
    
"
xpcshell
"
    
"
web
-
platform
"
    
"
talos
"
    
"
raptor
"
    
"
awsy
"
    
"
updater
-
dep
"
    
"
jittest
"
    
"
jsreftest
"
    
"
perftests
"
    
"
fuzztest
"
    
"
trainhop
"
]
OPTIONAL_PACKAGES
=
[
    
"
gtest
"
]
HARNESSES_NEEDING_TRAINHOP
=
{
    
"
mochitest
"
    
"
trainhop
"
}
def
parse_args
(
)
:
    
parser
=
ArgumentParser
(
        
description
=
"
Generate
a
test_packages
.
json
file
to
tell
automation
which
harnesses
"
        
"
require
which
test
packages
.
"
    
)
    
parser
.
add_argument
(
        
"
-
-
common
"
        
required
=
True
        
action
=
"
store
"
        
dest
=
"
tests_common
"
        
help
=
'
Name
of
the
"
common
"
archive
a
package
to
be
used
by
all
harnesses
.
'
    
)
    
parser
.
add_argument
(
        
"
-
-
jsshell
"
        
required
=
True
        
action
=
"
store
"
        
dest
=
"
jsshell
"
        
help
=
"
Name
of
the
jsshell
zip
.
"
    
)
    
for
harness
in
PACKAGE_SPECIFIED_HARNESSES
:
        
parser
.
add_argument
(
            
"
-
-
%
s
"
%
harness
            
required
=
False
            
action
=
"
store
"
            
dest
=
harness
            
help
=
"
Name
of
the
%
s
zip
.
"
%
harness
        
)
    
for
harness
in
OPTIONAL_PACKAGES
:
        
parser
.
add_argument
(
            
"
-
-
%
s
"
%
harness
            
required
=
False
            
action
=
"
store
"
            
dest
=
harness
            
help
=
"
Name
of
the
%
s
zip
.
"
%
harness
        
)
    
parser
.
add_argument
(
        
"
-
-
dest
-
file
"
        
required
=
True
        
action
=
"
store
"
        
dest
=
"
destfile
"
        
help
=
"
Path
to
the
output
file
to
be
written
.
"
    
)
    
return
parser
.
parse_args
(
)
def
generate_package_data
(
args
)
:
    
tests_common
=
args
.
tests_common
    
jsshell
=
args
.
jsshell
    
harness_requirements
=
dict
(
[
(
k
[
tests_common
]
)
for
k
in
ALL_HARNESSES
]
)
    
condprof
=
args
.
condprof
    
trainhop
=
args
.
trainhop
    
if
args
.
jittest
:
        
harness_requirements
[
"
jittest
"
]
.
append
(
jsshell
)
    
if
args
.
jsreftest
and
args
.
reftest
:
        
harness_requirements
[
"
jsreftest
"
]
.
append
(
args
.
reftest
)
    
if
condprof
:
        
harness_requirements
[
"
common
"
]
.
append
(
condprof
)
    
for
harness
in
PACKAGE_SPECIFIED_HARNESSES
+
OPTIONAL_PACKAGES
:
        
pkg_name
=
getattr
(
args
harness
None
)
        
if
pkg_name
is
None
:
            
continue
        
harness_requirements
[
harness
]
.
append
(
pkg_name
)
        
if
condprof
:
            
harness_requirements
[
harness
]
.
append
(
condprof
)
        
if
harness
in
HARNESSES_NEEDING_TRAINHOP
and
trainhop
:
            
harness_requirements
[
harness
]
.
append
(
trainhop
)
    
return
harness_requirements
if
__name__
=
=
"
__main__
"
:
    
args
=
parse_args
(
)
    
packages_data
=
generate_package_data
(
args
)
    
with
open
(
args
.
destfile
"
w
"
)
as
of
:
        
json
.
dump
(
packages_data
of
indent
=
4
)
