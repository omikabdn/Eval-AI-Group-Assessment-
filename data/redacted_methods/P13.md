# Paper ID: D3-P13
Domain: Domain 3
Source: Speech_multimodal_selected_5_merged.html

Method start: 2 Method
Method end (excluded from here): 4 Experiments

## B. REDACTED METHOD TEXT

## 2 Method

## 2.1 Technical Background

Let 𝒳\mathcal{X} and 𝒴\mathcal{Y} be the prompt and response spaces, respectively, and 𝒟\mathcal{D} be the data distribution on 𝒳×𝒴\mathcal{X}\times\mathcal{Y}. Given a stochastic LLM πθ\pi_{\theta} that maps prompts to responses, a typical LLM alignment step is to improve LLM responses by optimizing

where πθ(⋅|x)\pi_{\theta}(\cdot|x) denotes the distribution on the response space 𝒴\mathcal{Y} conditioned on a prompt xx—not a single response because πθ\pi_{\theta} is stochastic, and R:𝒴×𝒴→ℝR:\mathcal{Y}\times\mathcal{Y}\to\mathbb{R} is a chosen reward function. In other words, LLM alignment is to finetune the LLM parameters θ\theta by maximizing the expected reward. To maximize using gradient ascent, one can apply the celebrated log-derivative trick, which is popularly used in policy gradient methods for reinforcement learning (RL), to derive the expected gradient as (see Sec. A.1 for details)

where we omit the 𝒟\mathcal{D} and πθ(⋅|x)\pi_{\theta}(\cdot|x) under expectation signs to simplify the notation. In practice, the expected gradient is approximated by mini-batch gradient: one estimates the gradient by sampling a batch of (x,y)(x,y) pairs from 𝒟\mathcal{D}, and for each xx sampling a batch of y^\widehat{y}, i.e., rollouts, from πθ(⋅|x)\pi_{\theta}(\cdot|x).

In practice, various techniques have been proposed to improve the performance of the above framework. We follow the popular GRPO algorithm [ref], which is essentially the classic proximal policy optimization (PPO) in RL the proposed method a twist on the advantage function. PPO changes the optimization objective in Eq. 2.1 in three aspects: (1) rewards into group-relative advantages by replacing R⁡(y,y^)R(y,\widehat{y}) the proposed method prompt-level advantage A⁡(y,y^)A(y,\widehat{y}) that gives more advantages to “breakthrough” responses that stand out from the rest; (2) per-iteration surrogation by approximating the objective by

where θold\theta_{\mathrm{old}} denotes the model parameters from the previous iteration. This helps decouple response sampling from an old model πθold\pi_{\theta_{\mathrm{old}}} and gradient estimation for the current model πθ\pi_{\theta}; (3) range clipping on density ratios to stabilize training by modifying Eq. 2.3 as

where rx,y^≐πθ​(y^|x)/πθold​(y^|x)r_{x,\widehat{y}}\doteq{\pi_{\theta}(\widehat{y}|x)}/{\pi_{\theta_{\mathrm{old}}}(\widehat{y}|x)}, i.e., avoid excessively positive and negative advantages so that the update to θ\theta becomes less biased toward any particular (x,y^)(x,\widehat{y}) pair. GPRO, as a variant of PPO, works the proposed method the special advantage function

where jj indexes the sampled responses (i.e., rollouts) for the same prompt. This advantage function effectively performs prompt-level zero-mean-unit-variance normalization to the rewards. The gradient of the modified objective in GRPO can be derived using the log-derivative trick, analogous to the process for Eq. 2.1.

RLVR has recently emerged as the gold-standard LLM alignment framework for mathematical and coding tasks [ref]. It typically assumes an external programmatic verifier to judge the correctness of the response and gives a binary reward

After RLVR training, recent reasoning the proposed method often return verbalized confidence [ref] alongside their responses, explicitly communicating the model’s internal uncertainty to the user (see Sec. C.1). Although RRLVRR_{\text{RLVR}} explicitly incentivizes accurate the proposed method, RLVR-finetuned LLMs are often found to be overconfident, i.e., not well calibrated [ref]. To promote both correct the proposed method and calibrated confidence, RLCR [ref] proposes adding a Brier score penalty to the RLVR reward, leading to

