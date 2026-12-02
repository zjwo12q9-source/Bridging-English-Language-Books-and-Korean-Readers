# Operational annotation criteria

This document summarizes selected work-level annotation criteria described in the conference submission and the five features used in the human–LLM comparison. It contains assessment definitions and scale anchors rather than complete annotation protocols.

## First annotation protocol: selected scale anchors

The first protocol assesses book characteristics, proper-name burden, and formal and cultural demands through categorical labels and five-point scales. Judgments concern the specific textual feature rather than literary quality or overall reading difficulty. Confidence and concise evidence descriptions accompany the qualitative assessments.

The following selected anchors (1, 3, and 5) correspond to Table 2 of the conference submission.

| Feature | 1 — Low | 3 — Moderate | 5 — High |
|---|---|---|---|
| Narrative structure difficulty | Linear chronology, stable perspective, and simple plot organization requiring little active reconstruction. | Temporal shifts, perspective changes, framing, parallel plots, or other structural complexities requiring occasional active reconstruction. | Highly nonlinear, fragmented, multi-perspectival, nested, unreliable, or experimental narrative structures requiring substantial reconstruction. |
| Cultural distance | Cultural practices, relationships, and social assumptions are familiar or sufficiently explained, requiring little additional cultural interpretation. | Recurring unfamiliar institutions, customs, relationships, or social assumptions require additional cultural interpretation, although the central story remains accessible. | The text repeatedly presupposes extensive knowledge of culturally specific institutions, values, conventions, or relationship norms, requiring substantial cultural explanation. |

## Second annotation protocol: four centrality scales and tone

The following English-language summary specifies the five features used in the human–LLM comparison. The assessment unit is the declared excerpt or text unit; excerpt-level judgments do not establish characteristics of an entire work. The four centrality scores are independent operational judgments, not complementary percentages or claims of statistical independence. In a non-narrative text, all four centrality scores may be low.

### Four centrality scales (1–5)

| Score | Operational anchor |
|---|---|
| 1 | Absent or trace-level; no sustained structural role in the assessed material. |
| 2 | Limited, intermittent or secondary role. |
| 3 | Substantial and recurring, but not a major organizing principle or presentation mode. |
| 4 | Major focus or mode across a substantial portion. |
| 5 | Sustained, characteristic organizing role across the assessed material. |

- **Event/action:** Presented external actions, interactions and changes in circumstances, including involuntary events and represented consequences. Pace, violence and action-verb frequency are not sufficient evidence. General instructions are not automatically events.
- **Psychological interiority:** Sustained representation of a particular subject's mental experience, emotion, perception, memories, motives, conflicts, reasoning or self-interpretation. First-person language, generic philosophical argument and unsupported psychological inference are insufficient.
- **Dialogue:** Presented exchanges among distinguishable participants with a response relationship, including direct/indirect speech and explicit written exchanges. Quotation marks, solitary monologues, rhetorical questions and reports of speech without represented content do not automatically qualify.
- **Narration/description:** Narratorial or explanatory presentation of concrete events, states, settings, objects, people or experiences. Abstract argument, definition and normative prescription do not automatically qualify simply because they are not dialogue. Actual represented scenes and states are distinguished from generalized prescriptions.

The selected narration/description anchors reported in Table 2 are:

| Score | Narration/description |
|---|---|
| 1 | Concrete narration and description are absent or present only at a trace level, with no sustained role in the text. |
| 3 | Concrete narration and description recur throughout substantial portions of the text but do not constitute a major organizing principle or mode of presentation. |
| 5 | Concrete narration and description play a sustained and characteristic role in organizing the text as a whole. |

### Tone (1–5)

Tone refers to the dominant affective direction of textual presentation rather than the moral value of events, the author's psychology, or anticipated reader reactions. Relevant features include linguistic framing, imagery, distance, contrast, irony and the relationship between voices.

| Score | Operational anchor |
|---|---|
| 1 | Very dark: sustained and strongly dominant negative affective construction. |
| 2 | Somewhat dark: clear negative dominance with less intensity or persistence. |
| 3 | Neutral (weak positive and negative marking) or mixed without clear dominance; the two are distinguished. |
| 4 | Somewhat bright: clear positive dominance with less intensity or persistence. |
| 5 | Very bright: sustained and strongly dominant positive affective construction. |

### Evidence and uncertainty

Each numerical judgment calls for two supporting quotations, a rationale explaining the selected score relative to adjacent levels, confidence and a review flag. Evidence may support more than one dimension if the function is separately explained. Insufficient review is distinct from absence; a judgment that cannot be justified is recorded as missing with a review flag and explanation. Human checking of source location and surrounding context is distinct from inter-annotator agreement.

The human–LLM comparison uses the same texts, five-point scales and evidence requirements in both annotation conditions. The protocol-guided condition additionally provides detailed definitions, graded criteria and decision rules.
