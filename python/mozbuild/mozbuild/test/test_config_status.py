import
gc
import
unittest
from
unittest
import
mock
from
mozunit
import
main
from
mozbuild
.
config_status
import
_freeze_gc_survivors
class
TestFreezeGCSurvivors
(
unittest
.
TestCase
)
:
    
def
test_freeze_gc_survivors
(
self
)
:
        
callbacks
=
list
(
gc
.
callbacks
)
        
with
mock
.
patch
.
object
(
gc
"
freeze
"
)
as
freeze
:
            
with
_freeze_gc_survivors
(
)
:
                
gc
.
collect
(
0
)
                
freeze
.
assert_not_called
(
)
                
gc
.
collect
(
)
                
freeze
.
assert_called_once_with
(
)
            
gc
.
collect
(
)
            
freeze
.
assert_called_once_with
(
)
        
self
.
assertEqual
(
gc
.
callbacks
callbacks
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