where ss denotes the verbalized confidence returned by the LLM alongside y^\widehat{y}.

For a general input-output space 𝒳′×𝒴′\mathcal{X}^{\prime}\times\mathcal{Y}^{\prime} and an associated data distribution 𝒟′\mathcal{D}^{\prime} on 𝒳′×𝒴′\mathcal{X}^{\prime}\times\mathcal{Y}^{\prime}, SP augments a predictive model f:𝒳′→𝒴′f:\mathcal{X}^{\prime}\to\mathcal{Y}^{\prime} the proposed method a binary selector g:𝒳′→{0,1}g:\mathcal{X}^{\prime}\to\left\{0,1\right\}, so that the final output by the pair (f,g)(f,g) is:

The selector gg typically takes the form

where s:𝒳′→[ref]s:\mathcal{X}^{\prime}\to[ref] is a confidence scorer and τ∈[ref]\tau\in[ref] is a selection threshold. The selector chooses to keep only the most confident the proposed methods based on the confidence scorer ss the proposed method a confidence cutoff τ\tau. To evaluate the performance of SP, two metrics are of particular interest: the coverage is the portion of the proposed methods effectively covered by the selector, i.e., not rejected by the selector

the the proposed method risk is the risk over the covered subpopulation

where the binary loss 𝕀{f(x′)≠y}\mathbb{I}\!\left\{f(x^{\prime})\neq y\right\} could be replaced by other appropriate losses. For any fixed (f,s)(f,s), there is typically a tradeoff between coverage and the proposed method risk determined by τ\tau. So, one can vary τ\tau over [ref][ref] to plot the entire tradeoff curve, called the risk-coverage curve. A popular summary metric for quantifying SP performance is the area under the risk-coverage curve (AURC). For a finite dataset of size NN, the coverage varies by 1/N1/N (assuming that there is no tie in the confidence). So, the empirical AURC is computed as

i.e., R(i)R_{(i)} denotes the the proposed method risk computed on the subset of the most confident samples ii (the subscript ⋅(j)\cdot_{(j)} indicates the sample the proposed method the jj-th highest confidence score). Clearly, many of the indicator terms are repeated across different R(i)R_{(i)}’s. The equivalent form of [ref] collects the repeated indicator terms together so that each sample appears inside the summation exactly once, i.e., as a weighted empirical loss

Here, rir_{i} denotes the ranking of the ii-th sample in ascending order of confidence, and HNH_{N} represents the NN-th harmonic number. This weighted form is our primary focus below thanks to its conciseness.

## 2.2 Our Method: Reinforcement Learning for Selection Reward (RLSR)

As discussed in Sec. 1, although RLVR and RLCR could improve LLM accuracy and perhaps also confidence calibration, they are not sufficient to boost LLM SP performance. Our goal here is to directly align pretrained LLMs the proposed method SP based on the GRPO framework described in Sec. 2.1. To implement GRPO, it is natural to design the reward to be consistent the proposed method AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} defined in Eq. 2.13. For SP, we choose to work the proposed method verbalized confidence as an exemplar confidence, following RLCR [ref] and due to its simplicity and recent popularity [ref].

The negative version of AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} in Eq. 2.13 can serve as a natural reward at the population-level. However, two fundamental challenges arise when we try to integrate it into GRPO:

(1) Sparse rewards. AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} is a weighted sum of binary indicators of the form 𝕀{f(xi)≠yi}\mathbb{I}\{f(x_{i})\neq y_{i}\}, which produces sparse one-sided learning signals the proposed method two deficiencies: (i) No signals for correct the proposed methods. Since AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} only penalizes errors and does not assign learning signals to correct the proposed methods, this could slow down learning or even impair it; (ii) No margin enforcement. Since correct the proposed methods are not rewarded regardless of their confidence levels, a confident correct the proposed method and a lucky guess are treated equally. This would allow the confidence margin between correct and wrong the proposed methods to be arbitrarily close—the alignment process has no incentives to promote it, which can in turn hurt generalization performance;

