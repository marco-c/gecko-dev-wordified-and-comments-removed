from
fluent
.
migrate
.
helpers
import
transforms_from
def
migrate
(
ctx
)
:
    
"
"
"
Bug
2094022
-
Make
the
credit
card
doorhanger
options
button
a
toolbarbutton
part
{
index
}
.
"
"
"
    
path
=
"
toolkit
/
toolkit
/
formautofill
/
formAutofill
.
ftl
"
    
ctx
.
add_transforms
(
        
path
        
path
        
transforms_from
(
            
"
"
"
credit
-
card
-
doorhanger
-
options
-
button
-
2
=
    
.
tooltiptext
=
{
COPY_PATTERN
(
from_path
"
credit
-
card
-
doorhanger
-
options
-
button
.
title
"
)
}
"
"
"
            
from_path
=
path
        
)
    
)
