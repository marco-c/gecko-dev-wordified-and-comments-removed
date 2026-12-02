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
122356
"
def
test_name_attribute_selection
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
:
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
name
attribute
.
    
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
name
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
    
expected_name
=
autofill_sample_data
.
name
    
assert
expected_name
=
=
actual_value
(
        
f
"
Expected
{
expected_name
}
but
got
{
actual_value
}
"
    
)
