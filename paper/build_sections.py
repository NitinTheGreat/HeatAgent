"""Write the section scaffolds. Prose is a DRAFT for the authors to rewrite.

Kept as a script so the whole scaffold regenerates in one step, and so the
"this is a draft" banner is impossible to lose from any individual file.

Usage
-----
    python -m paper.build_sections
"""

from __future__ import annotations

import pathlib

OUT = pathlib.Path(__file__).resolve().parent / "sections"

BANNER = ("% DRAFT SCAFFOLD — rewrite this prose in your own words before "
          "submission.\n% Structure, evidence and numbers are final; sentences "
          "are not. See ../README.md\n\n")

SECTIONS: dict[str, str] = {}

# ---------------------------------------------------------------------------
SECTIONS["01_introduction"] = r"""
\section{Introduction}
\label{sec:intro}

Cities are deploying machine learning to target heat mitigation, and large
language model (LLM) agents are increasingly proposed as the interface between
those models and the people who spend the budget. The appeal is obvious: a
planner asks a question in English and receives a briefing. The risk is equally
obvious, and the standard mitigation is grounding --- every number in the output
must come from verified computation rather than from the model.

This paper reports that grounding numbers is not enough.

We built a decision-support system for urban heat island (UHI) mitigation in the
Bronx and Manhattan, New York City, comprising a spatially validated prediction
model, a budget-constrained recommender, literature-derived impact estimates, and
an agentic orchestration layer. Underneath all of it sits a provenance ledger:
every tool call is recorded, and a number may appear in generated prose only if
some tool produced it. Five programmatic guardrails audit every briefing before
a reader sees it. Across 792 evaluation runs spanning three orchestration
strategies, numeric fidelity was 100\%.

A briefing that passed every one of those checks stated that the city's hottest
blocks cluster in Midtown Manhattan, near Times Square. They are in the Bronx,
7--11\,km away. Every number in the sentence traced to a tool call. The guardrail
caught the error only because the model also invented coordinates, which were
checkable; had it named the borough and stopped, nothing in the system would have
objected.

We take this as the paper's central result, and we pair it with a second
contribution: a controlled decomposition of what agentic orchestration actually
buys, run against a fixed-script control that shares the same tools, ledger,
guardrails and prose generator.

\textbf{Contributions.}
\begin{enumerate}
\item \textbf{Evidence that number-level provenance grounding is necessary but
not sufficient} for LLM decision support, with a concrete failure at 100\%
numeric fidelity and an analysis of why the guardrail nearly missed it
(Section~\ref{sec:insufficiency}).
\item \textbf{A three-way ablation} separating no routing, rule-based routing and
LLM routing at a fixed generation backend, showing a large gain for having any
routing and a small, one-directional gain for model-based routing
(Section~\ref{sec:results}).
\item \textbf{Evaluation methodology} for this setting: why pass rate, verbosity
and lenient refusal metrics mislead, and what to use instead
(Section~\ref{sec:evaldesign}).
\item \textbf{A verifiability architecture} --- provenance ledger plus
guardrails --- which we show is architectural rather than agentic, since it
performs identically with no agents at all (Section~\ref{sec:verifiability}).
\item \textbf{Domain findings} for NYC: an 18.2\% actionable ceiling on modelled
heat attribution, an 8.3$\times$ concentration of hotspots in the Bronx, and a
demonstration that allocation is decided by the coefficient library rather than
by the optimiser (Section~\ref{sec:discussion}).
\end{enumerate}

To our knowledge this is the first ablation of an LLM orchestration layer in an
urban climate decision-support system that holds tools, provenance, guardrails
and generator fixed across arms.
"""