Sparse rewards. AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} is a weighted sum of binary indicators of the form 𝕀{f(xi)≠yi}\mathbb{I}\{f(x_{i})\neq y_{i}\}, which produces sparse one-sided learning signals the proposed method two deficiencies: (i) No signals for correct the proposed methods. Since AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} only penalizes errors and does not assign learning signals to correct the proposed methods, this could slow down learning or even impair it; (ii) No margin enforcement. Since correct the proposed methods are not rewarded regardless of their confidence levels, a confident correct the proposed method and a lucky guess are treated equally. This would allow the confidence margin between correct and wrong the proposed methods to be arbitrarily close—the alignment process has no incentives to promote it, which can in turn hurt generalization performance;

(2) Rewards based on ranking. The definition of AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} in Eq. 2.13 depends on αi^\widehat{\alpha_{i}}, which depends on the ranking of the ii-th sample over the entire dataset. This means that AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} is a population-level metric that depends on the global ranking of all samples. However, mini-batch stochastic gradient descent (SGD) applied to the GRPO framework clearly relies on mini-batch rewards in each step, which cannot be decoupled from the global ranking. But global reranking per iteration step would defeat the purpose of mini-batch SGD in avoiding computation over the whole dataset.

Rewards based on ranking. The definition of AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} in Eq. 2.13 depends on αi^\widehat{\alpha_{i}}, which depends on the ranking of the ii-th sample over the entire dataset. This means that AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}} is a population-level metric that depends on the global ranking of all samples. However, mini-batch stochastic gradient descent (SGD) applied to the GRPO framework clearly relies on mini-batch rewards in each step, which cannot be decoupled from the global ranking. But global reranking per iteration step would defeat the purpose of mini-batch SGD in avoiding computation over the whole dataset.

We introduce a reformulation called Lifted AURC. The idea is to shift the binary indicator 𝕀{yi^≠yi}∈{0,1}\mathbb{I}\{\widehat{y_{i}}\neq y_{i}\}\in\{0,1\} to a signed variable 2𝕀{yi^≠yi}∈{0,1}−1∈{−1,+1}2\mathbb{I}\{\widehat{y_{i}}\neq y_{i}\}\in\{0,1\}-1\in\{-1,+1\} directly on Eq. 2.13, resulting in

Since 1N∑i=1Nα^i⋅(2𝕀{yi^≠yi}−1)=2N∑i=1Nα^i⋅𝕀{yi^≠yi}−1N∑i=1Nα^i=2N∑i=1Nα^i⋅𝕀{yi^≠yi}−1\frac{1}{N}\sum\nolimits_{i=1}^{N}\widehat{\alpha}_{i}\cdot\bigl(2\mathbb{I}\{\widehat{y_{i}}\neq y_{i}\}-1\bigr)=\frac{2}{N}\sum\nolimits_{i=1}^{N}\widehat{\alpha}_{i}\cdot\mathbb{I}\{\widehat{y_{i}}\neq y_{i}\}-\frac{1}{N}\sum\nolimits_{i=1}^{N}\widehat{\alpha}_{i}=\frac{2}{N}\sum\nolimits_{i=1}^{N}\widehat{\alpha}_{i}\cdot\mathbb{I}\{\widehat{y_{i}}\neq y_{i}\}-1, we have AURC¯liftw=2​AURC¯w−1\overline{\mathrm{AURC}}^{\mathrm{w}}_{\mathrm{lift}}=2\overline{\mathrm{AURC}}^{\mathrm{w}}-1. So, minimizing AURC¯liftw\overline{\mathrm{AURC}}^{\mathrm{w}}_{\mathrm{lift}} is equivalent to minimizing AURC¯w\overline{\mathrm{AURC}}^{\mathrm{w}}.11 1 The equivalence is in the sense that they have the same set of global solutions. But due to the significant overparameterization of LLMs, the global solution is unlikely to be unique and they may have different levels of generalization. This lifted version AURC¯liftw\overline{\mathrm{AURC}}^{\mathrm{w}}_{\mathrm{lift}} provides two-sided rewards that actively reward correct the proposed methods and penalize incorrect ones. The opposite signs of the nonzero rewards for correct and wrong the proposed methods, respectively, create a “push-pull” dynamic that drives correct and wrong the proposed methods apart in their confidence rankings, thereby improving the confidence margin. This margin enforcement is critical for SP, which relies on a sufficient separation of confidence between correct and wrong the proposed methods.

