import
os
import
sys
from
pathlib
import
Path
import
mozharness
external_tools_path
=
str
(
    
Path
(
mozharness
.
__file__
)
.
parent
.
parent
.
absolute
(
)
/
"
external_tools
"
)
config
=
{
    
"
virtualenv_path
"
:
"
venv
"
    
"
exes
"
:
{
        
"
python
"
:
sys
.
executable
        
"
hg
"
:
str
(
Path
(
os
.
environ
[
"
PROGRAMFILES
"
]
"
Mercurial
"
"
hg
"
)
)
    
}
    
"
download_symbols
"
:
"
ondemand
"
    
"
default_actions
"
:
[
        
"
clobber
"
        
"
download
-
and
-
extract
"
        
"
create
-
virtualenv
"
        
"
install
"
        
"
run
-
tests
"
    
]
}