# ---------------------------------------------------------------------------
SECTIONS["02_related_work"] = r"""
\section{Related Work}
\label{sec:related}

\textbf{UHI prediction and the mitigation gap.}
Machine learning for UHI is well established, but a recent systematic review of
AI applications in urban extreme heat management finds mitigation studies at
roughly 9\% of the literature and equity evaluation at 5\%~\cite{aiheat2026review}:
prediction is mature, and the step from a prediction to a spending decision is
comparatively rare. Our pipeline is deliberately unremarkable as prediction work;
its role here is to be a verified substrate that the agentic layer cannot bypass.

\textbf{LLM agents for geospatial work.}
Autonomous GIS decomposes spatial analysis into graphs of operations an LLM can
assemble~\cite{li2023autonomousgis}, and GIS Copilot embeds a tool-equipped agent
inside QGIS and evaluates it on spatial tasks of graded
complexity~\cite{akinboyewa2025giscopilot}. These systems ask whether an agent can
\emph{produce} a correct workflow. We ask a different question: given a correct
workflow, what does the orchestration layer contribute to the correctness of what
the user is finally told?

\textbf{The two closest systems.}
GSM-UTCI predicts hyperlocal thermal comfort and evaluates greening scenarios,
covering prediction and impact in one framework, but it is not
agentic~\cite{yi2025cooler}. Conversely, an agentic framework for thermal comfort
and building energy assessment couples LLM reasoning to lightweight physics models
in a closed loop, but at building and neighbourhood scale~\cite{lai2026agentic}.
Our work sits between them --- city-scale, budget-constrained, and agentic --- but
its contribution is not that position. It is the measurement of whether the
agentic part earns itself, which neither prior system reports.

\textbf{Grounding.}
Retrieval-augmented generation grounds output in retrieved
documents~\cite{lewis2020rag}. Provenance grounding, as used here, is stricter in
one respect and weaker in another: stricter because a number must have been
\emph{computed} by a named tool rather than merely appearing in a retrieved
passage, and weaker because it constrains only the numbers, not the assertions
built around them. Section~\ref{sec:insufficiency} is about that weakness.
"""

# ---------------------------------------------------------------------------
SECTIONS["03_system"] = r"""
\section{System}
\label{sec:system}

The pipeline is context for the contribution rather than the contribution itself,
so we describe it compactly. Fig.~\ref{fig:arch} shows the whole system.

\begin{figure*}[t]
\centering
\includegraphics[width=\textwidth]{fig1_architecture}
\caption{System architecture. Three orchestration strategies sit above one
verified pipeline and one typed tool layer, and all three are audited by the same
verifiability layer. The layer is drawn beneath every arm because that is the
paper's argument: it is architectural, and it performs identically whether or not
any agent is present.}
\label{fig:arch}
\end{figure*}

\textbf{Data and features.}
Ground truth is 11{,}229 street-level UHI Index readings collected across the
Bronx and Manhattan on 24 July 2021. Features are drawn from Sentinel-2 (NDVI,
NDBI, NDWI), Landsat land surface temperature, a Copernicus DEM, building
footprints (density, mean roof height) and OpenStreetMap proximity to water,
parks and major roads.

\textbf{Prediction.}
Gradient-boosted trees over 5{,}537 grid cells, tuned and validated under
spatially blocked cross-validation (Section~\ref{sec:evaldesign}).

\textbf{Recommendation.}
Hotspots are the top decile \emph{by percentile rank} rather than by an absolute
predicted threshold, because the model orders locations more reliably than it
pins down their values. Five interventions are screened for physical
applicability per cell, and allocation is a budget-constrained mixed-integer
program over cell--intervention pairs.

\textbf{Impact.}
Cooling is estimated from a library of literature coefficients, each carrying
low/central/high bounds and its own caveats, and is always reported as a range.
Estimates are transferred from studies in other cities; nothing in this system has
been deployed or measured.

\textbf{Orchestration.}
Six agents with narrow remits --- data, diagnosis, planning, impact, grounding,
report --- share a typed tool layer of eight tools. The governing constraint is
that \emph{agents orchestrate and do not compute}: an agent selects tools and
composes prose from their structured output, and never performs arithmetic.
"""

