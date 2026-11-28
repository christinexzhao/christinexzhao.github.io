#!/usr/bin/env python3
"""Build the five Selected Work case studies from one template.

    python3 tools/build-case-studies.py

Each project is a list of optional blocks (hero, glance, section, figure, split, gallery,
quote, insights, columns, table, tags, mini, next), so every page can tell its own story
with the same building blocks. Styles live in case-study.css.

Writing rules (from the case-study brief):
  * never invent findings, quotes, numbers or outcomes
  * [PLACEHOLDER: …] = missing content; [VERIFY: …] = written down somewhere but not yet confirmed.
    Both render as highlighted tags on the page so nothing unfinished slips through, and
    PORTFOLIO_TODOS.md lists them all.
  * keep proposed / hypothesized things labeled as such
Inline: **bold**, and [PLACEHOLDER …] / [VERIFY …] markers. Everything else is escaped.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = "5fade43f"  # favicon cache-buster (tools/update-logo-assets.py keeps this in sync)


def P(text):
    return f"[PLACEHOLDER: {text}]"


def VER(text):
    return f"[VERIFY: {text}]"


# ─────────────────────────────── content ───────────────────────────────
# Order = order on the Selected Work page.
PROJECTS = [
    dict(
        id="oncall", page="oncall.html", name="On Call Café",
        title="Building Stanford's living room.",
        disciplines=["Brand Strategy", "Product Ownership", "Creative Leadership"],
        card_img="images/on%20call/oncall.JPG",
        card_metrics=[("88.8%", "of Stanford's students served"), ("71%", "increase in social engagement")],
        blocks=[
            ("hero", dict(
                lede="On Call is Stanford's student-run, late-night café. I lead the creative team to curate the "
                     "physical and digital experience, working within real operational and financial constraints.",
                img="images/on%20call/oncall.JPG", alt="On Call Café",
                meta=[("Role", "Senior Creative Captain"),
                      ("Timeline", "September 2024 – present"),
                      ("Team", "Creative team of 8"),
                      ("Skills", "Website, social media, graphic design, physical space design")])),
            ("glance", dict(
                items=[("The challenge", "Campus lacked a late-night third space to connect, meet friends, and build community."),
                       ("What I do", "I lead the creative team responsible for the café's physical and digital presence, "
                                     "and I'm the creative team's link to finance, operations, and the rest of the café."),
                       ("What came out of it", "A recognizable brand and a space that's become a cornerstone of student life.")],
                metrics=[("88.8%", "of Stanford's population served", ""),
                         ("71%", "increase in social media engagement", ""),
                         ("8", "creatives led, 4 new hires every year", "")])),
            ("section", dict(
                label="Context",
                body=["On Call Café was founded by design students who saw that campus lacked a late-night third space. "
                      "Existing spaces either closed too early, felt rowdy, or were overly academic.",
                      "In 2023, a group of students transformed an empty space in Old Union into a warm, dimly lit, "
                      "student-centered café. Open Sunday to Thursday, 7:30–11:30pm, it's where students study, grab a "
                      "drink, and come to events hosted by campus organizations.",
                      "Just over a year in, On Call had become a cornerstone of the student experience, having served over "
                      "88.8% of Stanford's population. And it's still growing.",
                      "I joined the creative team as a freshman in 2024, when the café was just under a year old. Since then "
                      "I've become junior captain, then senior captain, leading the team that manages the café's physical "
                      "and online presence."],
                after=("pair", [("images/on%20call/on%20call%201.jpg", "Students at On Call Café"),
                                ("images/on%20call/on%20call%203.webp", "On Call Café")]))),
            ("areas", dict(
                label="Work",
                intro=["The creative team's work falls into three connected areas."],
                items=[dict(name="Discovery",
                            body=["Managing marketing, social campaigns (@oncall.cafe), the website, and campus "
                                  "collaborations to increase growth and discovery on campus."],
                            behold="Jy7JtFojKPkckmlz81be"),   # live @oncall.cafe feed (same widget as the old oncallcafe.html)
                       dict(name="Experience",
                            body=["Designing menus, physical space, signage, and visual identity in the café space. With a "
                                  "$1,500 budget, I sourced furniture from all over the Bay Area (hello, Facebook "
                                  "Marketplace), helped design the layout, and source student art for the walls."],
                            imgs=[("images/on%20call/lamp.jpeg", "Lamp sourced for the café"),
                                  ("images/on%20call/rug.jpeg", "Rug sourced for the café"),
                                  ("images/on%20call/dollar.png", "Furniture budget")]),
                       dict(name="Belonging",
                            body=["Ideating of events, merchandise, and storytelling around all-team events, known as "
                                  "\"Big Ass Disruptions,\" such as",
                                  ["On Call's birthday on November 3", "Valentine's week", "Admit Weekend."]],
                            imgs=[("images/on%20call/birthday.JPG", "On Call's birthday")])])),
            ("decisions", dict(
                label="Leadership & Decisions",
                intro=["As a captain, my biggest responsibility is making decisions that meet cross-team needs. Every week "
                       "brings a new problem to solve:"],
                items=[dict(q="The Community and Culture team needs 100 custom stickers for an event in five days. How do I "
                              "delegate graphic design, sticker production, and funding negotiation to ensure stickers are "
                              "produced in time?",
                            a="Funding from the event was not enough to cover expedited shipping from our regular sticker "
                              "company. Another viable option was to produce in-house stickers using vinyl and acrylic "
                              "sheets, which was delegated amongst team members.",
                            img=("images/on%20call/stickersdog.JPG", "In-house stickers")),
                       dict(q="Finance reports that the Iced Spice consistently undersells. What can the creative team do to "
                              "increase sales?",
                            a="A drink and toast combo deal named the Spice Girls was created and pubbed across social media, "
                              "bringing Iced Spice sales back to breakeven levels.",
                            img=("images/on%20call/spicegirls.png", "The Spice Girls combo")),
                       dict(q="Valentine's week speed dating has historically low turnout. What marketing might draw more "
                              "people in?",
                            a="Instead of a speed dating event where stigma and fear of the unknown may steer students away, "
                              "a \u201cpitch your friend\u201d event may feel more approachable. A pair brought in gets a free "
                              "drink, sponsored by Date Drop.",
                            img=("images/on%20call/loveoncall.jpg", "Valentine's week at On Call")),
                       dict(q="The Executive team is exploring catering as a new revenue channel. How might we market this "
                              "offering to the target audience?",
                            a="The creative team developed an offering for Stanford's TreeHacks hackathon. My contributions "
                              "included marketing, customer consultation, menu development, and audience-specific messaging "
                              "(menu written in JavaScript syntax). These efforts resulted in $1,500+ in revenue and "
                              "well-received support around continued catering initiatives.",
                            img=("images/on%20call/treehacks%20menu.jpg", "TreeHacks catering menu"))])),
            ("gallery", dict(
                label="Creative Direction",
                intro=["Directing product shoots while keeping brand consistent. Photography by Kailani, Maggie, and Oliver."],
                items=[("images/on%20call/stickers.jpg", "Stickers"), ("images/on%20call/punch%20cards.JPG", "Punch cards"),
                       ("images/on%20call/hoodie.JPG", "Hoodie"), ("images/on%20call/wintermatcha.jpg", "Winter matcha"),
                       ("images/on%20call/spring.JPG", ""), ("images/on%20call/spring2.JPG", "")])),
            ("section", dict(
                label="Reflection",
                body=["On Call is much more to me than a job. Here I've learned how to manage a team toward a common goal, "
                      "how to mentor someone (hello, Jr. Captain Maggie), and how to be mentored (shoutout to my mentors "
                      "Kailani and Lucy).",
                      "Above all, I learned that business, like any project, is people. A team isn't measured by its "
                      "combined skills but by the strength of its community. Retreats, team bonding, and check-ins matter. "
                      "In a team like this, mutual trust is the most important thing you can build.",
                      "My goal is to cement On Call Café as not just a startup, but a legacy institution. I hope to return "
                      "to generations of On Call-ers to come.",
                      ("side", ("img", "images/on%20call/team.JPG", "The On Call team"),
                               ("overlap", ("images/on%20call/teamphotos.jpg", "Polaroids of the On Call team"),
                                ("images/on%20call/quote.jpg", "Press quote: “You’re not at Stanford if you haven’t been at On Call”")))])),
        ]),

    dict(
        id="beli", page="beli.html", name="Beli",
        title="Making restaurant discovery a shared experience.",
        disciplines=["UX Research", "Product Strategy", "Product Design"],
        card_img="images/beli/belimock.png",
        card_metrics=[("200+", "survey responses"), ("15+", "student interviews")],
        blocks=[
            ("hero", dict(
                lede="Beli came to our consulting group for growth strategy amongst college students. I focused on the "
                     "product question at the heart of that challenge: how could Beli fit more naturally into the way "
                     "students already eat together?",
                img="images/beli/belimock.png", alt="Beli app mockups",
                meta=[("Role", "Product Consultant"),
                      ("Timeline", "December 2025 – March 2026"),
                      ("Team", "7 Consultants (Stanford Management Group)"),
                      ("Skills", "Mixed-methods research, UX testing, Figma prototyping")])),
            ("glance", dict(
                items=[("The challenge", "Beli asked our consulting team to explore how it could "
                                         "become a must-have app for college students, while improving retention and "
                                         "driving organic acquisition through student networks."),
                       ("What I did", "I collected 200+ survey responses and conducted 15+ interviews across U.S. college campuses, "
                                      "then mocked up feature ideas that responded to what we heard."),
                       ("What came out of it", "Four feature concepts: discovery via swiping, custom shared lists, sharables, and delayed referrals.")],
                metrics=[("200+", "survey responses", ""), ("15+", "interviews", ""),
                         ("4", "product concepts", "")])),
            ("section", dict(
                label="Context",
                body=["Beli is a social restaurant tracking and recommendation app founded in 2021, built on the idea that "
                      "friends know best. Key features include personal restaurant rankings, personalized recommendations "
                      "based on your own and your friends' reviews, and a leaderboard that gamifies dining.",
                      "College-aged students are Beli's main audience. To grow sustainably, Beli focuses on two things: "
                      "**user retention** and **user acquisition.**",
                      "Our project brief outlined three possible growth directions: onboarding improvement, student-driven "
                      "social media campaigns, and social and collaborative features. The third direction explicitly "
                      "connected friend-based engagement to retention and peer-to-peer invitations to acquisition.",
                      "I steered our project focus into the third direction, product-led growth using the social layer. I saw "
                      "Beli\u2019s social positioning as an inherent engine for growth. Using **behavioral research,** I "
                      "identified **product opportunities** based on how the app could better fit into students\u2019 "
                      "existing dining and social habits.",
                      "As a college student myself, I've seen first-hand how Beli spread across campus. That gave me a head "
                      "start on the questions worth asking."])),
            ("section", dict(
                label="Research",
                body=["I investigated how students discover restaurants, make dining decisions, share recommendations, and "
                      "interact with friends around food, through surveys, interviews, and focus groups.",
                      "**What we needed to learn:**",
                      ["How do incoming college students discover places to eat and socialize as they establish new habits?",
                       "What friction exists in student dining and meal planning?",
                       "How do students coordinate meals with friends using existing tools such as group chats, shared notes "
                       "or spreadsheets?",
                       "Where could collaborative product features improve repeat engagement and encourage organic invitations?"],
                      "**Who we heard from:** 242 college students across the United States with varying amounts of Beli usage.",
                      ("donuts",
                       dict(title="Geographic breakdown", num="17", unit="States",
                            slices=[("Bay Area", 67.5), ("New York", 11.8), ("New England", 4.7),
                                    ("Southern California", 4.7), ("Southern States", 3.3), ("Midwest", 2.8),
                                    ("Middle America", 2.4), ("Other", 2.8)]),
                       dict(title="Interviews and surveys", num="242", unit="Respondents",
                            slices=[("Never used Beli", 36.9), ("Frequent user", 34.0), ("Stopped using Beli", 29.0)])),
                      "**My part:** I used personal connections to students from other university networks to recruit survey "
                      "respondents and interviewees. Amongst 242 survey respondents, I interviewed 16 of them for more "
                      "in-depth understanding.",
                      "Apart from the group project requirements, I also interviewed food influencers or high-profile Beli "
                      "users via cold outreach to understand how their usage differs from regular users.",
                      "**Synthesis methods:** Interviews were transcribed and analyzed via clustering and affinity mapping.",
                      "**Limitations:** Survey respondents were mostly from bicoastal universities due to sample bias. "
                      "Participants self-reported results."])),
            ("findings", dict(
                label="Key insights", layout="compact",   # "compact" = one screen per insight; drop it for the big-card version
                items=[dict(title="Restaurant discovery and saving behaviors are disconnected",
                            stats=[("64%", "of surveyed frequent Beli users reported high reliance on Google Maps and "
                                           "restaurant review platforms (4–5 on a five-point scale)")],
                            evidence=[
                                      "Majority of restaurant discovery is triangulated between **Beli** and **other apps** "
                                      "(i.e. Google Maps, Yelp) and **social media** (food influencers). Yet, the "
                                      "cross-platform restaurant saving feature is not easily accessible or used within the app."],
                            quotes=["I use Beli to find recommendations, but then switch back Google Maps to act on that "
                                    "recommendation—to bookmark it, organize it in a folder, see what\u2019s around it—making me "
                                    "feel disincentivized to use Beli in this process",
                                    "I will often doom-scroll on Instagram or TikTok and want to save restaurants to my Beli "
                                    "directly from there."],
                            opportunity="How might we reduce the friction of switching between platforms to facilitate the "
                                        "end-to-end process of restaurant discovery to saving within the app itself?"),
                       dict(title="Beli's most valuable asset, recommendations from people you trust, is fragmented and "
                                  "underutilized.",
                            stats=[(">80%", "of respondents answered \u201cFriends\u2019 recommendations\u201d when asked how they "
                                            "decide where to eat off-campus")],
                            evidence=[
                                      "Friends' recommendations are particularly valuable because users understand the tastes "
                                      "and preferences of the people behind them, especially apparent when traveling. Yet "
                                      "accessing this collective knowledge requires navigating multiple individual profiles, "
                                      "rankings, and bookmarks."],
                            quotes=["My \u2018aha\u2019 moment came when I traveled to LA and the reviews from all of my friends "
                                    "who live in LA totally came in clutch.",
                                    "Beli scatters friends\u2019 recommendations across the app, such as in the map feature or "
                                    "auto-generated playlists on their profiles, but I find them to be one of the most useful "
                                    "parts of the app."],
                            opportunity="How might we make the collective dining knowledge of a user's social network more "
                                        "accessible and actionable?"),
                       dict(title="Beli is socially acquired, but individually used.",
                            stats=[("50%", "When asked \u201cwhat would most motivate you to download a food app,\u201d {n} chose "
                                           "\u201cseeing that my friends already use it\u201d")],   # {n} = where the number goes
                            evidence=["Social features drive discovery, yet most users treat Beli as a personal tool. Leaning "
                                      "into social features will amplify network effects and accelerate growth."],
                            quotes=["My friends and I all saw it on the same peoples\u2019 Instagrams and were intrigued so "
                                    "downloaded it together",
                                    "I saw some guys I know post their Beli Plated on Instagram and downloaded it to try for "
                                    "myself"],
                            opportunity="How might we lean into social features to bridge the gap between using Beli as a "
                                        "personal tool and inherent network effects in growth?"),
                       dict(title="Early friend recommendations are counterproductive",
                            stats=[("10%", "raised Beli\u2019s enforced early recommendation system unprompted when asked "
                                           "\u201cWhat do you wish you could change about Beli?\u201d")],
                            evidence=["People are willing to recommend products to their friends when the recommendation feels "
                                      "authentic and relevant. They become uncomfortable when the product turns it into a "
                                      "transactional obligation."],
                            quotes=["It wouldn\u2019t even let me use the app before I had to recommend it to my friends. I "
                                    "just stopped onboarding, decided to do it later, and never came back to it",
                                    "Why does it ask me to recommend an app I haven\u2019t even used yet?"],
                            opportunity="How might we strengthen personal investment in the app before driving referrals so as "
                                        "to increase quality of user acquisition?")])),
            ("concepts", dict(
                label="Concept recommendations", rail="Concepts",
                intro=["Our team recommended four features; I spearheaded two. Demos prototyped with Figma and Claude."],
                items=[dict(name="Discovery via swiping", by="me", insight=1,
                            body=["**Feature design inspired by Tinder**",
                                  "Discover restaurants through a broader network of localized restaurants through friends of "
                                  "friends, influencers, and restaurant pages. Swiping right saves a restaurant directly to the "
                                  "user's wishlist while generating additional signals to refine future recommendations "
                                  "personalized to the user's taste.",
                                  "**Growth lever: Retention & Engagement**",
                                  "Make Beli a starting point for restaurant discovery rather than a tool for validating "
                                  "discoveries made elsewhere. By centralizing discovery and saving, Beli creates more "
                                  "opportunities for engagement that starts before documenting and saving dining experiences."],
                            img="images/beli/beli-swiping-animation.mp4"),   # flattened onto the page color: plays on every phone
                       dict(name="Custom shared lists", by="me", insight=2,
                            body=["**Feature design inspired by Spotify playlists**",
                                  "Create collaborative restaurant lists around a destination, trip, or shared interest. Friends "
                                  "can contribute restaurants, add notes, and curate public or private lists. A list can evolve "
                                  "from a collaborative itinerary into a collective food diary and, ultimately, a trusted "
                                  "recommendation guide.",
                                  "**Growth lever: Acquisition & Retention**",
                                  "Create a natural incentive to invite friends to Beli through shared experiences rather than "
                                  "transactional referrals. Collaborative lists also deepen users' emotional investment in the "
                                  "product and consolidate trusted recommendations into shareable resources that extend beyond "
                                  "the original group."],
                            img="images/beli/beli-shared-playlist-animation.webp"),
                       dict(name="Sharables", by="team", insight=3,
                            body=["**Feature design inspired by Strava**",
                                  "Exportable overlays of key Beli rating details\u2014including ranking, restaurant name, and "
                                  "date\u2014that users can add to their photos and share on external social platforms like "
                                  "Instagram.",
                                  "**Growth lever: Organic Acquisition**",
                                  "Tap into students' existing social media habits to turn everyday food posts into organic brand "
                                  "exposure for Beli. Users become advocates for the product without having to explicitly "
                                  "promote it."],
                            img="images/beli/beli-sharables-animation.webp"),
                       dict(name="Delayed referrals", by="team", insight=4,
                            body=["**Feature design**",
                                  "We acknowledge that Beli prioritizes referrals as its primary user acquisition tactic. Our "
                                  "recommendation is to delay referrals until feature-use.",
                                  "Rather than requiring referrals during onboarding, introduce them contextually when users "
                                  "attempt to access secondary features, such as restaurant recommendations, leaderboards, and "
                                  "guides.",
                                  "**Growth lever: Activation & Acquisition**",
                                  "Allow users to experience Beli's core value before asking them to advocate for it. This reduces "
                                  "onboarding friction while encouraging more authentic, informed referrals from users who have "
                                  "developed an appreciation for the product."],
                            img="images/beli/beli-referral-animation.webp")])),   # phone only; teal removed from the .gif
            ("section", dict(
                label="Prioritization",
                body=["Rather than recommending that Beli implement every concept at once, our team weighed our recommendations "
                      "against expected impact and implementation effort.",
                      ("matrix", dict(
                          title="Prioritization of implementation",
                          # "+" marks a concept I spearheaded
                          cells=[dict(area="sp", tag="Strategic priority", tone=0, groups=[
                                     ("Onboarding flow", ["Swipe-based, gamified food preference selection",
                                                          "Delay referral requests until feature unlock"]),
                                     ("Discovery infrastructure", ["Replace leaderboard with friend-filterable map",
                                                                   "Centralize restaurant lists and recommendations"])]),
                                 dict(area="mt", tag="Mid-term initiatives", tone=2, groups=[
                                     ("Social layer expansion", ["Beli Stories (24-hour restaurant stories)",
                                                                 "+Shared lists for friends and trip planning",
                                                                 "+Repost feature for restaurant visits"]),
                                     ("Cross-platform sharing", ["Exportable Beli stickers for Instagram and social media"])]),
                                 dict(area="qw", tag="Quick wins", tone=4, groups=[
                                     ("Home page restructuring", ["Reorganize navigation hierarchy",
                                                                  "Surface discovery features more prominently",
                                                                  "Move leaderboard into profile section"])]),
                                 dict(area="lt", tag="Long-term opportunities", tone=1, groups=[
                                     ("Algorithmic discovery", ["+Swipe-based restaurant discovery interface",
                                                                "+Reinforcement learning recommendation system",
                                                                "+Discovery powered more by friends-of-friends"])]),
                                 dict(area="ia", tag="Immediate action", tone=3, groups=[
                                     ("Feed / scrolling improvements", ["Color-coded ranking UI", "Clickable dish tags",
                                                                        "Story rings and colored interaction buttons"])])])),
                      ("h3", "Alternatives considered"),
                      ("rows", ["Proposed direction", "Reason for deprioritization"],
                       [["College Guides", "User research did not surface a need for organization-curated lists."],
                        ["Group Challenges", "Functionality already exists in Beli."],
                        ["Blended Recommendations", "Need partially addressed by existing functionality."],
                        ["Social & Marketing Campaigns", "Existing social exposure and word-of-mouth acquisition are strong."]]),
])),
            ("measures", dict(
                label="Measuring success",
                intro=["Proposed metrics to measure efficacy of recommended designs."],
                outro=[
                      "I tested the minimally viable prototypes of Discovery via Swiping and Shared Lists with a select group "
                      "of users I interviewed.",
                      "Here\u2019s some preliminary feedback that I received, which inform future iterations:",
                      ("quotes", ["You should add more signals of your friends vouching for the place on the cover. Like "
                                  "\u20185 of your friends saved this place\u2019 for example.",
                                  "Could you add videos from social media on food places here? So the format of how someone "
                                  "would normally discover places stays the same.",
                                  "I would totally use this shared list feature to consolidate my Paris recs! Maybe you can also "
                                  "make a sharable asset of the guide to easily send to people."])],
                items=[dict(name="Discovery via swiping", insight=1, goal="Retention & Engagement",
                            primary="Share of weekly active users who save a restaurant from the Discovery tab"),
                       dict(name="Custom shared lists", insight=2, goal="Acquisition & Retention",
                            primary="Share of active users who create or join a shared list within 30 days"),
                       dict(name="Sharables", insight=3, goal="Organic Acquisition",
                            primary="New installs attributed to shared Sharables"),
                       dict(name="Delayed referrals", insight=4, goal="Activation & Acquisition",
                            primary="Onboarding completion rate")])),
            ("section", dict(
                label="Reflection",
                body=["What distinguishes Beli from competitors like Google Maps and Yelp is its inherently social features. "
                      "It taps into your closest network, and features such as tagging and shared recommendations organically "
                      "onboard a significant portion of its users.",
                      "I believe in the power of digital tools to bring people together in person. My vision for Beli is that "
                      "it brings secondary networks together too, through shared taste in restaurants and proximity.",
                      "**What I'd explore next:** How might Beli become a catalyst for social connection, rather than "
                      "simply a tool for restaurant discovery and documentation?"])),
            ("figure", dict(img="images/beli/food.JPG", alt="A shared meal", caption="")),
        ]),

    dict(
        id="nyt", page="nyt.html", name="New York Times",
        title="How do we make journalism matter in Gen Z’s everyday life?",
        subtitle="Bringing your circle into reading the news.",
        disciplines=["Behavioral Research", "Product Innovation"],
        card_img="images/nyt/nyt-hero.png",
        card_metrics=[("12", "co-design participants"), ("7", "prototypes")],
        blocks=[
            ("hero", dict(
                lede="Gen Z finds the news on social media, not on news apps. Our team asked what would happen if the "
                     "New York Times brought a social pressure to stay informed into its own app, so reading the news "
                     "becomes something you do with the people you care about.",
                img="images/nyt/nyt-hero.png",
                alt="The New York Times app on a phone, open to a Your Circle tab showing which friends read and "
                    "weighed in on a story",
                meta=[("Role", "Researcher, Product Designer"),
                      ("Timeline", "October – December 2026 (6 Weeks)"),
                      ("Team", "Team of 4 (Design 121)"),
                      ("Skills", "Interviewing, Sacrificial concepts, Co-Creation sessions, "
                                 "AI-assisted prototyping")])),
            ("glance", dict(
                items=[("The challenge", "Gen Z is a third of NYT's global audience, but they come for Games and lifestyle, "
                                         "not journalism. NYT asked my class as a learning partner: **how might we make "
                                         "journalism matter in Gen Z's everyday life?**"),
                       ("What I did", "I anchored the project in social pressure as a path to readership, then ran 8 "
                                      "co-design sessions across 4 iterations, synthesized with five-whys, and co-wrote "
                                      "the pitch."),
                       ("What came out of it", "Ladder, a layer in the NYT app that *makes reading the news social again*: "
                                               "see what your people are reading, take a stance, find common ground, and "
                                               "start the conversation. Pitched to NYT staff.")],
                metrics=[("12", "participants across 3 rounds of co-design", ""),
                         ("7", "total prototypes in various fidelity", ""),
                         ("2", "core needs identified through Five Whys, which converged into 1 refined concept", "")])),
            ("section", dict(
                label="Context", heading="Wanting to stay informed isn't the same as reading the news.",
                body=["Rather than assuming Gen Z's news habits are explained by short attention spans, we set out to "
                      "understand the psychological and emotional motivations behind their broader digital behaviors.",
                      P("who experiences this gap, why it matters, and what's at stake for the Times")])),
            ("section", dict(
                label="Research", heading=P("insight-style heading about what research revealed"),
                body=["**Methods:** " + P("methods and why"),
                      "**Participants:** " + P("who, how many, how recruited"),
                      "**My part:** " + P("what you personally ran"),
                      "**Limitations:** " + P("limits of the study")])),
            ("quote", dict(text="Sometimes I just want to open my phone, scroll, and do nothing.",
                           cite="Interview participant " + VER("source and permission to quote"))),
            ("section", dict(
                label="Interpretation", heading="Maybe the issue isn't access to news, but emotional bandwidth.",
                body=["News may be competing with people's desire to decompress. If so, the opportunity is to reduce the "
                      "psychological effort it takes to engage with journalism, not simply to make it shorter or more "
                      "entertaining."],
                note="This is a research interpretation, not yet a finding. It needs more evidence: "
                     + P("supporting quotes, patterns, or the Five Whys analysis"))),
            ("insights", dict(label="Key insights", heading=P("heading that sums up the insights"), items=[
                dict(title=P("insight 1"), evidence=P("evidence"), insight=P("behavioral insight"),
                     implication=P("product implication"), opportunity=P("design opportunity")),
                dict(title=P("insight 2"), evidence=P("evidence"), insight=P("behavioral insight"),
                     implication=P("product implication"), opportunity=P("design opportunity")),
            ])),
            ("section", dict(
                label="Concept", heading=P("heading for the concept you chose"),
                body=["The current Selected Work summary describes the concept as: finishing an article earns you a voice, "
                      "and an anonymous opinion split counters echo chambers. We pivoted after a professor's critique. "
                      + VER("is this the final concept, or the one before the pivot?"),
                      P("annotated prototype screens")])),
            ("tags", dict(
                label="Measuring success", heading="How we'd know it worked",
                intro=["Proposed metrics, not yet measured."],
                items=["Repeat readership", "Comprehension", "Perceived trustworthiness",
                       "Sustainable news habits", "Moving from introductory to deeper reporting",
                       "Subscription conversion"])),
            ("section", dict(
                label="Testing", heading=P("heading about what testing showed"),
                body=["**Hypotheses:** " + P("what you expected"),
                      "**What we observed:** " + P("results, clearly separated from hypotheses"),
                      "**What changed:** " + P("how findings shaped the next iteration")])),
            ("section", dict(
                label="Reflection", heading=P("one honest lesson as a heading"),
                body=[P("what you learned, what you'd do differently, what you'd test next")])),
        ]),

    dict(
        id="social-health", page="social-health.html", name="Social Health in Mobile Home Communities",
        hidden=True,   # unlisted until the case study is written: no Selected Work card, no prev/next links
        title="Designing for the social fabric of a neighborhood.",
        disciplines=["Generative Research", "Social Impact", "Systems Design"],
        card_img=None, card_metrics=[(P("number"), P("what it counts")), (P("number"), P("what it counts"))],
        blocks=[
            ("hero", dict(
                lede="How do residents of mobile home communities experience connection, relationships, and belonging? "
                     "We set out to understand people on their own terms before deciding whether, or what, to design. "
                     + VER("does this describe the project?"),
                img=None, alt="", img_todo=P("hero image, only with residents' permission"),
                meta=[("Role", P("your role")), ("Timeline", P("dates")),
                      ("Course", "Design 264 " + VER("course name")),
                      ("Community partner", P("partner organization")),
                      ("Skills", "Generative research, social impact, systems design")])),
            ("glance", dict(
                items=[("The challenge", P("original brief")), ("What I did", P("your individual responsibilities")),
                       ("What came out of it", P("actual deliverables"))], metrics=[])),
            ("section", dict(label="Context", heading=P("heading about the community and the brief"),
                             body=[P("original brief and community context"),
                                   P("research questions and the assumptions you started with")])),
            ("section", dict(label="Approach", heading=P("heading about how you earned trust"),
                             body=["**Methods and recruitment:** " + P("how you met residents, how many, why these methods"),
                                   "**Ethics and accessibility:** " + P("consent, privacy, trust-building, accessibility")],
                             note="Participant privacy comes first: no identifying details or photos without permission.")),
            ("quote", dict(text=P("an anonymized resident quote"), cite="Resident " + P("anonymized"))),
            ("insights", dict(label="Insights", heading=P("heading that sums up what residents taught you"), items=[
                dict(title=P("insight 1"), evidence=P("resident story or observation"), insight=P("why it happens"),
                     implication=P("what it means"), opportunity=P("opportunity")),
                dict(title=P("insight 2"), evidence=P("evidence"), insight=P("behavioral insight"),
                     implication=P("implication"), opportunity=P("opportunity")),
            ])),
            ("columns", dict(label="Synthesis", heading=P("heading for the synthesis"),
                             intro=["Social health across four levels."],
                             items=[("Individual", P("finding")), ("Interpersonal", P("finding")),
                                    ("Community", P("finding")), ("Systemic", P("finding"))])),
            ("section", dict(label="Outcome", heading=P("heading about the opportunities and deliverables"),
                             body=[P("opportunities identified and what you actually delivered"),
                                   P("community or stakeholder feedback")])),
            ("section", dict(label="Reflection", heading=P("one honest lesson as a heading"),
                             body=[P("limitations, unresolved questions, what you'd do next")])),
        ]),

    dict(
        id="sync", page="sync.html", name="Sync", category="projects",   # listed on Projects, not Selected Work
        title=P("Sync title"),
        subtitle=P("Sync subtitle"),
        disciplines=["App Development", "Product Design"],
        card_img=None, card_metrics=[], soon="In progress",
        blocks=[
            ("hero", dict(
                lede="A social catch-up app I'm building now. " + P("one-line problem statement"),
                img=None, alt="", img_todo=P("working app screenshot or screen recording"),
                meta=[("Role", "Solo: product, design, and engineering " + VER("solo?")),
                      ("Timeline", P("dates")), ("Stack", P("technology stack")),
                      ("Skills", "App development, product design")])),
            ("section", dict(label="Why", heading=P("why I decided to build Sync"),
                             body=[P("motivation, the problem, and who it's for"),
                                   P("research or personal observations behind it")])),
            ("table", dict(label="Requirements", heading=P("heading about MVP scope"),
                           cols=["User need", "Product requirement", "Engineering consideration"],
                           rows=[[P("need"), P("requirement"), P("consideration")],
                                 [P("need"), P("requirement"), P("consideration")]])),
            ("section", dict(label="Design", heading=P("heading about a key UX decision"),
                             body=[P("UX and interaction design, with annotated flows")])),
            ("section", dict(label="Build", heading=P("heading about a technical decision"),
                             body=[P("architecture, constraints, trade-offs, debugging")])),
            ("section", dict(label="Status", heading=P("where Sync is now"),
                             body=[P("testing so far, current status, next steps")])),
        ]),
]

LABELS = dict(evidence="Evidence", insight="Insight", implication="Implication", opportunity="Opportunity")


# ─────────────────────────────── rendering ───────────────────────────────
def inline(text):
    """Escape, then **bold** and highlighted [PLACEHOLDER …] / [VERIFY …] markers."""
    s = html.escape(text, quote=False)
    s = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"\[PLACEHOLDER: ([^\]]+)\]", r'<mark class="todo">[PLACEHOLDER: \1]</mark>', s)
    s = re.sub(r"\[VERIFY: ([^\]]+)\]", r'<mark class="todo todo--verify">[VERIFY: \1]</mark>', s)
    return s


def prose(paras):
    out = ""
    for p in paras:
        if isinstance(p, tuple) and p[0] == "side":         # two media items side by side
            out += '<div class="cs-side">' + "".join(prose([x]).replace('<div class="cs-prose">', "<div>", 1) for x in p[1:]) + "</div>"
            continue
        if isinstance(p, tuple) and p[0] == "donuts":       # donut charts in the accent color, with a legend
            out += '<div class="cs-donuts">' + "".join(donut(c) for c in p[1:]) + "</div>"
            continue
        if isinstance(p, tuple) and p[0] == "rows":         # two-column line items, same look as Measuring success
            head_ = f'<li class="cs-rows-head" aria-hidden="true"><span>{inline(p[1][0])}</span><span>{inline(p[1][1])}</span></li>'
            out += ('<ul class="cs-measures cs-rows">' + head_ + "".join(
                f'<li><span class="cs-measure-name">{inline(a)}</span><span class="cs-measure-primary">{inline(b)}</span></li>'
                for a, b in p[2]) + "</ul>")
            continue
        if isinstance(p, tuple) and p[0] == "table":        # a simple two-column table
            th = "".join(f"<th scope=col>{inline(c)}</th>" for c in p[1])
            rows = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in p[2])
            out += (f'<div class="cs-table-wrap cs-prose-table"><table class="cs-table"><thead><tr>{th}</tr></thead>'
                    f'<tbody>{rows}</tbody></table></div>')
            continue
        if isinstance(p, tuple) and p[0] == "ol":           # a numbered list
            out += "<ol>" + "".join(f"<li>{inline(x)}</li>" for x in p[1]) + "</ol>"
            continue
        if isinstance(p, tuple) and p[0] == "quotes":       # pull quotes, same cards as the insights
            out += '<div class="cs-finding-quotes cs-prose-quotes">' + "".join(
                f'<blockquote class="cs-pullquote"><p>{inline(q)}</p></blockquote>' for q in p[1]) + "</div>"
            continue
        if isinstance(p, tuple) and p[0] == "h3":           # a subheading inside a section
            out += f'<h3 class="cs-subhead">{inline(p[1])}</h3>'
            continue
        if isinstance(p, tuple) and p[0] == "matrix":       # impact / effort map
            out += matrix(p[1])
            continue
        if isinstance(p, tuple) and p[0] == "img":          # a photo between paragraphs
            out += f'<figure class="cs-inline-figure">{img_tag(p[1], p[2])}</figure>'
            continue
        if isinstance(p, tuple) and p[0] == "overlap":      # a photo with a second one tilted over its corner
            out += (f'<figure class="cs-overlap">{img_tag(*p[1])}'
                    f'<span class="cs-overlap-top">{img_tag(*p[2])}</span></figure>')
            continue
        if isinstance(p, list):
            out += "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in p) + "</ul>"
        else:
            out += f"<p>{inline(p)}</p>"
    return f'<div class="cs-prose">{out}</div>'




def matrix(m):
    """Impact / effort map: tagged cells on a grid, a tapered axis for each direction. "+" marks my concepts."""
    cells = ""
    for c in m["cells"]:
        groups = ""
        for name, items in c["groups"]:
            lis = "".join(f'<li class="is-mine">{inline(x[1:])}<span class="sr-only"> (concept I spearheaded)</span></li>'
                          if x.startswith("+") else f"<li>{inline(x)}</li>" for x in items)
            groups += f'<h4>{inline(name)}</h4><ul>{lis}</ul>'
        cells += (f'<div class="cs-matrix-cell" style="grid-area:{c["area"]}">'
                  f'<span class="cs-matrix-tag tone-{c["tone"]}">{inline(c["tag"])}</span>{groups}</div>')
    return (f'<figure class="cs-matrix" aria-label="{html.escape(m["title"])}">'
            f'<figcaption class="cs-matrix-title">{inline(m["title"])}</figcaption>'
            f'<div class="cs-matrix-frame">'
            f'<div class="cs-matrix-y" aria-hidden="true"><span>Higher impact</span><i></i></div>'
            f'<div class="cs-matrix-grid">{cells}</div>'
            f'<div class="cs-matrix-x" aria-hidden="true"><i></i><span>Lower effort</span></div></div>'
            f'<p class="cs-matrix-key"><span></span>Concepts I spearheaded</p></figure>')

def donut(c):
    """An SVG donut chart: slices in tints of the work blue, big number in the middle, legend list beside it."""
    n, r, circ = len(c["slices"]), 70, 2 * 3.14159265 * 70
    total = sum(v for _, v in c["slices"])
    shade = lambda i: "#%02x%02xff" % ((round(215 * i / max(n - 1, 1)),) * 2)   # #0000ff -> #d7d7ff
    arcs, legend, start = "", "", 0.0
    for i, (label, v) in enumerate(c["slices"]):
        length = circ * v / total
        arcs += (f'<circle r="{r}" cx="100" cy="100" fill="none" stroke="{shade(i)}" stroke-width="38" '
                 f'stroke-dasharray="{max(length - 1.2, 0.1):.2f} {circ:.2f}" stroke-dashoffset="{-start:.2f}"/>')
        legend += (f'<li><span class="cs-donut-key" style="background:{shade(i)}"></span>'
                   f'<span class="cs-donut-label">{inline(label)}</span><span class="cs-donut-val">{v:g}%</span></li>')
        start += length
    aria = html.escape(f'{c["title"]}: {c["num"]} {c["unit"]}. ' + "; ".join(
        f'{re.sub(r"\[(PLACEHOLDER|VERIFY): [^\]]+\]", "unlabeled", l)} {v:g}%' for l, v in c["slices"]))
    return (f'<figure class="cs-donut"><figcaption class="cs-donut-title">{inline(c["title"])}</figcaption>'
            f'<div class="cs-donut-body"><svg viewBox="0 0 200 200" role="img" aria-label="{aria}">'
            f'<g transform="rotate(-90 100 100)">{arcs}</g>'
            f'<text x="100" y="104" text-anchor="middle" class="cs-donut-num">{c["num"]}</text>'
            f'<text x="100" y="128" text-anchor="middle" class="cs-donut-unit">{c["unit"]}</text></svg>'
            f'<ul class="cs-donut-legend" aria-hidden="true">{legend}</ul></div></figure>')

def head(n, d):
    if d.get("heading"):
        label = f'<p class="cs-section-label">{inline(d["label"])}</p>' if d.get("label") else ""
        return label + f'<h2 class="cs-heading">{inline(d["heading"])}</h2>'
    # no editorial heading: the label itself is the heading
    return f'<h2 class="cs-heading">{inline(d.get("label", ""))}</h2>'


def after(d):
    """optional media at the end of a section: ("pair", [(src, alt), (src, alt)]) or ("figure", (src, alt))"""
    if not d.get("after"):
        return ""
    kind, v = d["after"]
    if kind == "pair":
        return '<div class="cs-pair">' + "".join(f"<figure>{img_tag(src, alt)}</figure>" for src, alt in v) + "</div>"
    return f'<figure class="cs-figure">{img_tag(*v)}</figure>'


def web_src(src):
    """Use the light copy from tools/make-web-images.py when there is one."""
    from urllib.parse import unquote, quote
    rel = unquote(src)
    if rel.startswith("images/") and not rel.startswith("images/web/"):
        base = "images/web/" + re.sub(r"\.[^./]+$", "", rel[len("images/"):])
        for ext in (".jpg", ".png"):
            if os.path.exists(os.path.join(ROOT, base + ext)):
                return quote(base + ext)
    return src


def img_tag(src, alt):
    src = web_src(src)
    tag = f'<img src="{src.replace(" ", "%20")}" alt="{html.escape(re.sub(r"\[(PLACEHOLDER|VERIFY): [^\]]+\]", "", alt).strip())}" loading="lazy">'
    if re.search(r"\.(gif|webp)$", src, re.I):    # animated: show a still frame to people who prefer reduced motion
        from urllib.parse import unquote
        base = "images/web/" + re.sub(r"\.(gif|webp)$", "-still", unquote(src)[len("images/"):], flags=re.I)
        still = next((base + x for x in (".png", ".jpg") if os.path.exists(os.path.join(ROOT, base + x))), None)
        if still:
            tag = (f'<picture><source srcset="{still.replace(" ", "%20")}" media="(prefers-reduced-motion: reduce)">'
                   f'{tag}</picture>')
    return tag


def video_tag(src, alt):
    """Transparent looping clip: HEVC-with-alpha .mov for Safari, VP9-alpha .webm for everyone else.
    The still frame is the poster, and is all that shows for people who prefer reduced motion."""
    from urllib.parse import unquote
    rel = unquote(src)
    mov = re.sub(r"\.webm$", ".mov", rel)
    still = "images/web/" + re.sub(r"(-alpha)?\.webm$", "-still.png", rel[len("images/"):])
    q = lambda x: x.replace(" ", "%20")
    if rel.endswith(".mp4"):    # an ordinary H.264 clip (no transparency) plays everywhere
        still = "images/web/" + re.sub(r"\.mp4$", "-still.png", rel[len("images/"):])
        srcs = f'<source src="{q(rel)}" type="video/mp4">'
    else:
        srcs = (f'<source src="{q(mov)}" type=\'video/mp4; codecs="hvc1"\'>' if os.path.exists(os.path.join(ROOT, mov)) else "")
        srcs += f'<source src="{q(rel)}" type="video/webm">'
    poster = f' poster="{q(still)}"' if os.path.exists(os.path.join(ROOT, still)) else ""
    return (f'<video class="cs-loop" muted loop playsinline preload="none"{poster} aria-label="{html.escape(alt)}">'
            f'{srcs}</video>')


def media(src, alt, todo):
    if src and src.lower().endswith((".webm", ".mp4")):
        return video_tag(src, alt)
    return img_tag(src, alt) if src else f'<div class="cs-media-placeholder">{inline(todo)}</div>'


def figcap(c):
    return f"<figcaption>{inline(c)}</figcaption>" if c else ""


def render(project, nxt, index):
    e = html.escape
    parts, n, rail = [], 0, []
    for kind, d in project["blocks"]:
        before = n
        if kind == "hero":
            meta = "".join(f"<div><dt>{e(k)}</dt><dd>{inline(v)}</dd></div>" for k, v in d["meta"])
            parts.append(f'''
    <header class="cs-hero" id="overview">
      <p class="cs-name">{inline(project["name"])}</p>
      <h1 class="cs-title">{inline(project["title"])}</h1>
      <p class="cs-lede">{inline(d["lede"])}</p>
      <dl class="cs-meta">{meta}</dl>
      <div class="cs-hero-media">{media(d.get("img"), d.get("alt", ""), d.get("img_todo", ""))}</div>
    </header>''')
        elif kind == "glance":
            items = "".join(f"<div><h2>{e(k)}</h2><p>{inline(v)}</p></div>" for k, v in d["items"])
            metrics = ""
            if d.get("metrics"):
                metrics = '<div class="cs-metrics">' + "".join(
                    f'<div><div class="cs-metric-num">{e(num)}</div><p class="cs-metric-label">{inline(lab)}'
                    f'{f"<span class=cs-metric-note>{inline(note)}</span>" if note else ""}</p></div>'
                    for num, lab, note in d["metrics"]) + "</div>"
            parts.append(f'''
    <section class="cs-glance" aria-label="At a glance">
      <div class="cs-glance-grid">{items}</div>{metrics}
    </section>''')
        elif kind == "section":
            n += 1
            note = f'<p class="cs-note">{inline(d["note"])}</p>' if d.get("note") else ""
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d["body"])}{note}{after(d)}</section>')
        elif kind == "split":
            parts.append(f'''
    <section class="cs-section"><div class="cs-split{" is-flipped" if d.get("flip") else ""}">
      <figure class="cs-figure" style="margin:0">{img_tag(d["img"], d["alt"])}{figcap(d.get("caption"))}</figure>
      {prose(d["body"])}
    </div></section>''')
        elif kind == "figure":
            parts.append(f'\n    <section class="cs-section" style="margin-top:36px"><figure class="cs-figure">'
                         f'{img_tag(d["img"], d["alt"])}{figcap(d.get("caption"))}</figure></section>')
        elif kind == "gallery":
            n += 1
            figs = "".join(f"<figure>{img_tag(src, cap)}</figure>" for src, cap in d["items"])   # no captions; text stays as alt
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}'
                         f'<div class="cs-gallery">{figs}</div></section>')
        elif kind == "quote":
            parts.append(f'\n    <section class="cs-section"><blockquote class="cs-quote"><p>“{inline(d["text"])}”</p>'
                         f'<cite>{inline(d["cite"])}</cite></blockquote></section>')
        elif kind == "insights":
            n += 1
            cards = ""
            for it in d["items"]:
                chain = "".join(f"<li><span>{LABELS[k]}</span>{inline(it[k])}</li>" for k in LABELS)
                cards += f'<article class="cs-insight"><h3 class="cs-insight-title">{inline(it["title"])}</h3><ol class="cs-chain">{chain}</ol></article>'
            parts.append(f'\n    <section class="cs-section">{head(n, d)}<div class="cs-insights">{cards}</div></section>')
        elif kind == "findings":      # insights: evidence, what we heard (quotes), opportunity
            n += 1
            cards = ""
            for k, it in enumerate(d["items"], 1):
                lead = f'<p class="cs-finding-lead">{inline(it["lead"])}</p>' if it.get("lead") else ""
                stats = "".join(f'<div class="cs-finding-stat"><span class="cs-finding-stat-num">{html.escape(num)}</span>'
                                f'<p>{inline(t)}</p></div>' for num, t in it.get("stats", []))
                stats = f'<div class="cs-finding-stats">{stats}</div>' if stats else ""
                ev = f'<div class="cs-finding-evidence">{prose(it["evidence"])}</div>' if it.get("evidence") else ""
                quotes = "".join(f'<blockquote class="cs-pullquote"><p>{inline(q)}</p></blockquote>' for q in it.get("quotes", []))
                if d.get("layout") == "compact":   # everything for one insight fits on one screen
                    def stat_html(num, t):
                        b = f'<strong class="cs-cf-num">{html.escape(num)}</strong>'
                        return inline(t).replace("{n}", b) if "{n}" in t else f"{b} {inline(t)}"
                    stat_ps = "".join(f'<p class="cs-cf-stat">{stat_html(num, t)}</p>' for num, t in it.get("stats", []))
                    qs = "".join(f'<blockquote class="cs-cf-quote"><p>{inline(q)}</p></blockquote>' for q in it.get("quotes", []))
                    cards += (f'<article class="cs-cf" id="insight-{k}"><p class="cs-finding-num">Insight {k:02d}</p>'
                              f'<h3 class="cs-cf-title">{inline(it["title"])}</h3>{lead}'
                              f'<div class="cs-cf-grid"><div><h4>Evidence</h4>{stat_ps}{prose(it.get("evidence", []))}</div>'
                              f'<div><h4>What we heard</h4>{qs}</div></div>'
                              f'<p class="cs-cf-opp"><span>Opportunity</span>{inline(it["opportunity"])}</p></article>')
                    continue
                cards += (f'<article class="cs-finding" id="insight-{k}"><p class="cs-finding-num">Insight {k:02d}</p>'
                          f'<h3 class="cs-finding-title">{inline(it["title"])}</h3>{lead}'
                          f'<h4>Evidence</h4><div class="cs-finding-ev{" has-text" if ev else ""}">{stats}{ev}</div>'
                          f'<h4>What we heard</h4><div class="cs-finding-quotes">{quotes}</div>'
                          f'<div class="cs-finding-opp"><h4>Opportunity</h4><p>{inline(it["opportunity"])}</p></div></article>')
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}'
                         f'<div class="cs-findings">{cards}</div></section>')
        elif kind == "concepts":      # recommended features, each with its supporting insight and an asset slot
            n += 1
            rows = ""
            for it in d["items"]:
                tags = (f'<p class="cs-concept-tags"><span>{"Individual contribution" if it["by"] == "me" else "Team contribution"}</span>'
                        f'<a href="#insight-{it["insight"]}">Supports Insight {it["insight"]:02d}</a></p>')
                rows += (f'<article class="cs-concept{" has-img" if it.get("wide") else ""}"><div class="cs-concept-text">'
                         f'<h3 class="cs-concept-name">{inline(it["name"])}</h3>{tags}{prose(it["body"])}</div>'
                         f'<div class="cs-concept-media">{media(it.get("img"), it["name"], it.get("asset", ""))}</div></article>')
            fig = f'<figure class="cs-figure cs-concepts-figure">{img_tag(*d["figure"])}</figure>' if d.get("figure") else ""
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}{fig}'
                         f'<div class="cs-concepts">{rows}</div></section>')
        elif kind == "columns":
            n += 1
            cols = ""
            for item in d["items"]:
                name, text, *img = item
                cols += (f'<div class="cs-col"><h3>{inline(name)}</h3><p>{inline(text)}</p>'
                         f'{img_tag(img[0], name) if img else ""}</div>')
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}'
                         f'<div class="cs-columns">{cols}</div></section>')
        elif kind == "table":
            n += 1
            th = "".join(f"<th scope=col>{e(c)}</th>" for c in d["cols"])
            rows = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in d["rows"])
            parts.append(f'\n    <section class="cs-section">{head(n, d)}<div class="cs-table-wrap">'
                         f'<table class="cs-table"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div></section>')
        elif kind == "measures":      # proposed metrics: each concept and its primary metric
            n += 1
            rows = "".join(f'<li><span><span class="cs-measure-name">{inline(it["name"])}</span>'
                           f'<span class="cs-measure-goal">{inline(it["goal"])}</span></span>'
                           f'<span class="cs-measure-primary">{inline(it["primary"])}</span></li>' for it in d["items"])
            outro = prose(d["outro"]) if d.get("outro") else ""
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}'
                         f'<ul class="cs-measures">{rows}</ul>{outro}</section>')
        elif kind == "tags":
            n += 1
            tags = "".join(f"<li>{inline(t)}</li>" for t in d["items"])
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}'
                         f'<ul class="cs-tags">{tags}</ul></section>')
        elif kind == "areas":
            n += 1
            rows = ""
            for it in d["items"]:
                if it.get("behold"):
                    m = (f'<div class="cs-embed"><behold-widget feed-id="{it["behold"]}"></behold-widget></div>'
                         '<script>(() => { if (document.querySelector("script[data-behold]")) return; '
                         'const s = document.createElement("script"); s.type = "module"; s.dataset.behold = ""; '
                         's.src = "https://w.behold.so/widget.js"; document.head.append(s); })();</script>')
                elif it.get("embed"):
                    m = f'<div class="cs-media-placeholder">{inline(it["embed"])}</div>'
                elif it.get("imgs"):
                    m = f'<div class="cs-area-imgs" data-count="{len(it["imgs"])}">' + "".join(img_tag(src, alt) for src, alt in it["imgs"]) + "</div>"
                else:
                    m = ""
                rows += f'<div class="cs-area"><div><h3>{inline(it["name"])}</h3>{prose(it["body"])}</div>{m}</div>'
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}<div class="cs-areas">{rows}</div></section>')
        elif kind == "decisions":
            n += 1
            items = ""
            for it in d["items"]:
                pic = f'<figure>{img_tag(*it["img"])}</figure>' if it.get("img") else ""
                items += (f'<details class="cs-decision"><summary><span class="cs-q">{inline(it["q"])}</span>'
                          f'<span class="cs-reveal" aria-hidden="true"></span></summary>'
                          f'<div class="cs-answer"><div><p>{inline(it["a"])}</p></div>{pic}</div></details>')
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}<div class="cs-decisions">{items}</div></section>')
        elif kind == "mini":
            n += 1
            parts.append(f'\n    <section class="cs-section"><div class="cs-mini">{head(n, d)}{prose(d["body"])}</div></section>')
        if n != before:   # a numbered section: anchor it and list it in the side rail
            parts[-1] = parts[-1].replace('<section class="cs-section"', f'<section class="cs-section" id="s{n}"', 1)
            rail.append((n, d.get("rail") or re.sub(r"\[(PLACEHOLDER|VERIFY): [^\]]+\]", "", d.get("label", "")).strip() or f"Section {n}"))

    def proj_link(pr, label, cls):
        sub = pr.get("subtitle") or pr["title"]
        return (f'<a class="{cls}" href="{pr["page"]}"><span class="cs-next-label">{label}</span>'
                f'<span class="cs-next-name">{inline(pr["name"])}</span><span class="cs-next-sub">{inline(sub)}</span></a>')
    cat = project.get("category", "work")
    group = [pr for pr in PROJECTS if pr.get("category", "work") == cat and not pr.get("hidden")]   # prev/next stay within the category
    back_page, back_label = {"work": ("selected-work.html", "All Selected Work"),
                             "projects": ("projects.html", "All Projects")}[cat]
    pair = ""
    if len(group) > 1 and project in group:
        i = group.index(project)
        prv, nxt = group[i - 1], group[(i + 1) % len(group)]
        pair = (f'<div class="cs-next-pair">{proj_link(prv, "\u2190 Previous project", "cs-prev-link")}'
                f'{proj_link(nxt, "Next project \u2192", "cs-next-link")}</div>')
    back_style = "border:0;padding:0" if pair else "padding:28px 0 0"
    parts.append(f'''
    <nav class="cs-next" aria-label="More projects">
      {pair}
      <a class="cs-back" href="{back_page}#case-{project["id"]}" style="{back_style}">\u2190 {back_label}</a>
    </nav>''')

    nav = "".join(
        f'    <a data-cat="{k}" href="{pg}"' + (' class="active" aria-current="page"' if k == cat else "") + f'>{t}</a>\n'
        for k, pg, t in [("work", "selected-work.html", "Work"), ("projects", "projects.html", "Projects"),
                         ("thought", "thought.html", "Thought"), ("play", "play.html", "Play")])
    rail_links = '          <a class="cs-rail-link" href="#overview">Overview</a>\n' + "".join(
        f'          <a class="cs-rail-link" href="#s{k}">{html.escape(lab)}</a>\n' for k, lab in rail)
    footer = re.search(r'<footer class="site-footer">.*?</footer>', open(os.path.join(ROOT, "work.html")).read(), re.S).group(0)
    title_txt = re.sub(r"\[(PLACEHOLDER|VERIFY): [^\]]+\]", "", project["name"]).strip()
    return f"""<!DOCTYPE html>
