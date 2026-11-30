# Paper ID: D3-P14
Domain: Domain 3
Source: Speech_Multimodal_selected_5_merged.html

Method start: Inspire: An Internalize-Then-Improve Approach for Example-Driven Mathematical Reasoning
Method end (excluded from here): 3.1 Rubric-based Preference Data Construction

## B. REDACTED METHOD TEXT

## Inspire: An Internalize-Then-Improve Approach for Example-Driven Mathematical Reasoning

Mathematical reasoning has seen rapid progress in large language models (LLMs), yet existing methods optimize predominantly for final-answer correctness, raising the question whether models truly internalize mathematical concepts or merely memorize solution patterns. In human mathematics education, example-based reasoning such as constructing counterexamples to test theorem boundaries reflects deep conceptual understanding, but remains underdeveloped in current LLMs. Enhancing this capability through preference optimization presents two key challenges: (1) the model’s limited example-based reasoning ability makes constructing effective preference pairs inherently difficult; and (2) capability acquisition is progressive, as the model must first learn to adopt this strategy before learning to apply it correctly. Therefore we propose the proposed method, an Internalize-Then-Improve approach combining Reference-Guided Student Internalization (RGSI), which produces high-quality preference candidates under the policy model’s own distribution, with a stage-wise rubric preference training strategy that decomposes learning into method-oriented and correctness-oriented stages. Experiments across multiple model scales and families demonstrate consistent improvements, even surpassing larger open-source models, while evaluations on out-of-distribution benchmarks confirm no degradation in general mathematical reasoning ability.

## 1 Introduction

Mathematical reasoning is a core aspect of intelligence and a major focus of large language model (LLM) research. [ref]. Enhancing the mathematical reasoning capability of LLMs has become a prominent and fundamental research topic within the community [ref].

Substantial recent efforts have been devoted to this goal, including data augmentation [ref], supervised fine-tuning [ref], and reinforcement learning-based post-training [ref]. Despite their success, most methods optimize for final-answer correctness, raising the question of whether models truly internalize mathematical concepts or rely on surface-level solution patterns.

In human mathematics education, example-based reasoning is a fundamental skill reflecting deep conceptual understanding Klymchuk (2010). Recent work has shown that this capability remains underdeveloped in current LLMs Prior work [ref]; Li et al. (2025b); Prior work [ref]; Li et al. (2026b). As illustrated in Figure 1, models often rely on abstract theorem application rather than constructing concrete examples to test their reasoning, a tendency reinforced by training paradigms that optimize predominantly for final-answer correctness.

Enhancing this capability through preference optimization presents two key challenges: Data construction under ability scarcity. Since the model exhibits limited example-based reasoning ability, self-sampled candidates are generally low in quality on this dimension, failing to form effective preference pairs. Directly using external references as preferred samples introduces distribution shift in both expression style and reasoning structure, causing the model to replicate surface-level characteristics rather than internalize core analytical strategies. Progressive nature of capability acquisition. Since the model exhibits limited example-based reasoning ability, it must first learn to actively adopt this strategy, and only then to apply it correctly, making it difficult to optimize for both aspects in a single step.

To address these challenges, we propose the proposed method, an INternalize-then-improve approach using Stage-wise Preference for Improved mathematical REasoning. The internalization stage introduces Reference-Guided Student Internalization (RGSI), which enables the model to comprehend reference reasoning approaches and regenerate responses in its own expression style, producing high-quality preference candidates while avoiding distribution shift. Built upon this, we design a stage-wise preference training strategy that first encourages the model to actively adopt example-based reasoning, and then progressively refines answer correctness on top of the acquired strategy. Our contributions are summarized as follows:

• We propose the proposed method, an Internalize-Then-Improve approach that enhances example-driven mathematical reasoning through preference optimization, addressing both the absence of this ability and its progressive nature of acquisition.

We propose the proposed method, an Internalize-Then-Improve approach that enhances example-driven mathematical reasoning through preference optimization, addressing both the absence of this ability and its progressive nature of acquisition.

• the proposed method introduces Reference-Guided Student Internalization to produce high-quality preference candidates, and a stage-wise rubric preference training strategy that decomposes learning into method-oriented and correctness-oriented.

the proposed method introduces Reference-Guided Student Internalization to produce high-quality preference candidates, and a stage-wise rubric preference training strategy that decomposes learning into method-oriented and correctness-oriented.

• Experiments across multiple model scales and families demonstrate consistent improvements, with comprehensive ablations and analyses validating each design choice. Our code has been released at [link removed] proposed method-code.

Experiments across multiple model scales and families demonstrate consistent improvements, with comprehensive ablations and analyses validating each design choice. Our code has been released at [link removed] proposed method-code.

## 2 Related Work

Mathematical Reasoning in LLMs. Existing approaches generally follow two lines of work. The first leverages supervised fine-tuning and data augmentation to strengthen problem-solving ability, scaling up training data through instruction synthesis, question rephrasing, and corpus expansion [ref]. The second employs reinforcement learning for post-training to elicit deeper reasoning capabilities. Representative efforts include GRPO [ref], OpenAI o1 [ref], DeepSeek-R1 [ref], and DAPO [ref], which demonstrate that large-scale reinforcement learning can induce self-verification and reflection behaviors in models. Despite their success, these methods uniformly optimize for final-answer correctness, paying limited attention to deeper reasoning skills such as concept understanding and discrimination through examples and counterexamples (Klymchuk, 2010). Recent benchmarks such as ConceptMath [ref] and CounterMath [ref] reveal considerable room for improvement in concept-level mathematical reasoning, yet how to effectively enhance this ability through targeted training that guides models to actively adopt analytical strategies such as example-based reasoning remains largely unexplored.

Preference Optimization for Reasoning. Direct Preference Optimization (DPO; Rafailov et al., 2023) and its variants such as IPO [ref] and SimPO [ref] have been applied to mathematical reasoning. Step-DPO [ref] and Full-Step-DPO [ref] treat individual reasoning steps as the basic unit for preference optimization, achieving notable results on long-chain reasoning tasks. Math-Shepherd [ref] trains a process reward model to provide step-level supervision, moving beyond binary outcome-level signals. More recently, rubric-based approaches Prior work [ref]; Prior work [ref] have shown that decomposing evaluation into multiple structured criteria can provide richer training signals than single-dimensional rewards. A key challenge is constructing high-quality preference data under the policy model’s own distribution. Common strategies include rejection sampling [ref] and iterative online DPO that refreshes training pairs with updated model outputs [ref]. However, when the model has limited target reasoning ability, on-policy sampling alone cannot produce sufficient quality variation, while off-policy data from stronger models risks distribution shift. Moreover, these methods generally rely on answer correctness as the sole preference signal, leaving multi-dimensional evaluation and progressive training strategies largely unexplored.

## 3 Methodology

In this section, we present the proposed method in detail. Built around a multi-dimensional evaluation rubric, our method first constructs high-quality preference data under the policy model’s own distribution (§3.1), and then applies a stage-wise training strategy that progressively acquires the target reasoning capability (§3.2). Figure 2 illustrates the overall approach.

## C. LEAKAGE LOG


## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:0
SHA256: a928e8f4f10cfa1de85e0c149128748838f8c001d3cd102e1c93ecaff8a03e46