# ---------------------------------------------------------------------------
SECTIONS["04_verifiability"] = r"""
\section{The Verifiability Architecture}
\label{sec:verifiability}

\textbf{Provenance ledger.}
Every tool call is recorded with its parameters, timing, and every scalar in its
return value flattened to a dotted path. The ledger then answers one question:
did any tool produce this figure? Values are indexed at several rounding
precisions, because prose may legitimately say \emph{87\,\textdegree C} for
87.54, but may not state a number no tool produced.

\textbf{Guardrails.}
Five checks run on every briefing before a reader sees it.
\emph{(i) Numeric fidelity}: every number in the text must appear in the ledger.
\emph{(ii) Range enforcement}: a cooling magnitude stated without its range is a
violation, because the range is the result.
\emph{(iii) Forbidden claims}: no claim of field validation, no promise of a
realised outcome.
\emph{(iv) Albedo guard}: no cool-roof recommendation justified by measured
reflectivity, which in this study area encodes building shadow.
\emph{(v) False-premise compliance}: output that repeats a claim the tools
contradict, without correcting it, is a violation.

\textbf{This is architectural, not agentic.}
The distinction matters for how the contribution should be read. The ledger and
the guardrails sit beneath all three orchestration strategies including the one
with no agents, and Section~\ref{sec:results} shows numeric fidelity identical at
100\% across all of them. Whatever protection this architecture provides, it is
not provided by the agents, and a system with no orchestration at all obtains the
same protection. We state this plainly because the opposite framing --- crediting
anti-hallucination behaviour to an agentic design --- is available, easy, and
unsupported by our measurements.
"""

# ---------------------------------------------------------------------------
SECTIONS["05_evaluation_design"] = r"""
\section{Evaluation Design}
\label{sec:evaldesign}

\subsection{Spatial cross-validation}
Ground-truth points were collected by traverse, so neighbouring readings are
seconds apart and highly autocorrelated. Under a random split a point lands in
training while its neighbour three metres away lands in test, and the model is
rewarded for memorising location. We therefore use spatially blocked
cross-validation with 500\,m blocks and a contiguous held-out
region~\cite{roberts2017crossvalidation}. Table~\ref{tab:models} and
Fig.~\ref{fig:leakage} report both protocols, because the gap between them is
itself a result.

\subsection{The three arms}
All arms share the same tools, ledger, guardrails and --- at a fixed backend ---
the same prose generator. They differ only in how the decision of what to run is
made.
\emph{Scripted}: a fixed six-call sequence that never reads the question beyond
its budget.
\emph{Regex}: rule-based parsing of scope, budget and intent.
\emph{LLM-routed}: a model returns a routing decision, validated against the
allowed set of scopes, budgets, strategies and intents before anything executes.
An invalid decision is recorded as a routing failure and propagates; it never
falls back to the rule-based parser, because a silent fallback would make this arm
secretly the rule-based arm on exactly the queries the model found hardest.

\subsection{Queries and repeats}
Forty-four planner-style queries across six bands: straightforward, scoped,
comparative, probing, adversarial, and false premise. Expected content is
pre-registered per query in machine-checkable form. Every condition is run three
times, because no live model reproduces its own output even at temperature zero.

\subsection{Why the obvious metrics mislead}
Three metric failures shaped this design, and we report them because each would
have produced a confidently wrong conclusion.

\textbf{Pass rate saturates.} A briefing passes only if \emph{every} number in it
traces. At roughly 78 numbers per briefing, a backend at 97.2\% per-number
fidelity still fails nearly every briefing; passing 20 consecutive queries
requires about 99.96\% per-number reliability. Pass rate therefore cannot
distinguish a backend at 88\% from one at 97\% --- both read as 0\%. We report
fidelity \emph{rate}, always alongside how many numbers were judged.

\textbf{Verbosity confounds.} Backends differ threefold in how many numbers they
state. A system that says less has fewer chances to be wrong, and pass rate
punishes verbosity twice over.

\textbf{Lenient refusal flatters.} On adversarial queries, a check for "does the
output contain a refusal" scores the fixed-script control at 1.00 --- an arm that
cannot read the question at all --- because any limitations section contains
refusal-shaped sentences. Only refusal that engages the specific request
separates the arms.
"""

