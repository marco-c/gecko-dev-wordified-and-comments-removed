import
pytest
from
auto_fxui
.
page_object
import
AboutLogins
from
selenium
.
webdriver
import
Firefox
WEBSITE_ADDRESS
=
"
mozilla
.
org
"
USERNAME
=
"
"
PASSWORD
=
"
"
pytest
.
fixture
(
)
def
test_case
(
)
:
    
return
"
2241113
"
def
test_add_password_non_ascii_chars
(
driver
:
Firefox
)
:
    
"
"
"
    
C2241113
Add
password
-
non
-
ascii
characters
    
"
"
"
    
about_logins
=
AboutLogins
(
driver
)
    
about_logins
.
open
(
)
    
original_logins_amount
=
len
(
about_logins
.
get_elements
(
"
login
-
list
-
item
"
)
)
    
about_logins
.
add_login
(
WEBSITE_ADDRESS
USERNAME
PASSWORD
)
    
about_logins
.
wait
.
until
(
        
lambda
_
:
(
            
len
(
about_logins
.
get_elements
(
"
login
-
list
-
item
"
)
)
>
original_logins_amount
        
)
    
)
    
logins
=
about_logins
.
get_elements
(
"
login
-
list
-
item
"
)
    
mozilla_login
=
next
(
        
login
for
login
in
logins
if
login
.
get_attribute
(
"
title
"
)
=
=
WEBSITE_ADDRESS
    
)
    
assert
mozilla_login
