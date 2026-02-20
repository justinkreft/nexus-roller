# Lessons Learned

This file captures lessons from errors, reversions, and significant disagreements.

It exists because:
- Arguments happen when building something great
- Frustration is part of collaboration
- We need a space to discuss what went wrong and why
- Patterns emerge from reflection
- Learning from friction makes us better

## Format

**Date:** YYYY-MM-DD
**Type:** Error / Reversion / Disagreement / Process Issue
**What happened:**
**What we missed:**
**What we learned:**
**Action taken:**

---

## Log

### 2026-02-20: TUI Development Sprint

**Type:** Process Issue / UX Discovery / Technical Debt

**What happened:**

Built the first TUI (Terminal UI) for nexus_roller using Textual framework. Encountered multiple issues during development:

1. **Rich Markup Syntax Errors** - Multiple rounds of MarkupError fixes
   - First: Invalid closing tags `[/bold yellow]` instead of `[/]`
   - Second: Literal brackets `[` in output conflicted with markup parser
   - Third: Mixed literal brackets with markup tags caused "auto closing tag has nothing to close"

2. **Explosion Button Invisibility** - User reported "button doesn't appear"
   - Initially placed buttons in control panel (left side)
   - Control panel not scrollable, buttons got cut off
   - Added scrolling, but buttons still hard to find
   - Added instructions to "scroll in left panel" - still confusing
   - **Final solution:** Moved buttons to result display where user is already looking

3. **AttributeError on Widget Internals** - Tried to access `result_text.renderable`
   - Static widgets don't expose internal text this way
   - Had to track text in app state instead

4. **Threshold Field Confusion** - User found threshold confusing
   - Advanced feature not needed for casual use
   - Removed from TUI, kept in CLI for power users

5. **Testing/Communication Gap**
   - Couldn't see user's terminal directly
   - Had to rely on error messages pasted by user
   - Created test scripts but they don't catch all UX issues
   - No good way to "watch" the TUI in use

**What we missed:**

1. **Rich Markup Complexity** - Didn't understand Rich markup rules upfront
   - Should have read Textual/Rich docs on markup syntax first
   - Would have avoided 3 rounds of markup fixes

2. **User's Visual Context** - Assumed buttons in control panel would be obvious
   - Didn't consider that user's eyes are on the result display
   - Didn't test in an actual terminal before declaring "done"
   - Widget visibility != user noticing it

3. **Widget API Understanding** - Assumed Static widgets work like strings
   - Didn't know how to properly track and append text
   - Led to AttributeError that broke the app

4. **Simplicity First** - Included threshold field because CLI has it
   - Didn't question if TUI users need every CLI feature
   - "Feature parity" != good UX

5. **Interactive Testing** - Relied too heavily on automated tests
   - `test_tui_launch.py` confirms no crashes, not good UX
   - Explosion button test showed button "visible" but user still couldn't find it
   - Need real human testing in real terminal

**What we learned:**

**Technical:**

1. **Rich Markup Rules**
   - Use `[/]` to close ANY tag (not `[/bold]` or `[/red]`)
   - Literal `[` and `]` must be escaped or avoided in markup context
   - Test markup strings in isolation before putting in widgets

2. **Textual Widget Patterns**
   - Container vs Static - use Container when you need child widgets
   - Track mutable state in App, not in widget internals
   - CSS `display: none` + `.visible` class for show/hide

3. **TUI Testing Limits**
   - Automated tests catch crashes, not UX problems
   - `pilot.click()` works in tests, doesn't mean user can find button
   - Need manual testing in real terminal

**UX/Design:**

4. **Put UI Where Users Look**
   - Don't hide important actions in scrollable sidebars
   - Place decision points near the information they act on
   - "Natural 10s detected" + explosion buttons should be together

5. **Simplify for the Common Case**
   - TUI is for quick, casual use - remove complexity
   - CLI is for power users - keep advanced features there
   - Not every feature needs to be in every interface

6. **Test With Real Users** (or yourself)
   - "Works in test" ≠ "works for user"
   - Actually launch the app and click through the flow
   - Buttons being "visible" in DOM != user can find them

**Communication:**

7. **Close the Feedback Loop**
   - User can't see what we see (code, test output, architecture)
   - We can't see what user sees (terminal, colors, layout)
   - Need explicit communication: "paste the error", "what do you see?"
   - Log files help but require user action

8. **Listen to "It Doesn't Work"**
   - User said "button doesn't appear" - was literally true
   - Easy to assume "user error" when tests pass
   - Trust user's experience over test results

**Action taken:**

**Immediate fixes:**
- Fixed all Rich markup syntax issues
- Moved explosion buttons to result display
- Removed threshold field from TUI
- Added `current_result_text` state tracking
- Created comprehensive test suite

**Documentation:**
- Added TUI_GUIDE.md with usage instructions
- Updated README with TUI vs CLI distinction
- Created test scripts for future debugging

**Architecture:**
- Established pattern: TUI = simple, CLI = powerful
- Used Container pattern for dynamic UI (buttons appearing/hiding)
- Separated concerns: control panel (settings) vs result display (output + actions)

**Going forward:**
1. **Test in real terminal** before calling feature "done"
2. **Question feature parity** - each interface serves different users
3. **Read framework docs** before using new markup/widget systems
4. **Trust user feedback** over passing tests
5. **Design for user's eye movement** - put actions near their focus
6. **Keep communication explicit** - can't assume shared visual context

**Metrics:**
- 6 commits to fix TUI issues
- ~3 hours debugging markup and button visibility
- Final result: Clean, simple TUI that works

**Silver lining:**
- Now have solid foundation for TUI features
- Learned Textual/Rich patterns for future work
- Established TUI testing and debugging workflow
- User feedback cycle is working!

---