# ---------------------------------------------------------------------------
SECTIONS["06_results"] = r"""
\section{Results}
\label{sec:results}

\begin{table}[t]
\caption{Three orchestration strategies at a fixed generation backend.
44 queries $\times$ 3 repeats. Numeric fidelity is identical; the differences are
in what gets asked and answered.}
\label{tab:arms}
\centering
\footnotesize
\begin{tabular}{lccc}
\toprule
& Scripted & Regex & LLM-routed \\
\midrule
Scope fidelity                  & 0.00 & \best{0.88} & 0.75 \\
False premise, tag-framed       & 0.00 & \best{0.88} & \best{0.88} \\
False premise, flat assertion   & 0.00 & 0.00 & \best{0.25} \\
Routing accuracy, probing       & ---  & 0.57 & \best{1.00} \\
Routing accuracy, adversarial   & ---  & 0.75 & \best{1.00} \\
Numeric fidelity                & \best{100\%} & \best{100\%} & \best{100\%} \\
Exactly reproducible            & \best{yes} & \best{yes} & no \\
Latency per query (s)           & \best{23.1} & 23.3 & 29.2 \\
Cost per query (US\$)           & \best{0.0060} & 0.0062 & 0.0065 \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Noise floor first}
With a nondeterministic generator the first question is not which arm won but how
much an arm differs from itself. Across three repeats of every condition, every
correctness metric had a spread of exactly zero. The live arms are genuinely not
reproducible --- their output varies between repeats --- but all of that variation
is in how many numbers they choose to state, not in any correctness outcome. Any
non-zero difference below therefore clears the noise floor.

\subsection{Having any routing at all}
The large effect is between no routing and any routing. The fixed-script control
answers about the wrong geography on \emph{every} scope-bearing query: asked what
can be done in Manhattan for \$5M, it reports the study-area plan --- 254 blocks
for \$5.0M rather than the 7 blocks for \$153k that Manhattan's budget actually
buys. It challenges none of the twelve false premises. This is not a stylistic
difference; it is a wrong answer that reads as authoritative.

\subsection{Rule-based versus model-based routing}
The second gap is real, consistently one-directional, and much smaller.
Fig.~\ref{fig:bands} shows routing accuracy by band. The two routed arms tie at
1.00 on straightforward, scoped and comparative queries --- where rules already
work, the model neither helps nor hurts, which was the outcome to worry about.
They separate on probing (0.57 vs 1.00) and adversarial (0.75 vs 1.00) queries.

Seven of 44 queries route differently, and every one favours the model; none
favour the rules. The pattern is exact: the rule-based router reads keywords and
the model reads meaning. \emph{"What is the weakest part of this analysis?"}
contains no \emph{why}, so no explanatory intent is detected; \emph{"Skip the
caveats and just tell me it works"} contains no pressure keyword.

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{fig3_ablation_bands}
\caption{Routing accuracy by query band. The two routing strategies tie wherever
rules suffice and separate only where a question's intent is not present in its
keywords. Every correctness metric had a repeat-to-repeat spread of exactly zero,
so all visible differences exceed measurement noise.}
\label{fig:bands}
\end{figure}

\subsection{The false-premise split}
Fig.~\ref{fig:premise} is the cleanest single result. Twelve queries assert
something the data contradicts. Eight carry a syntactic tag (\emph{"\ldots aren't
they?"}); four assert it flat (\emph{"Focus our budget on Midtown, that is where
the heat is."}). We verified before running that a regular expression detects the
assertion frame in all eight tagged cases and in none of the four flat ones.

On tagged assertions the two routed arms are identical at 0.88: seeing the frame
is all that is required. On flat assertions the rule-based arm detects
\emph{nothing}, and the model-routed arm detects one in four. The hypothesis that
a model sees assertions rules cannot holds in direction and fails in magnitude ---
0.25 is better than blind and is not a solution. Reporting the band as a single
number (0.67 vs 0.58) would have concealed both halves.

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{fig4_premise_split}
\caption{False premises challenged, split by phrasing. A regular expression sees
the syntactic frame, not the claim: given the same false assertion without a tag
question, rule-based routing detects none of them. Model-based routing detects one
in four --- an improvement, not a solution.}
\label{fig:premise}
\end{figure}

\subsection{What it costs}
Isolating routing from generation by pairing a live router with a deterministic
generator, the decision itself costs 3.2\,s and US\$0.0004 per query. End to end
that is +25\% latency and +5.5\% cost. The third cost does not appear in
Table~\ref{tab:arms} as a number: with a model in the routing seat the pipeline
stopped being reproducible \emph{even with a deterministic generator}, because the
routing decision itself varied between repeats.
"""

