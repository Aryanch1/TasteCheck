"""Design moves: precise words a person can hand to a coding agent.

Each move is a small playbook. It states the intent, the concrete steps,
what to avoid, and how to check the result. The wording is original to
this project and written for interfaces that already exist.
"""

MOVES = {
    "amplify": {
        "category": "Steer",
        "intent": "Make a safe, timid section carry real presence without shouting.",
        "steps": [
            "Name the one element that should be remembered and give it the largest scale on the screen.",
            "Raise contrast between the main element and everything around it before adding any new color.",
            "Cut one competing element so the louder piece has room to land.",
            "Tighten the headline to a claim a person could repeat from memory.",
        ],
        "avoid": ["Adding gradients to fake energy", "Making every element bigger at once"],
        "check": "Squint at the page. One thing should win in under a second.",
    },
    "soften": {
        "category": "Steer",
        "intent": "Calm a loud interface down so it feels considered instead of busy.",
        "steps": [
            "Reduce the number of accent colors to one and let neutrals do the rest.",
            "Lower shadow strength and border contrast until edges are felt, not seen.",
            "Increase breathing room around the densest group first.",
            "Replace exclamation copy with plain statements of fact.",
        ],
        "avoid": ["Washing everything to the same gray", "Removing the primary action emphasis"],
        "check": "The primary action is still obvious, and nothing else competes with it.",
    },
    "simplify": {
        "category": "Steer",
        "intent": "Remove what the page does not need until the job of the page is plain.",
        "steps": [
            "List every element and mark each as essential, supporting, or decoration.",
            "Delete the decoration group, then merge supporting items that say the same thing twice.",
            "Fold secondary actions behind one clear control instead of showing all of them.",
            "Shorten copy until each block answers one question.",
        ],
        "avoid": ["Hiding essential information to look minimal", "Leaving orphaned labels after cuts"],
        "check": "A new visitor can state what the page does in one sentence.",
    },
    "colorlift": {
        "category": "Steer",
        "intent": "Bring life to a gray interface with color that means something.",
        "steps": [
            "Pick one hue from the product story and assign it a single job, such as action or status.",
            "Add a warm or cool neutral tint so backgrounds stop reading as default gray.",
            "Use color at full strength in one place and as a quiet tint everywhere else.",
            "Check every colored text pair against a 4.5 to 1 contrast floor.",
        ],
        "avoid": ["Rainbow feature cards", "Colored text on colored fills without a contrast check"],
        "check": "Remove the color mentally. The layout still works, and with color it feels owned.",
    },
    "typelift": {
        "category": "Steer",
        "intent": "Fix fonts, hierarchy, and sizing so reading order is effortless.",
        "steps": [
            "Set a type scale with clear steps and map every text style to one step.",
            "Give headings tighter line height and body text a line height near 1.5.",
            "Limit line length to roughly 65 characters for long reading.",
            "Use weight and size for hierarchy before reaching for color or caps.",
        ],
        "avoid": ["Five near identical text sizes", "All caps paragraphs", "Thin weights at small sizes"],
        "check": "Cover the words and look only at sizes. The reading order should still be clear.",
    },
    "spacefix": {
        "category": "Steer",
        "intent": "Repair spacing and rhythm so groups read as groups.",
        "steps": [
            "Adopt one spacing scale and snap every margin and padding value to it.",
            "Make space inside a group smaller than space between groups.",
            "Align edges to a shared grid instead of nudging elements one by one.",
            "Give the primary action more surrounding space than secondary items.",
        ],
        "avoid": ["Random one off pixel values", "Equal spacing everywhere, which hides structure"],
        "check": "Groups are obvious with all borders and backgrounds removed.",
    },
    "motion": {
        "category": "Steer",
        "intent": "Add transitions and feedback that explain change instead of decorating it.",
        "steps": [
            "Animate only properties that show cause and effect, such as position and opacity.",
            "Keep most transitions between 150 and 300 milliseconds with an ease out curve.",
            "Give every press, toggle, and save an immediate visible response.",
            "Honor reduced motion settings by removing non essential movement.",
        ],
        "avoid": ["Bouncing entrances on every card", "Motion that delays the next action"],
        "check": "Turn motion off. Nothing becomes confusing, it only becomes quieter.",
    },
    "charm": {
        "category": "Steer",
        "intent": "Add personality in the places people actually notice.",
        "steps": [
            "Write empty states, success messages, and errors in a human voice with a next step.",
            "Add one memorable detail tied to the product story, not a stock illustration.",
            "Let microcopy carry warmth while labels stay literal and searchable.",
            "Keep the joke out of destructive or payment moments.",
        ],
        "avoid": ["Mascots pasted over unclear flows", "Cute labels nobody can guess"],
        "check": "Someone could describe the product voice after one short session.",
    },
    "critique": {
        "category": "Review",
        "intent": "Score a design against usability heuristics and rank what to fix first.",
        "steps": [
            "Check visibility of status, match with the real world, and user control first.",
            "Check consistency, error prevention, and recognition over recall next.",
            "Check flexibility, minimal design, error recovery, and help last.",
            "Rank findings by how many people hit them and how badly they block the task.",
        ],
        "avoid": ["Taste opinions dressed as usability findings", "Long lists with no order"],
        "check": "The top three fixes are obvious and each one names the user cost.",
    },
    "audit": {
        "category": "Review",
        "intent": "Run a technical quality pass over accessibility, theming, and responsive behavior.",
        "steps": [
            "Check contrast, focus visibility, labels, alt text, and heading order.",
            "Check that colors and spacing come from tokens instead of scattered values.",
            "Check narrow widths for overflow, tiny tap targets, and clipped text.",
            "Rank findings from blocking to polish and name the exact location of each.",
        ],
        "avoid": ["Reporting a rule without a location", "Treating automated checks as the whole audit"],
        "check": "Every finding can be reproduced from its location alone.",
    },
    "polish": {
        "category": "Finish",
        "intent": "The final pass before shipping, when the structure is already right.",
        "steps": [
            "Align baselines, icon sizes, and button heights across the whole screen.",
            "Fix widows, ragged line breaks, and inconsistent capitalization in copy.",
            "Check hover, focus, active, disabled, loading, empty, and error states.",
            "Remove leftover placeholder text, dead links, and debug output.",
        ],
        "avoid": ["Redesigning during polish", "Shipping with one state untested"],
        "check": "Zoom to 200 percent and tab through everything. Nothing breaks or vanishes.",
    },
    "harden": {
        "category": "Finish",
        "intent": "Cover errors, overflow, long words, and edge cases before users find them.",
        "steps": [
            "Test the longest realistic names, numbers, and translated strings in every slot.",
            "Design empty, loading, partial, and failure states for each data driven area.",
            "Make destructive actions confirmable and reversible where possible.",
            "Check keyboard only completion of the main task from start to finish.",
        ],
        "avoid": ["Assuming data is always present and short", "Error messages with no recovery path"],
        "check": "Break the data on purpose. The page explains itself and offers a way forward.",
    },
    "clarify": {
        "category": "Finish",
        "intent": "Rewrite unclear copy so people act with confidence.",
        "steps": [
            "Name buttons with the outcome, such as Save changes instead of Submit.",
            "Put the important word first in headings and error messages.",
            "Replace internal jargon with words the audience already uses.",
            "Say what happens next wherever a person commits to something.",
        ],
        "avoid": ["Clever labels that hide meaning", "Blaming the user in error text"],
        "check": "Read the screen aloud. Every action sounds like something a person would say.",
    },
    "adapt": {
        "category": "Finish",
        "intent": "Handle screen sizes and devices without a separate broken layout.",
        "steps": [
            "Design the narrow layout first and let wider screens add columns, not clutter.",
            "Keep tap targets at least 44 pixels and primary actions reachable by thumb.",
            "Let tables become stacked summaries before they force sideways scrolling.",
            "Test at 320, 768, and 1280 pixel widths with real content lengths.",
        ],
        "avoid": ["Shrinking desktop text to fit a phone", "Hiding the main action on small screens"],
        "check": "The main task completes comfortably at every tested width.",
    },
    "speedup": {
        "category": "Finish",
        "intent": "Fix loading and rendering performance that people can feel.",
        "steps": [
            "Reserve space for images and embeds so layout does not jump while loading.",
            "Ship only the fonts, icons, and scripts the first screen needs.",
            "Show skeletons that match the final layout instead of spinners over blank space.",
            "Measure the slowest interaction and fix that one before micro tuning.",
        ],
        "avoid": ["Optimizing numbers nobody feels", "Loading every route up front"],
        "check": "First content appears fast and nothing moves after it lands.",
    },
    "welcome": {
        "category": "Finish",
        "intent": "Design first run flows and empty states that teach by doing.",
        "steps": [
            "Start with one useful action instead of a tour of every feature.",
            "Pre fill a realistic example the person can edit or delete.",
            "Make every empty state explain the value and offer the creating action.",
            "Let people skip setup and return to it later without losing work.",
        ],
        "avoid": ["Five step tours before any value", "Blank screens with no next step"],
        "check": "A new person reaches a first success in under a minute.",
    },
    "shape": {
        "category": "Plan",
        "intent": "Plan the experience before writing interface code.",
        "steps": [
            "Write who it is for, the one job it must do, and the constraints in plain words.",
            "Sketch the content order before choosing components or colors.",
            "Name the states each area can be in, including empty and failure.",
            "Decide what success looks like in one measurable sentence.",
        ],
        "avoid": ["Starting from a component library catalog", "Planning visuals before content"],
        "check": "The plan fits on one page and a builder could start from it alone.",
    },
    "extract": {
        "category": "Plan",
        "intent": "Pull repeated patterns into a small design system people will reuse.",
        "steps": [
            "Collect the colors, fonts, spacing, and radii actually used across screens.",
            "Merge near duplicates into named tokens with one job each.",
            "Promote repeated component shapes into shared components with states.",
            "Write one line of guidance for when each token and component should be used.",
        ],
        "avoid": ["Tokenizing values used exactly once", "Naming tokens after appearance only"],
        "check": "A new screen can be built from the system without inventing values.",
    },
}


def move_names():
    return sorted(MOVES)


def render_move(name, target=""):
    move = MOVES[name]
    lines = []
    title = name
    if target:
        title = "%s: %s" % (name, target)
    lines.append("# %s" % title)
    lines.append("")
    lines.append("Category: %s" % move["category"])
    lines.append("")
    lines.append(move["intent"])
    lines.append("")
    lines.append("## Steps")
    lines.append("")
    for index, step in enumerate(move["steps"], 1):
        lines.append("%d. %s" % (index, step))
    lines.append("")
    lines.append("## Avoid")
    lines.append("")
    for item in move["avoid"]:
        lines.append("* %s" % item)
    lines.append("")
    lines.append("## Check")
    lines.append("")
    lines.append(move["check"])
    lines.append("")
    return "\n".join(lines)