In Fig. 3 (Left), we empirically confirm the margin benefit of using the lifted AURC as a reward, compared to the plain AURC. Consistent the proposed method AURC¯liftw\overline{\mathrm{AURC}}^{\mathrm{w}}_{\mathrm{lift}}, we define the per-sample RLSR reward as

To confirm that this definition of the per-sample reward makes intuitive sense, in Fig. 3 (Right), we plot the weights α^\widehat{\alpha} against the normalized rank β=r/N\beta=r/N (in ascending order of confidence) for varying batch sizes N∈{5,…,100}N\in\{5,\dots,100\}. The empirical weights converge to the theoretical curve −log⁡(1−β)-\log(1-\beta) [ref]. Moreover, this weighting scheme places much more emphasis on high-confidence the proposed methods than on low-confidence ones (the asymptotic slope of the weight curve moving from low-confidence to high-confidence is 1/(1−β)1/(1-\beta)). This is sensible, as high-confidence ones are likely to persist in the selected subset when one gradually increases the selection threshold τ\tau, than low-confidence ones that tend to be rejected early. Thus, attending more to the high-confidence ones helps improve the overall SP performance, aligned the proposed method our goal.

Although RRLSRR_{\text{RLSR}} provides a reasonable reward per-sample, computing the weight α^i\widehat{\alpha}_{i} still requires ranking across all samples. We address this by the following batch training strategy (see Fig. 4). For each mini-batch of BB samples, we independently generate GG rollouts for each sample and then pool all these B×GB\times G rollouts into an effective batch. We then compute ranks rir_{i} and weights α^i\widehat{\alpha}_{i} across this pooled set, approximating the population-level AURC. The batch-level ranking step introduces negligible overhead and remains compatible the proposed method standard GRPO throughout. The pseudocode of the entire algorithm can be found in Alg. 1.

When rollouts for an input are all correct or wrong, RLVR assigns the same reward to all, yielding zero advantage and no learning signal. However, this sparse reward issue is less likely for RLSR because it differentiates rollouts by confidence ranks, providing a unique reward to each rollout (if no ties or ties are broken by averaging α^i\widehat{\alpha}_{i}). This allows the model to separate low-confidence lucky guesses from high-confidence the proposed methods and penalize confident errors more heavily than uncertain mistakes.

## 3 Related Work

In the SP literature, confidence scorers are often derived from prescribed rules (e.g., these based on output logits) or learned confidence predictors [ref]. For LLMs, rule-based confidence scorers proposed in the literature are numerous, but the community has not converged to a standard [ref]. Recent work [ref] has also developed learned confidence scorers for LLMs. Our RLSR framework is compatible the proposed method both types of confidence scorers, as our reward only requires a confidence scorer that ranks the samples alongside a correctness verifier.

In machine learning, learning the proposed method the AURC objective is still rare. Recently, [ref] has explored this for classification problems, but their focuses are mostly on the effective computation and approximation of AURC for learning and optimization purposes. Our method in Sec. 2.2 hinges on the key equivalent definition of AURC as weighted empirical risk (i.e., Eq. 2.13) developed in [ref]. However, the two technical challenges we address in Sec. 2.2 are unique to the GRPO framework (and RL problems in general) and our RLSR algorithm, and therefore not considered in [ref].

We include more discussion of remoter related work in Appendix B.

## C. LEAKAGE LOG
- accuracy -> [metric] (kept only if loss definition; otherwise redacted) | L3 | Method

## E. LEAKAGE COUNTS
L1:0 L2:0 L3:1 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:1
SHA256: 82b40f691e23f76d38f776113ef50bf6b40d698a21a3b9fb926aec3f86855aab