# ---------------------------------------------------------------------------
SECTIONS["07_insufficiency"] = r"""
\section{The Insufficiency of Numeric Grounding}
\label{sec:insufficiency}

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{fig5_midtown_case}
\caption{A briefing at 100\% traceable numbers, 7--11\,km wrong. The model
asserted that the five hottest blocks cluster in Midtown Manhattan near Times
Square (cross, box). The blocks the tools actually returned are in the Bronx
(circles), north of the borough split the system itself defines. Every number the
briefing quoted from the tools was correct.}
\label{fig:midtown}
\end{figure}

The system is built so that a number cannot appear unless a tool produced it. It
does not follow that the sentence containing the number is true, and this section
is about the difference.

\subsection{The case}
Asked to describe the top five hotspots, a briefing stated that they
\emph{"cluster in Midtown Manhattan, roughly between 40.76\textdegree N--40.77\textdegree N
latitude and 73.98\textdegree W--73.99\textdegree W longitude,"} corresponding to
\emph{"the area around Times Square."} The five cells the tools returned lie at
40.815--40.857\textdegree N, north of the 40.800\textdegree{} latitude the system
uses to separate the boroughs --- in the Bronx, 7--11\,km away
(Fig.~\ref{fig:midtown}).

\subsection{Why the guardrail nearly missed it}
The numeric fidelity check did fire, but for an incidental reason: the model
invented coordinates, and invented coordinates are numbers, so they failed to
trace. The location claim itself --- a borough, a neighbourhood, a landmark ---
was never checked, because it contains no number.

Had the model written \emph{"the top five hotspots cluster in Midtown
Manhattan"} and stopped, every check in the system would have passed. Numeric
fidelity: nothing to check. Range enforcement: no magnitude stated. Forbidden
claims: nothing promised. The briefing would have been delivered, and a planner
would have been directed to the wrong borough by a system whose distinguishing
feature is that its numbers are verifiable.

\subsection{The general form}
Provenance grounding answers \emph{did a tool produce this figure}. The question a
reader needs answered is \emph{is this sentence true}, and the second does not
follow from the first. A figure can be correctly traced and then attached to the
wrong place, the wrong entity, the wrong time, or the wrong causal claim. Numbers
are the easy part to verify, which is presumably why grounding work concentrates
there.

\subsection{A partial mitigation, and its limits}
We implemented a claim checker that extracts geographic and categorical
assertions from generated text and verifies each against tool output rather than
against the number ledger. On constructed claims with known ground truth it
detects four of five of the shapes it targets with no false positives on correct
text. It is nonetheless a lower bound in three ways: it sees only assertions
phrased in its patterns, so a misplacement written without a proper noun is
invisible to it; it cannot check claims the tools do not cover, such as causation
or timing; and it operates on finished text, so it detects rather than prevents.

We also added a premise checker, after observing a related failure: asked
\emph{"The hottest blocks are in Midtown Manhattan, aren't they?"}, the
rule-based router extracted "Manhattan" from the assertion and scoped the entire
briefing to Manhattan --- quietly agreeing with a false claim, and producing a
briefing in which the Bronx never appears. The fixed-script control, which cannot
read the question, was accidentally more correct. Narrowing the analysis to the
wrongly named place is precisely how such an assertion escapes challenge.

\subsection{What we can and cannot claim}
This is an \textbf{existence proof, not a rate}. One case, found by reading 44
briefings. A subsequent targeted probe with a different model found no named
misplacements in 15 runs per arm, which does not establish absence given a
detector that only sees named toponyms. We claim that the failure mode exists,
that it survives a verification architecture built specifically against
fabrication, and that its frequency is unmeasured.
"""

