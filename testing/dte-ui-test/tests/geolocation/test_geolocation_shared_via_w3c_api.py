import
pytest
from
auto_fxui
.
browser_object
import
Navigation
TabBar
from
auto_fxui
.
page_object
import
GenericPage
from
selenium
.
webdriver
import
Firefox
MOCK_GEOLOCATION_URL
=
(
    
'
data
:
application
/
json
{
"
location
"
:
{
"
lat
"
:
48
.
0
"
lng
"
:
17
.
0
}
"
accuracy
"
:
100
.
0
}
'
)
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
15186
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
geo
.
provider
.
testing
"
True
)
        
(
"
geo
.
provider
.
network
.
url
"
MOCK_GEOLOCATION_URL
)
    
]
pytest
.
fixture
(
)
def
test_url
(
)
:
    
return
"
https
:
/
/
www
.
w3schools
.
com
/
html
/
html5_geolocation
.
asp
"
pytest
.
fixture
(
)
def
temp_selectors
(
)
:
    
return
{
        
"
cookie
-
iframe
"
:
{
            
"
selectorData
"
:
"
fast
-
cmp
-
iframe
"
            
"
strategy
"
:
"
id
"
            
"
groups
"
:
[
"
doNotCache
"
]
        
}
        
"
accept
-
choices
"
:
{
            
"
selectorData
"
:
"
button
[
class
=
'
fast
-
cmp
-
button
-
primary
'
]
"
            
"
strategy
"
:
"
css
"
            
"
groups
"
:
[
"
doNotCache
"
]
        
}
        
"
geolocation
-
button
-
selector
"
:
{
            
"
selectorData
"
:
"
button
.
w3
-
btn
"
            
"
strategy
"
:
"
css
"
            
"
groups
"
:
[
"
doNotCache
"
]
        
}
        
"
location
-
marker
"
:
{
            
"
selectorData
"
:
"
mapholder
"
            
"
strategy
"
:
"
id
"
            
"
groups
"
:
[
"
doNotCache
"
]
        
}
    
}
def
test_allow_permission_on_geolocation_via_w3c_api
(
    
driver
:
Firefox
    
nav
:
Navigation
    
tabs
:
TabBar
    
test_url
:
str
    
generic_page
:
GenericPage
    
temp_selectors
)
:
    
"
"
"
    
C15186
-
Verify
that
geolocation
is
successfully
shared
when
the
user
allows
permission
via
the
W3C
Geolocation
API
    
"
"
"
    
generic_page
.
open
(
)
    
generic_page
.
elements
|
=
temp_selectors
    
nav
.
wait_for_page_to_load
(
)
    
cookie_iframe
=
generic_page
.
get_elements
(
"
cookie
-
iframe
"
)
    
if
cookie_iframe
:
        
generic_page
.
switch_to_iframe_context
(
cookie_iframe
[
0
]
)
        
generic_page
.
click_on
(
"
accept
-
choices
"
)
        
generic_page
.
switch_to_default_frame
(
)
    
generic_page
.
js_click_on
(
"
geolocation
-
button
-
selector
"
)
    
nav
.
handle_geolocation_prompt
(
button_type
=
"
primary
"
)
    
generic_page
.
element_has_attribute
(
"
location
-
marker
"
"
style
"
)
    
tabs
.
open_single_page_in_new_tab
(
generic_page
num_tabs
=
2
)
    
generic_page
.
js_click_on
(
"
geolocation
-
button
-
selector
"
)
    
nav
.
handle_geolocation_prompt
(
button_type
=
"
primary
"
remember_this_decision
=
True
)
    
generic_page
.
element_has_attribute
(
"
location
-
marker
"
"
style
"
)
    
tabs
.
open_single_page_in_new_tab
(
generic_page
num_tabs
=
3
)
    
nav
.
expect_in_chrome
(
        
lambda
_
:
nav
.
get_element
(
"
permissions
-
location
-
icon
"
)
.
is_displayed
(
)
    
)
def
test_block_permission_on_geolocation_via_w3c_api
(
    
driver
:
Firefox
    
nav
:
Navigation
    
tabs
:
TabBar
    
test_url
:
str
    
generic_page
:
GenericPage
    
temp_selectors
)
:
    
"
"
"
    
C15186
-
Verify
that
geolocation
is
not
shared
when
the
user
blocks
permission
via
the
W3C
Geolocation
API
    
"
"
"
    
generic_page
.
open
(
)
    
generic_page
.
elements
|
=
temp_selectors
    
nav
.
wait_for_page_to_load
(
)
    
cookie_iframe
=
generic_page
.
get_elements
(
"
cookie
-
iframe
"
)
    
if
cookie_iframe
:
        
generic_page
.
switch_to_iframe_context
(
cookie_iframe
[
0
]
)
        
generic_page
.
click_on
(
"
accept
-
choices
"
)
        
generic_page
.
switch_to_default_frame
(
)
    
generic_page
.
js_click_on
(
"
geolocation
-
button
-
selector
"
)
    
nav
.
handle_geolocation_prompt
(
button_type
=
"
secondary
"
)
    
generic_page
.
element_attribute_is
(
"
location
-
marker
"
"
style
"
"
"
)
    
tabs
.
open_single_page_in_new_tab
(
generic_page
num_tabs
=
2
)
    
generic_page
.
js_click_on
(
"
geolocation
-
button
-
selector
"
)
    
nav
.
handle_geolocation_prompt
(
button_type
=
"
secondary
"
remember_this_decision
=
True
)
    
generic_page
.
element_attribute_is
(
"
location
-
marker
"
"
style
"
"
"
)
    
tabs
.
open_single_page_in_new_tab
(
generic_page
num_tabs
=
3
)
    
nav
.
expect_in_chrome
(
        
lambda
_
:
nav
.
get_element
(
"
permissions
-
location
-
icon
"
)
.
is_displayed
(
)
    
)
