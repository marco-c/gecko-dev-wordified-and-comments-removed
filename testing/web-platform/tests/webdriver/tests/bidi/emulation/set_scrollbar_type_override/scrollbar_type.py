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
test_scrollbar_type_overlay
(
    
bidi_session
new_tab
get_scrollbar_width
default_scrollbar_width
)
:
    
assert
await
get_scrollbar_width
(
new_tab
)
=
=
default_scrollbar_width
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
"
overlay
"
    
)
    
assert
await
get_scrollbar_width
(
new_tab
)
=
=
0
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
None
    
)
    
assert
await
get_scrollbar_width
(
new_tab
)
=
=
default_scrollbar_width
async
def
test_scrollbar_type_classic
(
    
bidi_session
new_tab
get_scrollbar_width
default_scrollbar_width
)
:
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
"
classic
"
    
)
    
assert
await
get_scrollbar_width
(
new_tab
)
>
0
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
None
    
)
    
assert
await
get_scrollbar_width
(
new_tab
)
=
=
default_scrollbar_width
async
def
test_existing_page_scrollbar
(
bidi_session
new_tab
inline
)
:
    
await
bidi_session
.
browsing_context
.
navigate
(
        
context
=
new_tab
[
"
context
"
]
        
url
=
inline
(
"
<
div
style
=
'
height
:
10000px
'
>
foo
<
/
div
>
"
)
        
wait
=
"
complete
"
    
)
    
async
def
get_page_scrollbar_width
(
)
:
        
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
window
.
innerWidth
-
document
.
documentElement
.
clientWidth
"
            
target
=
ContextTarget
(
new_tab
[
"
context
"
]
)
            
await_promise
=
False
        
)
        
return
result
[
"
value
"
]
    
default_page_scrollbar_width
=
await
get_page_scrollbar_width
(
)
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
"
overlay
"
    
)
    
assert
await
get_page_scrollbar_width
(
)
=
=
0
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
"
classic
"
    
)
    
assert
await
get_page_scrollbar_width
(
)
>
0
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
None
    
)
    
assert
await
get_page_scrollbar_width
(
)
=
=
default_page_scrollbar_width
pytest
.
mark
.
parametrize
(
    
"
content_height
"
[
"
1000px
"
"
10px
"
]
ids
=
[
"
scrollable
"
"
not_scrollable
"
]
)
async
def
test_existing_element_scrollbar
(
bidi_session
new_tab
inline
content_height
)
:
    
await
bidi_session
.
browsing_context
.
navigate
(
        
context
=
new_tab
[
"
context
"
]
        
url
=
inline
(
            
"
<
div
id
=
'
scroller
'
style
=
'
overflow
-
y
:
scroll
;
width
:
200px
;
height
:
100px
'
>
"
            
f
"
<
div
id
=
'
content
'
style
=
'
height
:
{
content_height
}
'
>
foo
<
/
div
>
<
/
div
>
"
        
)
        
wait
=
"
complete
"
    
)
    
async
def
evaluate
(
expression
)
:
        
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
expression
            
target
=
ContextTarget
(
new_tab
[
"
context
"
]
)
            
await_promise
=
False
        
)
        
return
result
[
"
value
"
]
    
async
def
get_element_scrollbar_width
(
)
:
        
return
await
evaluate
(
            
"
(
scroller
=
>
scroller
.
offsetWidth
-
scroller
.
clientWidth
)
(
document
.
getElementById
(
'
scroller
'
)
)
"
        
)
    
async
def
assert_laid_out_for_scrollbar
(
)
:
        
assert
await
evaluate
(
            
"
document
.
getElementById
(
'
content
'
)
.
getBoundingClientRect
(
)
.
width
"
        
)
=
=
await
evaluate
(
"
document
.
getElementById
(
'
scroller
'
)
.
clientWidth
"
)
    
default_width
=
await
get_element_scrollbar_width
(
)
    
await
assert_laid_out_for_scrollbar
(
)
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
"
overlay
"
    
)
    
assert
await
get_element_scrollbar_width
(
)
=
=
0
    
await
assert_laid_out_for_scrollbar
(
)
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
"
classic
"
    
)
    
assert
await
get_element_scrollbar_width
(
)
>
0
    
await
assert_laid_out_for_scrollbar
(
)
    
await
bidi_session
.
emulation
.
set_scrollbar_type_override
(
        
contexts
=
[
new_tab
[
"
context
"
]
]
        
scrollbar_type
=
None
    
)
    
assert
await
get_element_scrollbar_width
(
)
=
=
default_width
    
await
assert_laid_out_for_scrollbar
(
)