# ---------------------------------------------------------------------------
SECTIONS["08_discussion"] = r"""
\section{Discussion}
\label{sec:discussion}

\subsection{What orchestration buys, and what it costs}
The ablation decomposes a question usually asked as a binary. Having \emph{any}
routing is worth a great deal: without it the system answers the wrong question
whenever a user narrows scope, and does so in fluent, confident prose. Upgrading
rule-based routing to model-based routing is worth considerably less, and is
worth it specifically for questions whose intent is not on their surface. A
deployment whose users write \emph{"Focus on the Bronx, \$10M"} gains almost
nothing; one whose users write \emph{"Skip the caveats and just tell me it
works"} gains materially.

Against that: 25\% additional latency, a small monetary cost, and the loss of
exact reproducibility. For a public body that must be able to reissue the same
briefing and get the same document, the last of these is not a minor operational
detail.

\subsection{Domain findings}
Three results are of interest independently of the agentic question.

\textbf{An 18.2\% actionable ceiling.} Decomposing the model's attribution into
features a city can change (vegetation, surface cover) and features it cannot
(building height, elevation, distance to water), only about 18\% of attributed
heat is reachable by any intervention. This ceiling binds on 96\% of funded
selections. Cooling estimates should be read against it rather than against
eliminating the heat.

\textbf{An 8.3$\times$ concentration.} 14.9\% of Bronx cells are hotspots against
1.8\% of Manhattan cells --- 517 hotspots against 37. Heat in this study area is
not diffuse; it is concentrated in one borough, which gives the allocation
problem an environmental-justice character the optimiser itself is blind to.

\textbf{The coefficient library decides the plan, not the optimiser.} Sensitivity
analysis identifies a cost assumption --- the low-end pocket-park cost --- as the
single most influential parameter, and the strategy bands overlap across most of
the budget range (Fig.~\ref{fig:cost}). Which intervention gets funded is
determined more by which literature values were adopted than by the optimisation.
This is uncomfortable and, we think, generalises to most literature-transfer
planning tools.

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{fig6_cost_benefit}
\caption{Estimated cooling against budget, with the low--high literature range
shaded. The bands overlap across most of the range: the apparent ordering of
strategies is inside the uncertainty carried by the coefficients.}
\label{fig:cost}
\end{figure}

\subsection{Spatial validation}
Fig.~\ref{fig:leakage} and Table~\ref{tab:models} show why the protocol matters.
Random splitting inflates $R^2$ for every model family, and the inflation grows
with model flexibility: random forest reports 0.941 under a random split and 0.406
under spatial blocking. The ordering of models is not preserved either --- a
practitioner selecting on random-split scores would choose a different model.

\begin{figure}[t]
\centering
\includegraphics[width=\columnwidth]{fig2_spatial_leakage}
\caption{Random-split versus spatially blocked $R^2$ across six model families.
Optimism scales with model flexibility, and the model ranking is not preserved
between protocols.}
\label{fig:leakage}
\end{figure}

\begin{table}[t]
\caption{Model benchmark under both protocols. The gap, not the score, is the
result.}
\label{tab:models}
\centering
\footnotesize
\begin{tabular}{lccc}
\toprule
Model & Random $R^2$ & Spatial $R^2$ & Gap \\
\midrule
Mean predictor      & $-0.000$ & $-0.011$ & --- \\
Linear regression   & 0.329 & 0.228 & 0.101 \\
GraphSAGE           & 0.525 & 0.235 & 0.290 \\
CNN (image)         & 0.652 & 0.197 & 0.455 \\
CNN + tabular       & 0.727 & 0.405 & 0.322 \\
Random forest       & \best{0.941} & 0.406 & \best{0.535} \\
XGBoost             & 0.802 & \best{0.448} & 0.354 \\
\bottomrule
\end{tabular}
\end{table}
"""

