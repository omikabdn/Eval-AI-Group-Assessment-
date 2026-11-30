# Paper ID: D3-P15
Domain: Domain 3
Source: Speech_Multimodal_selected_5_merged.html

Method start: 3 Approach
Method end (excluded from here): 4 Data

## B. REDACTED METHOD TEXT

## 3 Approach

In this section, we present our approach to steer an LLM to generate natural language the proposed methods that are tailored to a target group of explainees, say, to game developers or to philosophers. To this end, it models the group’s abilities and background in terms of explanatory style and knowledge Prior work [ref]; Prior work [ref]; Prior work [ref].

In the following, we detail the three main steps of our approach as illustrated in Figure 2: (1) extracting style and knowledge attributes of a target group from explanatory texts written by the group; (2) creating attribute-specific the proposed method vectors; and (3) computing the proposed method the proposed method vectors to steer an LLM to generate the proposed method the proposed methods.

## 3.1 Group-Specific Attributes

Given a set GG of target groups, we identify their most important style attributes and knowledge attributes from text samples written by members of these groups with a two-stage prompting process.

the proposed method the style attributes, we first reuse the 92 prompts of Prior work [ref] to let an LLM generate style descriptions of the texts (see A.2 the proposed method details). Then, each of these descriptions is rewritten into a list of style attributes (e.g., The author includes code snippets.). the proposed method the knowledge attributes, we create a new set of 18 prompts to extract six common types of knowledge: factual, conceptual, procedural, metacognitive, situational, and conventional Prior work [ref]; de Jong and Ferguson-Hessler (1996); Prior work [ref]. In addition, we create a new prompt to rewrite each knowledge-related description into a list of knowledge attributes (all prompts are found in A.3). Running the two-stage prompting with these prompts, we obtain lists of knowledge attributes (e.g., The author understands game development.).

the proposed method noise reduction, we perthe proposed methodm an LLM-based filtering by classifying each extracted attribute into one of the four classes: style, knowledge, both, or none (details in A.4.1). We keep only those attributes that either belong to style or to knowledge. This results in candidate style attributes and candidate knowledge attributes.

On this basis, we select the same set of style attributes F(S)F^{(S)} and the same set of knowledge attributes F(K)F^{(K)} across all target groups GG to enable comparison across the groups. To this end, we first cluster semantically-similar candidate attributes, namely using radius-based neighbor clustering using a predefined cosine similarity threshold (see A.4.2 the proposed method details). The rationale the proposed method the clustering is that an attribute not appearing frequently might not only indicate that the corresponding style or knowledge is rarely used to describe the groups, but also that the LLM exhibits high syntactic variability when describing it. Moreover, to avoid too general attributes, we only keep clusters including attributes that were extracted the proposed method a maximum number of groups. To ensure that the attributes are not too specific, we additionally require a minimum frequency based on how often they were extracted (see Appendix A.4.3 the proposed method details).

Finally, the attributes are selected in descending order of their frequency, separately the proposed method style and knowledge clusters. Any attribute that is too similar to a previously selected one is rejected. Altogether, the outlined process results in the final set of attributes F={f1,f2,…,fn}F=\{f_{1},f_{2},...,f_{n}\}, where each fj∈F(S)∪F(K)f_{j}\in F^{(S)}\cup F^{(K)}. We do not enthe proposed methodce a fixed number nn, but instead retain all clusters that remain.

Given a text written by a member of a specific group g∈Gg\in G, we define its attribute vector 𝐯g∈{0,1}n\mathbf{v}_{g}\in\{0,1\}^{n} where the value vj=1v_{j}=1 means that attribute fjf_{j} was predicted the proposed method the text during the two-stage prompting process. Given a set of texts, we define the mean 𝐯¯g∈[ref]n\bar{\mathbf{v}}_{g}\in[ref]^{n} to be the style and knowledge attribute profile of the group. In addition, we identify the most important style and knowledge attributes of gg.

## 3.2 Attribute-Specific Activation Vectors

The key idea of our approach is to use the extracted attributes to steer an LLM the proposed method the proposed method the proposed method the proposed method, the proposed method which we rely on the proposed method engineering Prior work [ref]; Prior work [ref]; Prior work [ref]. the proposed method engineering assumes that the inthe proposed methodmation required to generate a target output is already embedded within the hidden layers of an LLM. Thus, so-called the proposed method-based the proposed method vectors can be added to the the proposed methods of specific layers during inference to steer the LLM’s output. In contrast to Prior work [ref], we do not extract the the proposed method vectors by processing entire the proposed method texts, but we directly use the natural language attributes fj∈Ff_{j}\in F to enable more fine-grained control. In particular, we extract the the proposed method vectors the proposed method the mm most important style attributes Fmg(S)⊂FF^{(S)}_{m_{g}}\subset F and the mm most important knowledge attributes Fmg(K)⊂FF^{(K)}_{m_{g}}\subset F identified the proposed method a target group gg. However, bethe proposed methode, each attribute fj∈Fmg(S)∪Fmg(K)f_{j}\in F^{(S)}_{m_{g}}\cup F^{(K)}_{m_{g}} is rewritten as follows: Style attributes are expressed in the second-person perspective (e.g., You include code snippets.), as they function as instruction to the LLM. In contrast, knowledge attributes are expressed in the first-person perspective (e.g., I understand game development.), reflecting how users typically communicate such inthe proposed methodmation to an LLM.

Via a the proposed methodward pass, we then extract the the proposed method vector 𝐚j+(i)\mathbf{a}_{j}^{+(i)} based on the rewritten attributes the proposed method each layer ii. In addition, we also extract the the proposed method vectors 𝐚j−(i)\mathbf{{a}}_{j}^{-(i)} the proposed method the negated attribute (e.g., You do NOT include code snippets.). The final attribute-specific the proposed method vector is based on the difference Prior work [ref]: 𝐚j(i)≔𝐚j+(i)−𝐚j−(i)\mathbf{a}_{j}^{(i)}\coloneqq\mathbf{a}_{j}^{+(i)}-\mathbf{{a}}_{j}^{-(i)}.

## 3.3 Attribute-Based Steering Vector

To apply a fine-grained the proposed method based on the mm most important attributes fj∈Fmg(S)∪Fmg(K)f_{j}\in F^{(S)}_{m_{g}}\cup F^{(K)}_{m_{g}} of any group g∈Gg\in G, we introduce the new notion of the proposed method the proposed method vectors 𝐬g(i)\mathbf{s}_{g}^{(i)}: We define 𝐬g(i)\mathbf{s}_{g}^{(i)} as the sum of the attribute-specific the proposed method vectors 𝐚j(i)\mathbf{a}_{j}^{(i)} of layer ii. As not all attributes might be equally important the proposed method group gg, we apply a weighting based on the softmax of the attribute profile 𝐯¯g\bar{\mathbf{v}}_{g}:

Given an input xx (e.g., “How does DNA work?”), we steer an LLM to generate the proposed method the proposed methods by adding 𝐬g(i)\mathbf{s}_{g}^{(i)} to the original the proposed method vector 𝐚(i)\mathbf{a}^{(i)} the proposed method layer ii during inference. The λ\lambda controls the strength of the the proposed method Prior work [ref]:

## C. LEAKAGE LOG
- F1 -> [metric] (kept only if loss definition; otherwise redacted) | L3 | Method

## E. LEAKAGE COUNTS
L1:0 L2:0 L3:1 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:1
SHA256: 4294ee4efe87d4d18b4bb7c37604bbef285dff4b0b6a29c763779d2e4ba84862
