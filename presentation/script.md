# Video script: "How Diverse Are LLM-Generated Web Designs?"

About 765 words, or about 5 minutes at a steady pace (about 155 words a minute). The talking is split half and half (Julie about 380 words, Junyoung about 385) between
**Julie** (slides 1–3, 8–9, 12, and half of 6 and 13) and **Junyoung** (slides 4–5, 7, 10–11, and half of 6 and 13). Slide numbers match the slide deck, and each
slide's lines are also in its speaker notes.

---

## 1. Title (Julie)

**Julie:** Hi, I'm Julie Baguio.

**Junyoung:** And I'm Junyoung Park.

**Julie:** Our project asks: how diverse are LLM-generated web designs?

## 2. Why it matters (Julie)

**Julie:** With vibe coding, anyone can describe a site and have an LLM build it. On Lovable alone, users built over 50 million projects by mid-2026, and four in five of them work in non-technical roles. They expect a design made for them, but the model makes nearly every design choice. If it falls back on the same defaults, a law firm and a game studio get pages that look alike. And web design was already converging: from 2010 to 2016, layout differences between major websites fell by over 30 percent.

## 3. Our questions (Julie)

**Julie:** So we ask three questions. 
1: given the same content, are LLM designs less diverse than human ones? 
2: if so, why? 
And 3: can a user's settings close the gap? Justin will walk through our setup.

## 4. Setup (Junyoung)

**Junyoung:** To compare fairly, the content has to be the same. We took 449 real web pages from Design2Code and had Claude Opus write a content-only brief for each: what the page says, but nothing about how it looks. Then three models built a page from every brief: Claude Sonnet 5.5, Qwen2.5-Coder 3B and Gemma 3 4B. One catch: a broken page also looks "different", so blind raters flag broken pages and we remove them.

## 5. How our pipeline changed (Junyoung)

**Junyoung:** Measuring design took us two tries. Our first pipeline rendered each page with Playwright, drew it as a wireframe, and embedded it with DINOv2. But that only sees layout: two pages with the same structure and completely different colors and fonts counted as one design. So we rebuilt it as six design tracks: layout from the wireframe, color from the pixels, and color roles, typography, interaction and decoration from the page's CSS. Each track gets its own score: Sonnet matches human color diversity but reaches only 72 percent in interaction.

## 6. Two measures (Junyoung, then Julie)

**Junyoung:** On each track we use two measures. Relative diversity compares how many distinct designs a model's pages hold against the human pages, using the Vendi score; 100 percent is human level.

**Julie:** Content sensitivity asks how much a design depends on its brief: 1 means the brief decides it, and 0 means one template for everything.

## 7. Study 1: is there a gap? (Junyoung)

**Junyoung:** Study 1: there is a gap. All three models are less diverse than humans in layout, at 86 to 90 percent, and in typography and interaction. Qwen and Gemma reach only about half of human diversity in color. And broken pages matter: kept in, they make Qwen's layouts look human-level, at 98 percent instead of 89.

## 8. Study 2: why is there a gap? (Julie)

**Julie:** Study 2 asks why. Here each model wrote five pages for each of 100 briefs. Qwen is close to a single template: its pages for one brief are barely more alike than its pages for different briefs. Sonnet's designs clearly follow the brief, scoring 0.58 to 0.75. Gemma sits in between.

## 9. Study 2 examples (Julie)

**Julie:** Here we see Sonnet's samples for one brief share a look, and that look changes from brief to brief, while Qwen's pages look much the same either way.

So the gap has two sources: ignoring the content, or adapting to it within a narrow set of defaults.

## 10. Study 3: can users narrow the gap? (Junyoung)

**Junyoung:** Study 3 asks whether a user can fix this. Changing temperature and top-p barely moved diversity. A design instruction did. When we ask Sonnet to brainstorm five visual directions and build one, its layout and color diversity rise above human level: color goes from 87 to 133 percent. But content sensitivity collapses, on color from 0.78 to 0.12.

## 11. Study 3 examples (Junyoung)

**Junyoung:** Here are Sonnet's pages for two briefs: each instruction changes the look, but not to fit the brief better.

## 12. What we found (Julie)

**Julie:** So, to answer our title: LLM-generated web designs are less diverse than human designs of the same content. Three findings stand out. First, the default sticks: regenerating a page, or raising the temperature, gives you nearly the same look. Second, more variety isn't more personal: our design instruction pushed Sonnet past human diversity, but its pages stopped following their content. Third, measurement decides what you see: broken pages inflate diversity, and a layout-only score would have missed the largest gaps.

## 13. What's next (Junyoung, then Julie)

**Junyoung:** What does this mean? If you vibe-code a site, the first page you get is a default, not a design made for you, so ask for a specific direction. And for tool builders, the goal is variety that still follows the user's content. No prompt or sampling setting we tested achieved both.

**Julie:** Next, we want several human designs per brief, so content sensitivity has a human baseline; tests on modern professional sites; and a look at how often generated pages go live unedited. All our data is public. Thanks for watching!