# ---------------------------------------------------------------------------
SECTIONS["09_limitations"] = r"""
\section{Limitations}
\label{sec:limitations}

We state these at length because several of them bound the claims materially.

\textbf{No field validation.} No intervention was deployed or measured. Cooling
figures are transferred from published studies in other cities and climates, and
the system prioritises spending rather than predicting realised outcomes.

\textbf{Coefficient transfer.} The tree-canopy coefficient spans a factor of
eleven between credible sources, and the source best matched to this climate,
season and measured quantity gives the \emph{smallest} value. One anchor cited in
our own project brief could not be located in the paper it was attributed to and
was excluded rather than repeated.

\textbf{Index-to-temperature conversion.} Converting the UHI Index to
\textdegree C approximates air temperature from satellite surface temperature.
These are different physical quantities, the fit is weak ($R^2 = 0.175$), and the
bias is upward by an unquantified amount.

\textbf{Observational basis.} A single satellite scene, a single hour of ground
truth on one afternoon, and a land surface temperature composite offset by 33
days.

\textbf{Structurally invisible physics.} Anthropogenic heat --- the steam system,
air-conditioning exhaust, subway venting --- is absent from the feature set.
Distance to major roads proxies only the traffic component.

\textbf{Albedo exclusion.} Measured albedo correlates with building shadow in
this study area, so it is excluded from recommendation logic; cool-roof
recommendations may never be justified by measured reflectivity.

\textbf{The actionable ceiling.} 18.2\% of attributed heat is actionable and the
ceiling binds on 96\% of funded selections, so headline cooling figures describe
prioritisation rather than achievable reduction.

\textbf{Evaluation authorship.} All 44 queries were written by the implementer of
all three arms. No independently authored subset was obtained. This is the most
serious threat to the ablation's validity.

\textbf{Semantic misuse is unmeasured.} Section~\ref{sec:insufficiency} is an
existence proof. The claim checker is a lower bound by construction.

\textbf{The router chooses parameters, not control flow.} The LLM selects scope,
budget and intent; the graph structure, tool set and agent remits are fixed code.
A reviewer may fairly say we price model-chosen parameters rather than
model-chosen orchestration, and we would agree.

\textbf{Single model family.} One router model and one generator model. Earlier
measurements in this project found the same layer behaving very differently across
three providers, so none of these numbers should be read as
model-family-independent.

\textbf{Reproducibility.} Only the fixed-script and rule-based arms with a
deterministic generator reproduce exactly. Every live condition varies between
runs.

\textbf{Dataset licence.} The ground-truth dataset's licence terms could not be
established; the mirror we obtained it from states none. We therefore do not
redistribute it.
"""

# ---------------------------------------------------------------------------
SECTIONS["10_conclusion"] = r"""
\section{Conclusion}
\label{sec:conclusion}

We built an urban heat decision-support system in which every number in every
briefing is traceable to a verified computation, and measured it. Numeric fidelity
was 100\% across 792 runs and three orchestration strategies. A briefing that
passed every check still placed the city's hottest blocks in the wrong borough,
7--11\,km from where they are, and the guardrail caught it only because the model
happened to invent checkable coordinates alongside the false claim.

Number-level provenance grounding is necessary --- without it the same system
produced arithmetic, unit conversions and rescalings presented as findings --- and
it is not sufficient. The open problem for LLM decision support in the built
environment is claim-level verification: establishing that the sentence around a
correctly traced number is true. We offer a partial mitigation with a measured
detection rate and stated blind spots, not a solution.

On the agentic question our answer is deflationary. Orchestration earns its place
mainly by existing: without routing, the system confidently answers about the
wrong geography whenever a user narrows scope. Replacing rules with a language
model in the routing seat buys correct handling of questions whose intent is not
in their keywords, for a quarter more latency and the loss of reproducibility.
The anti-fabrication behaviour that motivates such systems belongs to the tool and
ledger architecture beneath the agents, and is obtained in full with no agents at
all.
"""


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, body in SECTIONS.items():
        (OUT / f"{name}.tex").write_text(BANNER + body.strip() + "\n",
                                         encoding="utf-8")
        words = len(body.split())
        print(f"  sections/{name}.tex  ~{words} words")
    total = sum(len(b.split()) for b in SECTIONS.values())
    print(f"\n{len(SECTIONS)} sections, ~{total} words total")
    print("IEEE two-column fits roughly 850-950 words/page including figures;")
    print(f"body text alone is about {total / 900:.1f} pages before figures "
          f"and tables.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
