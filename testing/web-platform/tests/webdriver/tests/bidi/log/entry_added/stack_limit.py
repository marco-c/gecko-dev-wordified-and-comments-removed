import
pytest
from
webdriver
.
bidi
.
modules
.
script
import
ContextTarget
pytestmark
=
pytest
.
mark
.
asyncio
async
def
test_console_near_stack_limit
(
bidi_session
subscribe_events
top_context
inline
)
:
    
await
subscribe_events
(
events
=
[
"
log
.
entryAdded
"
]
)
    
url
=
inline
(
        
"
"
"
        
<
script
>
            
function
recurse
(
)
{
                
try
{
                    
recurse
(
)
;
                
}
catch
{
                    
console
.
log
(
{
}
)
;
                
}
            
}
            
recurse
(
)
;
        
<
/
script
>
        
"
"
"
    
)
    
await
bidi_session
.
browsing_context
.
navigate
(
        
context
=
top_context
[
"
context
"
]
url
=
url
wait
=
"
complete
"
    
)
    
result
=
await
bidi_session
.
script
.
evaluate
(
        
expression
=
"
(
{
foo
:
'
bar
'
}
)
"
        
await_promise
=
False
        
target
=
ContextTarget
(
top_context
[
"
context
"
]
)
    
)
    
assert
result
=
=
{
"
type
"
:
"
object
"
"
value
"
:
[
[
"
foo
"
{
"
type
"
:
"
string
"
"
value
"
:
"
bar
"
}
]
]
}
