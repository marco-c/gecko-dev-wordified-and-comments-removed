import
pytest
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
3308998
"
def
test_unblock_restores_state
(
about_prefs
)
:
    
"
"
"
Verify
that
clicking
the
AI
killswitch
toggle
blocks
/
unblocks
AI
    
features
and
that
the
downstream
select
controls
become
disabled
/
enabled
    
accordingly
.
"
"
"
    
about_prefs
.
expect_ai_killswitch_state
(
pressed
=
False
)
    
about_prefs
.
expect_ai_selects_state
(
disabled
=
False
)
    
about_prefs
.
toggle_ai_killswitch_click
(
)
    
about_prefs
.
expect_ai_killswitch_state
(
pressed
=
True
)
    
about_prefs
.
expect_ai_selects_state
(
disabled
=
True
)
    
about_prefs
.
toggle_ai_killswitch_click
(
)
    
about_prefs
.
expect_ai_killswitch_state
(
pressed
=
False
)
    
about_prefs
.
expect_ai_selects_state
(
disabled
=
False
)
