import
pytest
from
auto_fxui
.
browser_object
import
AutofillPopup
from
auto_fxui
.
page_object
import
AboutPrefs
from
auto_fxui
.
page_object_autofill
import
AddressFill
from
selenium
.
webdriver
import
Firefox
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
122587
"
pytest
.
fixture
(
)
def
add_to_prefs_list
(
)
:
    
"
"
"
Add
to
list
of
prefs
to
set
"
"
"
    
return
[
        
(
"
extensions
.
formautofill
.
creditCards
.
reauth
.
optout
"
False
)
        
(
"
extensions
.
formautofill
.
reauth
.
enabled
"
False
)
        
(
"
browser
.
privatebrowsing
.
autostart
"
True
)
    
]
def
test_private_mode_info_not_saved
(
    
driver
:
Firefox
    
about_prefs_addresses
:
AboutPrefs
    
address_autofill
:
AddressFill
    
autofill_popup
:
AutofillPopup
    
region
:
str
)
:
    
"
"
"
    
C122587
-
Autofill
data
not
saved
in
private
mode
.
    
This
only
tests
the
last
part
of
the
written
TC
-
case
should
be
divided
    
Arguments
:
        
about_prefs_addresses
:
AboutPrefs
instance
        
address_autofill
:
AddressFill
instance
        
autofill_popup
:
AutofillPopup
instance
        
region
:
country
code
in
use
    
"
"
"
    
address_autofill
.
open
(
)
    
address_autofill
.
fill_and_save
(
region
door_hanger
=
False
)
    
autofill_popup
.
ensure_autofill_dropdown_not_visible
(
)
    
about_prefs_addresses
.
open
(
)
    
about_prefs_addresses
.
element_visible
(
"
no
-
addresses
"
)
