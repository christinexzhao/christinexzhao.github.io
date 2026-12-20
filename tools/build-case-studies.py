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
        card_metrics=[("16", "co-design participants"), ("7", "prototypes")],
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
                metrics=[("16", "participants across 3 rounds of co-design", ""),
                         ("7", "total prototypes in various fidelities", ""),
                         ("2", "core needs identified through Five Whys, which converged into 1 refined concept", "")])),
            ("section", dict(
                label="Context",
                body=["Since 1851, The New York Times has grown from a print newspaper into a multi-product digital "
                      "platform: news, Games, Cooking, The Athletic, etc. Its bundle of every product for one price is now "
                      "its main growth engine.",
                      "Gen Z arrives at NYT through Games and lifestyle content, not journalism. News primarily reaches Gen Z "
                      "through social media (44% of 18\u201324s globally say it\u2019s their main news source). And reading "
                      "itself is getting harder to ask for (the median American read two books in 2025).",
                      "The challenge was to **make journalism matter in Gen Z's everyday life**, not just as something they "
                      "subscribe to, but as something that shapes how they understand the world. Our brief offered additional "
                      "guardrails: tie the idea to subscriptions, build on what NYT already has, and never compromise "
                      "editorial standards.",
                      "I steered our project toward **the social read**. Rather than assuming Gen Z's news habits are "
                      "explained by short attention spans, my team set out to understand the psychological and emotional "
                      "motivations behind what they choose to spend their attention on.",
                      "We found that Gen Z isn't short on interest in the news; what's missing is a reason to read past the "
                      "headline. I saw an opportunity to use social pressure to drive readership; we brought that social "
                      "pull into the NYT app itself."])),
            ("section", dict(
                label="Research",
                body=[("h3", "What we needed to learn"),
                      ("ul", ["What does news readership amongst Gen Z currently look like?",
                              "What are the psychological barriers to reading news articles in their entirety?",
                              "What role does news play in their social lives?",
                              "Learning from the extreme: what motivates heavy readers to continue reading every day?"]),
                      ("h3", "Who we heard from"),
                      "16 interviewees and co-creators recruited through our team's personal networks. We targeted "
                      "\u201cNews Larpers,\u201d or individuals that skim headlines from social media to know enough for a "
                      "mention at the dinner table.",
                      ("h3", "Our approach"),
                      "We treated this project as an experiment: each prototype was a hypothesis, and each co-creating "
                      "session provided us data to narrow down our hypothesis.",
                      ("process", [
                          ("Round 1 \u00b7 Interviews", "16 interviews",
                           "I led 5 of them. News larpers do care about the news, but something stands between wanting "
                           "to read and actually reading."),
                          ("Round 2 \u00b7 Paper prototypes", "4 sources of challenge",
                           "A bot, peers in person, peers online and yourself. A challenge only mattered when it came from "
                           "someone who matters."),
                          ("Round 3 \u00b7 AI-assisted prototypes", "3 ways to read with your people",
                           "Social proof pulled people in, but the jump from reading to discussing still felt too big."),
                          ("Round 4 \u00b7 Synthesis", "1 refined idea",
                           "Ladder: small steps from comprehension to confidence. Read it, weigh in, talk it.")]),
                      ("h3", "My part"),
                      "I conducted interviews with 5 individuals: 3 \u201cnews larpers\u201d that only skim headlines, 1 heavy "
                      "reader that reads the NYT every day, and 1 baby boomer who is highly engaged in current events through "
                      "news.",
                      "I returned to the \u201cnews larpers\u201d for 3 more rounds of prototype iteration, bringing low-fi "
                      "paper prototypes to a final high-fi and interactive AI prototype."])),
            ("rounds", dict(label="Key insights", items=[
                dict(title="Interviews", fields=[
                         ("Hypothesis", ["News larpers don't really care about the news. They want to know just enough "
                                         "to sound like they do."]),
                         ("Finding", ["They do care. They want to be genuinely informed, especially around the people "
                                      "they're close to. But something stands between wanting to read the news and "
                                      "actually reading it."])],
                     quotes=[("Often I find that when I'm talking to someone about current news, like the recent riots in Paris, I feel "
                              "out of my depth. I want to know more though, I guess I just don't have the motivation to click "
                              "into it most of the time.", None)],
                     opportunity="How might we close the gap between wanting to read and actually reading?"),
                dict(title="Paper and in-person prototypes", fields=[
                         ("Hypothesis", ["Intellectual challenge closes the gap. Readers have to realize what they don't "
                                         "know before they'll want to find out."]),
                         ("Experiments", ["Four sources of challenge.",
                                          ("ol", ["**From a bot:** *Change My Mind.* An AI pushes back on your take at "
                                                  "the end of an article.",
                                                  "**From peers, in person:** *Dinner Discussion.* A live debate about a "
                                                  "current story.",
                                                  "**From peers, digitally:** *WDYT by NYT.* A social feed with friends' "
                                                  "takes and discussion.",
                                                  "**From yourself:** *My NYT.* A reading journal that tracks how your "
                                                  "thinking grows."]),
                                          ("protos", [("images/nyt/prototypes/r2-change-my-mind.jpg", "Change My Mind",
                                                       "Paper prototype of Change My Mind: four hand-drawn phone screens"),
                                                      ("images/nyt/prototypes/r2-dinner-discussion.jpg", "Dinner Discussion",
                                                       "Dinner Discussion: participants debating a current story over dinner"),
                                                      ("images/nyt/prototypes/r2-wdyt.jpg", "WDYT by NYT",
                                                       "Paper prototype of WDYT by NYT: seven hand-drawn screens on pink paper"),
                                                      ("images/nyt/prototypes/r2-my-nyt.jpg", "My NYT",
                                                       "Pencil sketches of My NYT: four screens of a reading journal")])]),
                         ("Finding", ["**A challenge only matters when it comes from someone who matters.** The bot and "
                                      "the journal fell flat. People engaged when someone they respect was on the other "
                                      "side."])],
                     quotes=[("I’d do the multiple choice, but… if it made me write something, I’d be like, eh, I’m out.",
                              "on Change My Mind"),
                             ("I wouldn't engage in a conversation with myself.", "on My NYT"),
                             ("I don't think I would chop it up with certain distant friends but me and my dad would… "
                              "I could see my family getting into it.", "on Dinner Discussion")],
                     opportunity="How might we bring the people you respect into the moment of reading?"),
                dict(title="AI-assisted prototypes", fields=[
                         ("Hypothesis", ["Close relationships are the hook. Reading alongside your people motivates you "
                                         "to read, and then to discuss."]),
                         ("Experiments", [("ol", ["**Change My Mind v.2:** The AI is replaced by someone in your circle, "
                                                  "like Dad, with a shared streak.",
                                                  "**Weekly Family Split:** One question a week, settled at dinner. Votes "
                                                  "stay anonymous until you reveal yours, because participants were "
                                                  "hesitant to share controversial opinions, and both sides' strongest "
                                                  "points appear before you talk.",
                                                  "**WDYT v.2:** A built-out social feed that uses friends' activity as "
                                                  "the hook to read."]),
                                          ("protos", [("images/nyt/prototypes/r3-change-my-mind-v2.jpg", "Change My Mind v.2",
                                                       "Change My Mind v.2: five screens of an AI-assisted prototype"),
                                                      ("images/nyt/prototypes/r3-weekly-family-split.jpg", "Weekly Family Split",
                                                       "Weekly Family Split: five screens of an AI-assisted prototype"),
                                                      ("images/nyt/prototypes/r3-wdyt-v2.jpg", "WDYT v.2",
                                                       "WDYT v.2: five screens of an AI-assisted prototype")])]),
                         ("Finding", ["Social proof pulls people in, but effort pushes them out. Going from reading an "
                                      "article to discussing it still felt like a big jump."])],
                     quotes=[("Social proof is huge, if you see all your friends reading it or doing it, you will feel "
                              "inclined or curious about it.", None),
                             ("Having one takeaway that you could share with friends definitely offers a big talking "
                              "point… I think that's the best thing for kids our age in college to talk about.",
                              None),
                             ("Sometimes I just want to scroll, and I'm not going to want to read a long form article. "
                              "But I want to be better about it.", None)],
                     opportunity="How might we make each step from headline to conversation feel small enough to take, "
                                 "like a zone of proximal development for reading the news?"),
                dict(title="Synthesis into Ladder", fields=[
                         ("What we learned", ["Across three rounds, we learned that our audience:",
                          ("ol", ["Cares about the news and finds it worth discussing",
                                   "Faces real barriers: polarization, the feeling that bringing up the news crosses a "
                                   "line, and not knowing how much others know",
                                   "Needs to **comprehend** a story before they feel **confident** discussing it with "
                                   "people they respect"])]),
                         ("Approach", ["Design every step of reading: who you read with, what you do while you read, "
                                       "and what happens after."]),
                         ("Result", ["**Ladder**, a three-rung system that moves Gen Z from comprehension to confidence, "
                                     "so friends and family can get on the same page and talk about the news together.",
                                     "The goal is for news to become something people share and discuss instead of "
                                     "something each person reads, or skips, alone."])]),
            ])),
            ("demo", dict(
                label="Concept",
                intro=["**Ladder**, a 3-rung layer in the NYT app that makes reading with others more approachable. "
                       "Prototype designed with Claude."],
                # Walk through the steps: one entry per screen. img can be a .png/.jpg/.gif or a .mp4/.webm clip;
                # leave it None to show a dashed placeholder. round = the Key insights round it comes from (or None).
                steps=[dict(name="The ladder appears", when="Before you read", img="images/nyt/nyt-homepage-animation.webp",
                            does="**Social homepage: Your Circle.** The articles your friends and family are reading and "
                                 "highlighting most this week, so more headlines get opened.",
                            need="\u201cI want to know what my friends are reading.\u201d",
                            insight="Social proof pulls people in. Seeing your circle read a story is what makes you curious "
                                    "enough to open it.",
                            quote="I definitely think I would be more inclined to click on articles if I see my friends are "
                                  "commenting on it.", round=3),
                       dict(name="Rung 1: Read it", when="While you read", img="images/nyt/nyt-rung1-animation.webp",
                            does="**Highlight together.** Highlight while you read. Popular lines are underlined and small "
                                 "avatars show what your circle highlighted, pulling you through to the end.",
                            need="Gen Z wants to understand the story, and read it alongside people.",
                            insight="People do want to be informed, especially around the people they're close to. Their "
                                    "highlights turn that pull into a reason to keep reading past the headline.",
                            quote="I would probably read it more closely, because I would want to be more thoughtful about "
                                  "my answer if I knew my friends were going to see it.", round=1),
                       dict(name="Rung 2: Weigh in", when="At the end", img="images/nyt/nyt-rung2-animation.webp",
                            does="**Take a stance.** Take a stance with one tap. Once you answer, you see where your "
                                 "friends landed and how everyone else split.",
                            need="Wanting to back up what they think in front of people they respect.",
                            insight="A challenge only matters when it comes from someone who matters. People would tap a "
                                    "multiple-choice answer but dropped off when asked to write, so weighing in takes one tap.",
                            quote="I want them to think I know what I'm talking about, even if they don't agree with me, "
                                  "that I can defend my point of view.", round=2),
                       dict(name="Rung 3: Talk it", when="After you read", img="images/nyt/nyt-rung3-animation.webp",
                            does="**Share and talk.** Send the article and your highlights to your people, so everyone "
                                 "shows up with the same facts.",
                            need="Being on the same page, so you can actually talk about it.",
                            insight="Not knowing how much others know is a real barrier to bringing up the news. Sharing "
                                    "the article and your highlights puts everyone on the same page first.",
                            quote="The debate was only worth it when everyone knew what they were talking about.", round=4),
                       dict(name="Your ladder", when="See where you stand", img="images/nyt/nyt-you-animation.webp",
                            does="**You page.** Shows your progress on the ladder: how far you climbed on each article you "
                                 "opened this month. It also lists the articles you haven't taken to Rung 3 yet, so you "
                                 "can pick up where you stopped and finish the climb.",
                            need="To see how far they've climbed, and what's left to finish.",
                            insight="Social proof pulls people in, but effort pushes them out. Showing what's left breaks "
                                    "the climb into small steps that feel easy to take.", round=3)],
                # Watch full demo: an .mp4/.webm (autoplays muted, loops) or a .gif
                video="images/nyt/full_flow-phone.mp4", video_alt="Full demo of Ladder in the New York Times app")),
            ("section", dict(
                label="Measuring success",
                body=["**Still to prove:** whether a group's highlights get people to finish an article and read it more "
                      "closely. Every metric below is proposed for a pilot. None has been measured yet.",
                      ("h3", "North star: completed reads"),
                      "**The share of articles opened from Your Circle that are read to the end, compared with articles "
                      "opened from the regular feed.**",
                      "A completed read means scrolling to the end and spending at least a minimum amount of time on the "
                      "page, so skimming to the bottom doesn't count. This is the one metric that directly tests Ladder's "
                      "riskiest assumption. If people still stop at the headline when their circle has read the story, "
                      "nothing else in the ladder matters.",
                      ("h3", "Signals for each rung"),
                      ("table", ["Rung", "What it shows", "Signal"], [
                          ["**The ladder appears**", "People open articles because of their circle",
                           "Rate of opening articles from Your Circle vs. the Today feed"],
                          ["**Rung 1: Read it**", "Friends' highlights pull people through the article",
                           "Share of reads with at least one unprompted highlight; time spent on paragraphs friends "
                           "highlighted"],
                          ["**Rung 2: Weigh in**", "Readers commit to a view once they've finished",
                           "Stance rate among readers who finish the article"],
                          ["**Rung 3: Talk it**", "Reading leads to conversation",
                           "Share and reply rate on \u201cTalk it\u201d"],
                          ["**Climbing the ladder**", "The steps feel small enough to take",
                           "Share of readers who move from each rung to the next"]]),
                      ("h3", "Long-term outcomes"),
                      "**Better comprehension.** \u201cI understand this article.\u201d",
                      "**More confidence.** \u201cI feel comfortable discussing this story with someone I respect.\u201d",
                      "**A lasting habit.** \u201cReading the news together is a habit that outlasts the novelty.\u201d",
                      "**Trust.** \u201cI trust that the NYT delivers accurate and important news.\u201d",
                      "**Growth for NYT.** \u201cMembers that I invite to become a part of my Circle become new readers "
                      "and subscribers.\u201d"])),
            ("section", dict(
                label="Feedback",
                body=["After presenting Ladder, we collected 20 written critique sheets. Praise centered on two things: "
                      "the ladder framing (7 of 20) and the social insight underneath it.",
                      ("h3", "What resonated"),
                      ("quotes", ["I think the insight is incredible, noticing the gap of how people want to read the "
                                  "news, and not actually reading them.",
                                  "Love the insight centers on isolation \u2014 this doesn\u2019t just help people engage "
                                  "in journalism, it solves loneliness + connection.",
                                  "Ladder framing is interesting & great for storytelling & showing the purpose of each "
                                  "feature.",
                                  "I like that you make news reading feel genuinely social and get people to not only "
                                  "read, but actually engage with the news [\u2026] You\u2019re starting valuable "
                                  "discussions about the news.",
                                  "I love the rung structure, makes the stakes + the path out of it super clear.",
                                  "I would be compelled to read what my friends read."]),
                      ("h3", "What I'd explore next"),
                      "**Is this just social media?** The most common question (5 of 20) was how Ladder stays different "
                      "from a feed. I'd test whether keeping circles small and centering the article itself, not posts "
                      "about it, keeps reading the point.",
                      "**Privacy and circles.** Four sheets asked about anonymity and belonging to more than one circle. "
                      "I'd explore what readers are comfortable having friends see, and how to separate family, friends "
                      "and coworkers."])),
            ("section", dict(
                label="Reflection",
                body=["In this deep, end-to-end user research project, the most important skill I learned was extracting "
                      "what people left unsaid. Closing that say-do gap meant digging under what they told us. It took five "
                      "whys to get from \u201cI'd read more closely if my friends saw my answer\u201d to \u201cI don't want "
                      "people I respect to think I didn't try.\u201d Many of our best decisions came from reading between "
                      "the lines.",
                      "I learned how to truly design for what emerges from the insights, not what we think they want. I was "
                      "surprised by how consistently participants cut the features we were most excited about, and learned "
                      "how to not stay married to an idea. Writing, journaling, leaderboards and streaks all went. **What "
                      "remained was the simplest idea we had: knowing someone you care about read the same story.**",
                      "I also learned to treat AI prototyping as a floor, not a ceiling. Building with Claude took us from "
                      "sketch to clickable prototype in an afternoon, so we could test seven directions instead of two. But "
                      "the AI defaulted to patterns that already exist, like streaks and comment threads. The skill I "
                      "practiced most was keeping my judgment as a designer: pushing back on those defaults, moving past "
                      "the first \u201cpedestrian\u201d idea, and letting co-creation decide what was worth building.",
                      "I'm proud of the final concept we landed on. I'm close to the news-larper persona myself, and Ladder "
                      "is something that could genuinely change how I read the news. I believe in the power of making the "
                      "news social again.",
                      ("img", "images/nyt/nyt-final-hero.png",
                       "Three Ladder screens in the New York Times app: the Your Circle homepage, a message to Dad "
                       "sharing the article, and the You page showing your ladder this week")])),
        ]),

    dict(
        id="social-health", page="social-health.html", name="Social Health in Mobile Home Communities",
        # hidden=True,   # unlisted until the case study is written: no Selected Work card, no prev/next links
        # (shown for now while it's being filled in; put hidden=True back before publishing if it isn't finished)
        title="Designing for the social fabric of a neighborhood.",
        subtitle="Making it safe to ask a neighbor for help.",
        disciplines=["Generative Research", "Social Impact", "Systems Design"],
        card_img="images/social%20health/flyers.jpg",
        card_metrics=[("4", "residents interviewed, plus park staff"), ("2", "concepts tested, paper and digital")],
        # Fran is named with her permission; other residents and contacts are named by role
        blocks=[
            ("hero", dict(
                lede="We were asked to help a Bay Area trailer park cope with extreme heat. Residents showed us the real "
                     "problem was power limits, and beneath that, handling them alone. So we designed ways to make it "
                     "easy, and safe, to ask a neighbor for help.",
                img="images/social%20health/flyers.jpg",
                alt="A hand holding two printed prototypes: a yellow \u201cHow many amps?\u201d fridge guide and a blue "
                    "\u201cCan you help?\u201d sign for asking neighbors for a hand",
                meta=[("Team", "Christine Zhao, Elise Murphy, Emmet Kenney"),
                      ("Course", "Design 264"),
                      ("Methods", "Interviews, assumption testing, concept testing"),
                      ("Skills", "Generative research, social impact, systems design")])),
            ("section", dict(label="Context", body=[
                "The brief: *how might we improve cooling center access for trailer park residents during extreme heat?*",
                "We spent time at a mobile home park and interviewed four residents, the park managers and a community "
                "contact. One of them, Fran, has lived there for 31 years. She came because it was the cheapest way for "
                "a single person to live in the Bay Area, and she learned everything about her trailer from a friend she "
                "met in the park."])),
            ("quote", dict(
                text="We used to have a lot of families and more of a community atmosphere. But now\u2026 they're pretty "
                     "much to themselves. So it's not really, you know, a community.",
                cite="Fran, 31 years at the park")),
            ("table", dict(label="Assumptions, tested",
                           cols=["We assumed", "What we found"],
                           rows=[["Trailer park residents are one group with the same needs.",
                                  "Every resident's experience was different, even between neighbors."],
                                 ["People who live in trailer parks are poor and isolated.",
                                  "Nearly everyone had AC at home and in their cars, plus phones and solid digital access."],
                                 ["They want our help, with heat.",
                                  "People were wary of us at first, and able to help themselves. The bigger issue was the culture."]])),
            ("insights", dict(label="Insights", items=[
                dict(title="Power limits, not heat",
                     evidence="Fran: \u201cThe air conditioner draws 15 amps\u2026 which means I can't turn on the microwave "
                              "oven or the system will shut down.\u201d",
                     insight="Older hookups carry about 30 amps. On hot days, the AC alone uses half of it.",
                     implication="Anyone who doesn't know the limit trips the breaker. The fixes are simple, but only "
                                 "if someone has taught you.",
                     opportunity="Make power limits easy to understand at a glance."),
                dict(title="Know-how lives in people",
                     evidence="Fran learned her trailer from a friend she met in the park. Others ask the park office. "
                              "\u201cMore often than not they'll come and ask me: I have no power, what happened?\u201d",
                     insight="Help flows through relationships, and the park has fewer of them than it used to. "
                             "Stigma makes people slow to ask.",
                     implication="People who aren't connected deal with problems alone.",
                     opportunity="Help neighbors see who knows what, and make asking feel normal."),
            ])),
            ("section", dict(label="Reframe", body=[
                "We moved from cooling centers to community: *how might we use knowledge as a tool to bring trailer park "
                "residents together, and help them live more efficiently?*",
                "What if people knew what their neighbors could help with, and trusted each other enough to ask? Trust "
                "inside one park could spread between parks, and eventually between people who live in trailer parks "
                "and people who don't."])),
            ("section", dict(label="Two concepts", body=[
                "**Pen and paper:** a \u201cHow many amps?\u201d guide for the fridge, plus two signs: "
                "\u201cCan you help?\u201d to ask for a hand, and \u201cCome knock!\u201d to offer one.",
                "**Digital:** an app with a neighbor directory by skill, park info, a power check that adds up "
                "appliances on a circuit, and messaging.",
                "Both are free and use plain language, with support for other languages."])),
            ("figure", dict(img="images/social%20health/paper-prototypes.jpg",
                            alt="Paper prototypes: the How many amps? guide, the Can you help? sign and the Come knock! sign",
                            caption="Pen and paper: a power guide for the fridge, and signs to ask for or offer help")),
            ("figure", dict(img="images/social%20health/digital-prototype.jpg",
                            alt="Digital prototype screens: Neighbors, Park Info, Power check and Messages",
                            caption="Digital: neighbors, park info, power check and messages")),
            ("section", dict(label="Testing and iteration", body=[
                "We tested both concepts with the park managers, a community contact and a resident.",
                ("ul", ["People overwhelmingly preferred digital over paper.",
                        "Connection mattered in residential parks, more than energy alone.",
                        "Anonymity might matter to some residents."]),
                "So we dropped the paper version and designed for lighter-weight connection: a simple profile, "
                "the option to connect with nearby neighbors and keep them, and opt-in reporting to the county "
                "public health department.",
                "**Next test:** residents use it for a week. It's working if there are fewer power cutoffs, faster help "
                "after an outage, and more neighbors checking on neighbors."])),
            ("section", dict(label="Reflection", body=[
                "Design can't upgrade the wiring, it needs buy-in from management and residents, and not everyone wants "
                "to be connected. We also had to unlearn seeing ourselves as the ones coming to help.",
                "What we're really designing toward is a place where it's safe to ask for help, from a neighbor or from "
                "public health, and where community itself is the intervention."])),
        ]),

    dict(
        # category="building": a card under "Currently Building", right after the Selected Work cards.
        # soon=…: the card isn't clickable yet and shows this text on hover; delete it to link the card to the page.
        id="sync", page="sync.html", name="Sync", category="building",
        title="Never ask \u201cwhen are you free?\u201d again.",
        subtitle="Never ask \u201cwhen are you free?\u201d again.",
        disciplines=["App Development", "Product Design"],
        # app screens already framed as iPhones (simulator toolbar cropped off; originals in images/sync/originals).
        # card_phones: side by side on the card. gallery: clickable, one screen at a time, (src, caption, alt).
        # Kept to the simplest ideas on purpose: no feature mechanics, for IP reasons.
        card_img=None, card_metrics=[],
        card_phones=[("images/sync/2-find-the-time.webp", "Sync lining up two calendars to find a free slot"),
                     ("images/sync/1-welcome.webp", "Sync's welcome screen: friends as bubbles in circles around you"),
                     ("images/sync/5-say-yes.webp", "A suggested lunch with Sam, ready to send")],
        blocks=[
            ("hero", dict(
                gallery=[("images/sync/1-welcome.webp", "Never lose touch",
                          "Welcome screen: friends as colored bubbles in circles around you"),
                         ("images/sync/2-find-the-time.webp", "We find the time",
                          "Two calendars side by side with a shared free slot highlighted"),
                         ("images/sync/3-calendar-private.webp", "Your calendar stays private",
                          "An event on your phone shows up to friends only as Busy"),
                         ("images/sync/4-bring-friends.webp", "Bring your friends",
                          "Adding friends to your circles"),
                         ("images/sync/5-say-yes.webp", "Then just say yes",
                          "A suggested lunch with a friend, ready to send")],
                lede="Sync knows who, what, when, and where. It finds a time you and a friend are both free and "
                     "suggests a plan. One tap sends the invite.",
                meta=[("Status", "Working prototype"),
                      ("Stack", "React Native, Expo, Supabase"),
                      ("Skills", "App development, product design")])),
            # timeline: (when, stage, what it means, state); state is "done", "now" or "next"
            ("timeline", dict(label="Where it's at", items=[
                ("Now", "Working prototype", "The core app works end to end, from onboarding to sending an invite, "
                                             "and is covered by 53 automated tests.", "now"),
                ("Next", "TestFlight beta", "Polishing the design and getting it into testers' hands.", "next"),
                ("Then", "App Store launch", "A public release on the App Store.", "next"),
            ])),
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


def proto_btn(src, cap, alt):
    """a small "View prototype" link; the image only appears (in a lightbox) when it's clicked"""
    return (f'<button type="button" class="cs-proto" data-full="{web_src(src).replace(" ", "%20")}" '
            f'data-caption="{html.escape(cap)}" data-alt="{html.escape(alt)}">'
            f'<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="1.5" y="2.5" width="13" height="11" rx="1.5"/>'
            f'<path d="M1.5 11l3.5-3.5 3 3 2-2 4.5 4.5"/><circle cx="10.5" cy="6" r="1.2"/></svg>'
            f'View<span class="visually-hidden"> {html.escape(cap)}</span> prototype</button>')


def prose(paras):
    out = ""
    paras = list(paras)
    for i, p in enumerate(paras):
        if isinstance(p, tuple) and p[0] == "protos" and i and isinstance(paras[i - 1], tuple) and paras[i - 1][0] == "ol":
            continue                                        # already attached to the numbered list above it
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
        if isinstance(p, tuple) and p[0] == "ul":           # a bulleted list
            out += "<ul>" + "".join(f"<li>{inline(x)}</li>" for x in p[1]) + "</ul>"
            continue
        if isinstance(p, tuple) and p[0] == "ol":           # a numbered list (+ a "View prototype" link per item)
            nxt = paras[i + 1] if i + 1 < len(paras) else None
            protos = nxt[1] if isinstance(nxt, tuple) and nxt[0] == "protos" else []
            out += "<ol>" + "".join(f"<li>{inline(x)}{' ' + proto_btn(*protos[k]) if k < len(protos) else ''}</li>"
                                    for k, x in enumerate(p[1])) + "</ol>"
            continue
        if isinstance(p, tuple) and p[0] == "quotes":       # pull quotes, same cards as the insights
            out += '<div class="cs-finding-quotes cs-prose-quotes">' + "".join(
                f'<blockquote class="cs-pullquote"><p>{inline(q)}</p></blockquote>' for q in p[1]) + "</div>"
            continue
        if isinstance(p, tuple) and p[0] == "process":      # diverge / converge graphic, one column per round
            out += process_graphic(p[1])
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




def process_graphic(rounds):
    """Each round widens (diverge) then pinches (converge); the shape shrinks round by round and ends in a dot."""
    n, w, mid = len(rounds), 1000, 70
    amps = [64, 44, 32, 18][:n] + [16] * max(0, n - 4)
    col = w / n

    def edge(sign):
        d = f"M0,{mid - sign * 3}"
        for i, a in enumerate(amps):
            x0, xp, x1 = i * col, i * col + col / 2, (i + 1) * col
            y_end = mid if i == n - 1 else mid - sign * 3
            d += (f" C{x0 + col * 0.22:.0f},{mid - sign * 3} {xp - col * 0.24:.0f},{mid - sign * a} {xp:.0f},{mid - sign * a}"
                  f" S{x1 - col * 0.22:.0f},{y_end} {x1 - (8 if i == n - 1 else 0):.0f},{y_end}")
        return d
    top, bot = edge(1), edge(-1)
    svg = (f'<svg class="cs-process-wave" viewBox="-4 0 {w + 8} {mid * 2}" preserveAspectRatio="none" aria-hidden="true">'
           f'<path d="{top}" class="cs-process-line"/>'
           f'<path d="{bot}" class="cs-process-line"/></svg>'
           f'<span class="cs-process-dot" aria-hidden="true"></span>'
           f'<span class="cs-process-tag" style="left:{col * 0.5 / w * 100:.1f}%">Diverge</span>'
           f'<span class="cs-process-tag is-low" style="left:{col / w * 100:.1f}%">Converge</span>')
    cols = "".join(f'<li class="cs-process-col{" is-final" if i == n - 1 else ""}"><p class="cs-process-label">{inline(lab)}</p>'
                   f'<p class="cs-process-big">{inline(big)}</p><p class="cs-process-desc">{inline(desc)}</p></li>'
                   for i, (lab, big, desc) in enumerate(rounds))
    alt = "Diagram: ideas widen and narrow over four rounds, " + ", then ".join(b for _, b, _ in rounds) + "."
    return (f'<figure class="cs-process" role="img" aria-label="{html.escape(alt)}">'
            f'<div class="cs-process-graph">{svg}</div><ol class="cs-process-cols">{cols}</ol></figure>')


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
    """every section is headed by its simple label (Context, Research, …)"""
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


def phone_frames(items):
    """app screenshots, each in an iPhone frame, side by side: items = [(src, alt), …]"""
    return '<div class="phones">' + "".join(f'<div class="phone">{img_tag(src, alt)}</div>' for src, alt in items) + "</div>"


def phone_gallery(items):
    """clickable gallery of app screens, one at a time: items = [(src, caption, alt), …]"""
    e = html.escape
    n = len(items)
    shots = "".join(f'<div class="pg-shot{" is-on" if i == 0 else ""}"{"" if i == 0 else " aria-hidden=\"true\""}>'
                    f'{img_tag(src, alt)}</div>' for i, (src, cap, alt) in enumerate(items))
    steps = "".join(f'<li><button type="button" class="pg-step" data-i="{i}"{" aria-current=\"true\"" if i == 0 else ""}>'
                    f'<span class="pg-num">{i + 1:02d}</span>{e(cap)}</button></li>' for i, (src, cap, alt) in enumerate(items))
    return f'''<div class="cs-hero-media pg" role="group" aria-roledescription="gallery" aria-label="App screens">
        <button type="button" class="pg-stage" aria-label="Next screen">{shots}</button>
        <div class="pg-side">
          <ol class="pg-steps">{steps}</ol>
          <div class="pg-controls">
            <button type="button" class="pg-prev" aria-label="Previous screen">\u2190</button>
            <span class="pg-count" aria-live="polite">1 / {n}</span>
            <button type="button" class="pg-next" aria-label="Next screen">\u2192</button>
          </div>
        </div>
      </div>
      <script>
      document.querySelectorAll(".pg").forEach((g) => {{
        const shots = [...g.querySelectorAll(".pg-shot")], steps = [...g.querySelectorAll(".pg-step")];
        const count = g.querySelector(".pg-count");
        let cur = 0;
        const show = (i) => {{
          cur = (i + shots.length) % shots.length;
          shots.forEach((s, k) => {{ s.classList.toggle("is-on", k === cur); s.toggleAttribute("aria-hidden", k !== cur); }});
          steps.forEach((b, k) => b.toggleAttribute("aria-current", k === cur));
          count.textContent = (cur + 1) + " / " + shots.length;
        }};
        steps.forEach((b, k) => b.addEventListener("click", () => show(k)));
        g.querySelector(".pg-prev").addEventListener("click", () => show(cur - 1));
        g.querySelector(".pg-next").addEventListener("click", () => show(cur + 1));
        g.querySelector(".pg-stage").addEventListener("click", () => show(cur + 1));
        g.addEventListener("keydown", (ev) => {{
          if (ev.key === "ArrowRight") {{ show(cur + 1); ev.preventDefault(); }}
          if (ev.key === "ArrowLeft") {{ show(cur - 1); ev.preventDefault(); }}
        }});
      }});
      </script>'''


def media(src, alt, todo):
    if src and src.lower().endswith((".webm", ".mp4")):
        return video_tag(src, alt)
    return img_tag(src, alt) if src else f'<div class="cs-media-placeholder">{inline(todo)}</div>'


def figcap(c):
    return f"<figcaption>{inline(c)}</figcaption>" if c else ""


def css_version():
    """short hash of case-study.css, so browsers fetch the new stylesheet whenever it changes"""
    import hashlib
    return hashlib.md5(open(os.path.join(ROOT, "case-study.css"), "rb").read()).hexdigest()[:8]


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
      {phone_gallery(d["gallery"]) if d.get("gallery") else
       f'<div class="cs-hero-media">{phone_frames(d["phones"])}</div>' if d.get("phones") else
       f'<div class="cs-hero-media">{media(d.get("img"), d.get("alt", ""), d.get("img_todo", ""))}</div>' if d.get("img") or d.get("img_todo") else ""}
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
        elif kind == "rounds":        # research rounds: hypothesis, experiments, finding, quotes, opportunity
            n += 1
            cards = ""
            for k, it in enumerate(d["items"], 1):
                fields = "".join(f'<div class="cs-round-field"><h4>{inline(lab)}</h4>{prose(body)}</div>'
                                 for lab, body in it["fields"])
                qs = "".join(f'<blockquote class="cs-cf-quote{" is-todo" if q.startswith("[PLACEHOLDER") else ""}"><p>{inline(q)}</p>'
                             f'{f"<cite>{inline(cite)}</cite>" if cite else ""}</blockquote>'
                             for q, cite in it.get("quotes", []))
                qs = f'<div class="cs-round-quotes">{qs}</div>' if qs else ""
                opp = (f'<p class="cs-cf-opp"><span>Opportunity</span>{inline(it["opportunity"])}</p>'
                       if it.get("opportunity") else "")
                cards += (f'<article class="cs-cf cs-round" id="round-{k}"><p class="cs-finding-num">Round {k:02d}</p>'
                          f'<h3 class="cs-cf-title">{inline(it["title"])}</h3>{fields}{qs}{opp}</article>')
            parts.append(f'\n    <section class="cs-section">{head(n, d)}<div class="cs-findings">{cards}</div></section>')
        elif kind == "demo":          # Concept: tabs for a guided step-through and a full demo clip
            n += 1
            steps = d["steps"]
            nav = "".join(f'<li><button type="button" class="cs-demo-step-btn" data-step="{i}"'
                          f'{" aria-current=\"step\"" if i == 0 else ""}><span class="cs-demo-num">{i + 1}</span>'
                          f'<span class="cs-demo-step-name">{inline(st["name"])}</span></button></li>'
                          for i, st in enumerate(steps))
            slides = ""
            for i, st in enumerate(steps):
                link = (f' <a class="cs-demo-round" href="#round-{st["round"]}">From Round {st["round"]}\u00a0\u2192</a>'
                        if st.get("round") else "")
                slides += (f'<div class="cs-demo-slide" data-step="{i}"{" hidden" if i else ""}>'
                           f'<div class="cs-demo-screen">{media(st.get("img"), st["name"], P("screen for " + st["name"]))}</div>'
                           f'<div class="cs-demo-text"><p class="cs-finding-num">Step {i + 1} of {len(steps)}'
                           f'{" \u00b7 " + inline(st["when"]) if st.get("when") else ""}</p>'
                           f'<h3 class="cs-demo-title">{inline(st["name"])}</h3>'
                           f'<h4>What it does</h4><p>{inline(st["does"])}</p>'
                           + (f'<h4>The need</h4><p>{inline(st["need"])}</p>' if st.get("need") else "")
                           + f'<h4>The insight behind it</h4><p>{inline(st["insight"])}{link}</p>'
                           + (f'<blockquote class="cs-cf-quote"><p>{inline(st["quote"])}</p></blockquote>' if st.get("quote") else "")
                           + '</div></div>')
            pid = project["id"]
            parts.append(f'''
    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}
      <div class="cs-demo">
        <div class="cs-demo-tabs" role="tablist" aria-label="How to view the concept">
          <button type="button" role="tab" id="{pid}-tab-steps" aria-controls="{pid}-steps" aria-selected="true">Walk through the steps</button>
          <button type="button" role="tab" id="{pid}-tab-video" aria-controls="{pid}-video" aria-selected="false" tabindex="-1">Watch full demo</button>
        </div>
        <div class="cs-demo-panel" role="tabpanel" id="{pid}-steps" aria-labelledby="{pid}-tab-steps">
          <ol class="cs-demo-nav">{nav}</ol>
          <div class="cs-demo-slides" aria-live="polite">{slides}</div>
          <div class="cs-demo-controls">
            <button type="button" class="cs-demo-prev" disabled>← Previous</button>
            <button type="button" class="cs-demo-next">Next →</button>
          </div>
        </div>
        <div class="cs-demo-panel" role="tabpanel" id="{pid}-video" aria-labelledby="{pid}-tab-video" hidden>
          <div class="cs-demo-video">{media(d.get("video"), d.get("video_alt", ""), P("full demo clip (.mp4 or .webm)"))}</div>
        </div>
      </div>
    </section>''')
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
        elif kind == "timeline":      # stages on a line: done / now / next
            n += 1
            steps = "".join(f'<li class="cs-tl-step is-{state}"{" aria-current=\"step\"" if state == "now" else ""}>'
                            f'<span class="cs-tl-dot" aria-hidden="true"></span>'
                            f'<p class="cs-tl-when">{inline(when)}</p><h3 class="cs-tl-name">{inline(name)}</h3>'
                            f'<p class="cs-tl-body">{inline(body)}</p></li>' for when, name, body, state in d["items"])
            parts.append(f'\n    <section class="cs-section">{head(n, d)}{prose(d.get("intro", []))}'
                         f'<ol class="cs-timeline">{steps}</ol></section>')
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
    back_page, back_label = {"work": ("index.html", "All Selected Work"),   # Selected Work lives on the home page
                             "building": ("index.html", "All Selected Work"),   # Currently Building sits under it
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

    color_cat = {"building": "work"}.get(cat, cat)   # Currently Building takes Selected Work's color and menu item
    nav = "".join(
        f'    <a data-cat="{k}" href="{pg}"' + (' class="active" aria-current="page"' if k == color_cat else "") + f'>{t}</a>\n'
        for k, pg, t in [("work", "selected-work.html", "Work"), ("projects", "projects.html", "Projects"),
                         ("thought", "thought.html", "Thought"), ("play", "play.html", "Play")])
    rail_links = '          <a class="cs-rail-link" href="#overview">Overview</a>\n' + "".join(
        f'          <a class="cs-rail-link" href="#s{k}">{html.escape(lab)}</a>\n' for k, lab in rail)
    footer = re.search(r'<footer class="site-footer">.*?</footer>', open(os.path.join(ROOT, "work.html")).read(), re.S).group(0)
    title_txt = re.sub(r"\[(PLACEHOLDER|VERIFY): [^\]]+\]", "", project["name"]).strip()
    # unfinished pages (hidden, on Projects while it's "Coming soon", or a card that isn't linked yet) stay out of search results
    robots = ('  <meta name="robots" content="noindex">\n'
              if project.get("hidden") or project.get("soon") or project.get("category", "work") == "projects" else "")
    return f"""<!DOCTYPE html>
<!-- generated by tools/build-case-studies.py — edit the content there, then re-run it -->
<html lang="en">
<head>
  <meta charset="UTF-8">
{robots}  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Christine Z — {e(title_txt)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,300..700;1,14..32,300..700&family=Host+Grotesk:ital,wght@0,300..800;1,300..800&family=Nanum+Myeongjo:wght@400;700;800&display=swap" rel="stylesheet">
  <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png?v={V}">
  <link rel="icon" type="image/png" sizes="192x192" href="favicon-192.png?v={V}">
  <link rel="apple-touch-icon" href="apple-touch-icon.png?v={V}">
  <link rel="icon" type="image/svg+xml" href="favicon.svg?v={V}">
  <link rel="stylesheet" href="theme.css">
  <link rel="stylesheet" href="case-study.css?v={css_version()}">
  <style>
    body {{ margin: 0; background: #FAFAF8; display: flex; flex-direction: column; min-height: 100vh; }}
    body > .site-footer {{ margin-top: auto; }}
    @view-transition {{ navigation: auto; }}
  </style>
</head>
<body data-page="{color_cat}">
  <nav class="top-nav" aria-label="main">
{nav}  </nav>
  <a class="corner-link" href="index.html">Home</a>

  <main class="cs" data-cat="{color_cat}">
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
    /* Concept demo: tabs (Walk through the steps / Watch full demo) and the step-through */
    document.querySelectorAll(".cs-demo").forEach((demo) => {{
      const tabs = [...demo.querySelectorAll('[role="tab"]')];
      const panels = tabs.map((t) => document.getElementById(t.getAttribute("aria-controls")));
      const pick = (i, focus) => {{
        tabs.forEach((t, j) => {{ t.setAttribute("aria-selected", i === j); t.tabIndex = i === j ? 0 : -1; panels[j].hidden = i !== j; }});
        if (focus) tabs[i].focus();
      }};
      tabs.forEach((t, i) => {{
        t.addEventListener("click", () => pick(i));
        t.addEventListener("keydown", (e) => {{
          if (e.key === "ArrowRight" || e.key === "ArrowLeft") {{
            e.preventDefault(); pick((i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length, true);
          }}
        }});
      }});
      const slides = [...demo.querySelectorAll(".cs-demo-slide")];
      const btns = [...demo.querySelectorAll(".cs-demo-step-btn")];
      const prev = demo.querySelector(".cs-demo-prev"), next = demo.querySelector(".cs-demo-next");
      let cur = 0;
      const go = (i) => {{
        cur = Math.max(0, Math.min(slides.length - 1, i));
        slides.forEach((s, j) => (s.hidden = j !== cur));
        btns.forEach((b, j) => (j === cur ? b.setAttribute("aria-current", "step") : b.removeAttribute("aria-current")));
        prev.disabled = cur === 0;
        next.disabled = cur === slides.length - 1;
      }};
      btns.forEach((b, i) => b.addEventListener("click", () => go(i)));
      prev.addEventListener("click", () => go(cur - 1));
      next.addEventListener("click", () => go(cur + 1));
      demo.querySelectorAll(".cs-demo-screen").forEach((sc) => sc.addEventListener("click", () => go(cur + 1 < slides.length ? cur + 1 : 0)));
    }});
  </script>
  <script>
    /* prototype thumbnails: click to see full size in a lightbox (Esc, the X or the backdrop closes it) */
    (() => {{
      const thumbs = document.querySelectorAll(".cs-proto");
      if (!thumbs.length) return;
      const box = document.createElement("dialog");
      box.className = "cs-lightbox";
      box.innerHTML = '<button type="button" class="cs-lightbox-close" aria-label="Close">\u00d7</button><figure><img alt=""><figcaption></figcaption></figure>';
      (document.querySelector(".cs") || document.body).appendChild(box);   // inside .cs so it gets the page colors
      const img = box.querySelector("img"), cap = box.querySelector("figcaption");
      let opener = null;
      thumbs.forEach((t) => t.addEventListener("click", () => {{
        opener = t;
        img.src = t.dataset.full; img.alt = t.dataset.alt; cap.textContent = t.dataset.caption;
        box.showModal();
      }}));
      box.addEventListener("click", (e) => {{ if (e.target === box || e.target.closest(".cs-lightbox-close")) box.close(); }});
      box.addEventListener("close", () => opener && opener.focus());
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