<!-- generated by tools/build-case-studies.py — edit the content there, then re-run it -->
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Christine Z — {e(title_txt)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,300..700;1,14..32,300..700&family=Host+Grotesk:ital,wght@0,300..800;1,300..800&family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png?v={V}">
  <link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png?v={V}">
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v={V}">
  <link rel="icon" type="image/svg+xml" href="favicon.svg?v={V}">
  <link rel="stylesheet" href="theme.css">
  <link rel="stylesheet" href="case-study.css">
  <style>
    body {{ margin: 0; background: #FAFAF8; display: flex; flex-direction: column; min-height: 100vh; }}
    body > .site-footer {{ margin-top: auto; }}
    @view-transition {{ navigation: auto; }}
  </style>
</head>
<body data-page="{cat}">
  <nav class="top-nav" aria-label="main">
{nav}  </nav>
  <a class="corner-link" href="index.html">Home</a>

  <main class="cs" data-cat="{cat}">
    <div class="cs-layout">
      <nav class="cs-rail" aria-label="Sections">
        <div class="cs-rail-list">
{rail_links}          <span class="cs-rail-dot" aria-hidden="true"></span>
        </div>
      </nav>
      <div class="cs-body">{"".join(parts)}
      </div>
    </div>
  </main>

  {footer}
  <script>
    (() => {{   // looping clips: play while on screen, stay on the still frame for reduced motion
      const clips = document.querySelectorAll("video.cs-loop");
      if (!clips.length || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      const io = new IntersectionObserver((es) => es.forEach((e) => {{
        if (e.isIntersecting) {{ e.target.preload = "auto"; e.target.play().catch(() => {{}}); }} else e.target.pause();
      }}), {{ rootMargin: "200px" }});
      clips.forEach((v) => io.observe(v));
    }})();
  </script>
  <script>
    /* side rail (same as Selected Work): the dot follows the section nearest the middle of the screen */
    (function () {{
      const rail = document.querySelector(".cs-rail");
      if (!rail) return;
      const links = [...rail.querySelectorAll(".cs-rail-link")];
      const dot = rail.querySelector(".cs-rail-dot");
      const secs = links.map((l) => document.getElementById(l.getAttribute("href").slice(1)));
      let frame = 0, current = -1;
      function update() {{
        frame = 0;
        const mid = window.innerHeight / 2;
        // hide the rail once the next-project link / footer comes up, like Selected Work
        const end = document.querySelector(".cs-next");
        rail.classList.toggle("is-on", !end || end.getBoundingClientRect().top > mid);
        let best = 0;
        secs.forEach((sec, i) => {{ if (sec.getBoundingClientRect().top < mid) best = i; }});
        if (best !== current) {{
          current = best;
          links.forEach((l, i) => l.toggleAttribute("aria-current", i === best));
          const l = links[best];
          dot.style.transform = `translateY(${{l.offsetTop + l.offsetHeight / 2 - 4}}px)`;
        }}
      }}
      const queue = () => {{ if (!frame) frame = requestAnimationFrame(update); }};
      window.addEventListener("scroll", queue, {{ passive: true }});
      window.addEventListener("resize", () => {{ current = -1; queue(); }});
      if (document.fonts) document.fonts.ready.then(() => {{ current = -1; update(); }});
      update();
    }})();
  </script>
  <script src="corner-link.js"></script>
  <script src="footer.js"></script>
</body>
</html>
"""


def todos():
    """Every [PLACEHOLDER …] / [VERIFY …] per project, for PORTFOLIO_TODOS.md."""
    out = {}
    for p in PROJECTS:
        found = re.findall(r"\[(PLACEHOLDER|VERIFY): ([^\]]+)\]", repr(p))
        seen, items = set(), []
        for kind, text in found:
            if (kind, text) not in seen:
                seen.add((kind, text)); items.append((kind, text))
        out[p["page"]] = items
    return out


if __name__ == "__main__":
    for i, p in enumerate(PROJECTS):
        nxt = PROJECTS[(i + 1) % len(PROJECTS)]
        open(os.path.join(ROOT, p["page"]), "w").write(render(p, nxt, i + 1))
        print(f"wrote {p['page']}")
    for page, items in todos().items():
        print(f"  {page}: {sum(k == 'PLACEHOLDER' for k, _ in items)} placeholders, {sum(k == 'VERIFY' for k, _ in items)} to verify")
