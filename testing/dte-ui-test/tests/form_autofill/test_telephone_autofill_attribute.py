import
pytest
from
auto_fxui
.
browser_object_autofill_popup
import
AutofillPopup
from
auto_fxui
.
page_object_autofill
import
AddressFill
from
auto_fxui
.
util
import
Utilities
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
122361
"
pytest
.
fixture
(
)
def
hard_quit
(
)
:
    
return
True
def
test_telephone_attribute_autofill
(
    
driver
:
Firefox
    
address_autofill
:
AddressFill
    
autofill_popup
:
AutofillPopup
    
util
:
Utilities
    
region
:
str
)
:
    
"
"
"
    
C122356
-
This
test
verifies
that
after
filling
the
autofill
fields
and
saving
the
data
hovering
over
the
first
    
item
in
the
dropdown
ensures
that
the
actual
value
matches
the
expected
value
.
    
Verifies
Telephone
    
Arguments
:
        
address_autofill
:
AddressFill
instance
        
autofill_popup
:
AutofillPopup
instance
        
util
:
Utilities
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
scroll_to_form_field
(
)
    
autofill_sample_data
=
address_autofill
.
fill_and_save
(
region
)
    
address_autofill
.
double_click
(
"
form
-
field
"
labels
=
[
"
tel
"
]
)
    
first_item
=
autofill_popup
.
get_nth_element
(
1
)
    
actual_value
=
autofill_popup
.
hover
(
first_item
)
.
get_primary_value
(
first_item
)
    
actual_value
=
util
.
normalize_phone_number
(
actual_value
)
    
expected_telephone
=
util
.
normalize_phone_number
(
autofill_sample_data
.
telephone
)
    
assert
expected_telephone
=
=
actual_value
(
        
f
"
Expected
{
expected_telephone
}
but
got
{
actual_value
}
"
    
)
