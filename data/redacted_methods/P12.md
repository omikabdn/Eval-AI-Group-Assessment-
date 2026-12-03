# Paper ID: D3-P12
Domain: Domain 3
Source: Speech_multimodal_selected_5_merged.html

Method start: 3 SOMA: Local Manifold Approximation via Soft Prompts
Method end (excluded from here): 5 Empirical Studies of the Effectiveness of SOMA

## B. REDACTED METHOD TEXT

## 3 SOMA: Local Manifold Approximation via Soft Prompts

the proposed method combines three components to enable efficient local serving. First, the original model FF handles early turns to establish the dialogue state. Second, soft-prompt mining identifies where the surrogate GG is least aligned with FF, and these hard local cases are distilled into a lightweight LoRA adapter. Third, a semantic gate switches to GG only when local alignment is sufficient, while a drift detector rolls back to FF when the dialogue moves away from the learned local state.

## 3.1 Initialization

We initialize a soft prompt matrix 𝐏∈ℝLp×d\mathbf{P}\in\mathbb{R}^{L_{p}\times d} on the surrogate GG. Each row is sampled i.i.d. from 𝒑ℓ∼𝒩⁡(𝟎,σ2​𝐈d)\boldsymbol{p}_{\ell}\sim\mathcal{N}(\boldsymbol{0},\sigma^{2}\mathbf{I}_{d}), where σ>0\sigma>0 is the initialization scale. Let 𝐄=[𝒆v]v∈𝒱∈ℝd×|𝒱|\mathbf{E}=[\boldsymbol{e}_{v}]_{v\in\mathcal{V}}\in\mathbb{R}^{d\times|\mathcal{V}|} be the surrogate embedding matrix and let tok⁡(v)\mathrm{tok}(v) denote the token string associated with index vv.

Because the original model FF cannot accept continuous embedding vectors, the soft prompt is used in two aligned forms. The surrogate receives 𝐏\mathbf{P} directly at the embedding layer, while the original model receives a nearest-neighbor verbalization of the same prompt:

Let 𝒟t−1\mathcal{D}_{t-1} denote the text history before turn tt and let qtq_{t} be the user query. During prompt mining, the two models are probed under comparable text conditioning:

Here tokG​(⋅)\mathrm{tok}_{G}(\cdot) is the tokenizer of GG, 𝐄⁡(⋅)\mathbf{E}(\cdot) maps text tokens to embeddings, and ⊕emb\oplus_{\mathrm{emb}} concatenates along the sequence dimension. This construction lets FF and GG be compared under the same dialogue state while allowing gradients to flow only through 𝐏\mathbf{P} on GG.

## 3.2 Soft Prompt Tuning for Mining Weak Alignment Directions

We learn 𝐏\mathbf{P} by minimizing a differentiable objective that makes GG move away from FF on the local dialogue context. The objective has three components: a token-level semantic divergence loss, an expectation-weighted distribution-level divergence term, and an anti-degeneration regularizer.

Semantic divergence loss. We use an unlikelihood-style loss (49) to discourage GG from assigning high probability to the tokens produced by FF. A purely exact-token penalty is too narrow, since the surrogate could avoid the teacher token while still assigning high probability to close paraphrases. We therefore define a semantic neighborhood in the surrogate embedding space.

For token u∈𝒱u\in\mathcal{V}, let 𝒩k​(u)\mathcal{N}_{k}(u) be the set of the kk tokens in 𝒱∖{u}\mathcal{V}\setminus\{u\} whose embeddings have the largest cosine similarity to 𝒆u\boldsymbol{e}_{u}.

At turn tt, the original model produces text atFa_{t}^{F}. We tokenize this text using the surrogate tokenizer, 𝒚tF=tokG​(atF)=(yt,1F,…,yt,TF​(t)F)\boldsymbol{y}_{t}^{F}=\mathrm{tok}_{G}(a_{t}^{F})=(y_{t,1}^{F},\ldots,y_{t,T_{F}(t)}^{F}), so that the teacher output and surrogate distribution are expressed in the same vocabulary. For each teacher token, we assign temperature-weighted mass to the token and its embedding neighbors:

Let St=𝒟t−1⊕qtS_{t}=\mathcal{D}_{t-1}\oplus q_{t}. With causal masking, a single forward pass of GG on the prefix StS_{t} and the teacher answer prefix gives the next-token distributions {Πt,i​(𝐏)}i=1TF​(t)\{\Pi_{t,i}(\mathbf{P})\}_{i=1}^{T_{F}(t)}, where Πt,i(𝐏)=πG(⋅∣St;𝐏,at,<iF)\Pi_{t,i}(\mathbf{P})=\pi_{G}(\cdot\mid S_{t};\mathbf{P},a_{t,<i}^{F}). The semantic divergence loss is

Minimizing Eq. 1 searches for prompts that expose local disagreement between FF and GG not only on exact tokens but also on nearby semantic alternatives.

Expectation-weighted semantic divergence. The token-neighborhood loss may still miss distribution-level alignment: GG can reduce probability on a teacher token and its nearest neighbors while spreading mass over many other tokens with similar meaning. Since 𝐄∈ℝd×|𝒱|\mathbf{E}\in\mathbb{R}^{d\times|\mathcal{V}|} stores token embeddings as columns, the expected embedding at position ii is 𝒆¯t,i=𝐄​Πt,i​(𝐏)=∑v∈𝒱Πt,i​(𝐏)​[v]​𝒆v\bar{\boldsymbol{e}}_{t,i}=\mathbf{E}\Pi_{t,i}(\mathbf{P})=\sum_{v\in\mathcal{V}}\Pi_{t,i}(\mathbf{P})[v]\boldsymbol{e}_{v}. We upweight the neighborhood penalty when this expected embedding still points toward the teacher token wt,i​(𝐏)=1+λexp​clip​(cos⁡(𝒆¯t,i,𝒆yt,iF),0,1)w_{t,i}(\mathbf{P})=1+\lambda_{\mathrm{exp}}\,\mathrm{clip}\!\left(\cos(\bar{\boldsymbol{e}}_{t,i},\boldsymbol{e}_{y_{t,i}^{F}}),0,1\right), where λexp≥0\lambda_{\mathrm{exp}}\geq 0. The final semantic mining loss is then:

Thus the loss blocks local copying through the neighborhood term and detects broader semantic shadowing through the expectation weight.

Let 𝐂=𝔼⁡[𝐉⊤​𝐉]\mathbf{C}=\mathbb{E}[\mathbf{J}^{\top}\mathbf{J}] be the local discrepancy Fisher matrix of GG over the warm-start window, where 𝐉\mathbf{J} is the Jacobian of GG’s log next-token probabilities with respect to the soft prompt 𝐏\mathbf{P}. If the local discrepancy is smooth and approximately rank rr, then optimizing Eq. 2 recovers prompt directions whose span covers at least a (1−ε)(1-\varepsilon) fraction of the top-rr eigenmass of 𝐂\mathbf{C}, with smaller ε\varepsilon under better warm-start and neighborhood coverage.

Anti-degeneration regularizer. Soft-prompt mining can collapse if GG assigns excessive probability to a few high-frequency tokens, producing repetitive or bland continuations that are uninformative about where FF and GG differ (26, 22, 31). We therefore preserve entropy near the prompt-context boundary. Reusing the logits from the same forward pass, define

The complete prompt-mining objective for a minibatch of warm-start turns ℬ\mathcal{B} is

We minimize Eq. 3 with AdamW while freezing all weights of GG. Gradient clipping stabilizes the prompt scale. For efficiency, semantic neighbors are retrieved using an ANN index over normalized token embeddings, and 𝒆¯t,i\bar{\boldsymbol{e}}_{t,i} is computed with a top-mm truncation of Πt,i​(𝐏)\Pi_{t,i}(\mathbf{P}) rather than a dense sum over the full vocabulary. The per-step overhead is therefore linear in the number of teacher-prefix positions and scales with k+mk+m rather than |𝒱||\mathcal{V}|.

## 3.3 Localized Fine-Tuning, Switching, and Rollback

The learned soft prompts are session-local mining tools. After mining, the proposed method converts them into ordinary local supervision for LoRA adaptation. For each warm-start turn, we score its hardness by the largest mined divergence rt=max𝐏∈𝒫cand⁡ℒsem​_​exp​(𝐏,𝒟t−1,qt)r_{t}=\max_{\mathbf{P}\in\mathcal{P}_{\mathrm{cand}}}\mathcal{L}_{\mathrm{sem\_exp}}(\mathbf{P};\mathcal{D}_{t-1},q_{t}) and form a local training set ℋ\mathcal{H} from the highest-scoring turns and their original-model responses. This makes the data-mining role of soft prompts explicit: Random-FT trains on randomly selected local turns, whereas the proposed method trains on turns selected because prompt mining exposes weak alignment directions.

We freeze the base weights of GG, attach LoRA (23) to attention and MLP projections, and optimize

The continuous soft prompts are discarded after this stage. Thus, once the proposed method switches, the online serving path uses only the LoRA-adapted surrogate and a compressed text context.

Before switching, the proposed method verifies that the adapted surrogate GG is both output-aligned and context-local: it requires high response similarity to the original model FF on a small acceptance batch and checks that the current query remains close to the warm-start dialogue centroid. Once accepted, the proposed method serves later turns using a compressed input S~t\widetilde{S}_{t}, which keeps a fixed-budget summary of earlier content together with the most recent KK turns, avoiding repeated full-history processing. During surrogate serving, the proposed method continuously monitors semantic drift; if recent queries move away from the learned local state, it rolls back to FF, refreshes the local summary and centroid, and switches back to GG only after the acceptance gate passes again.

## 4 Theoretical Analysis

This section analyzes three design questions in the proposed method: when to accept the session-local surrogate, when warm-start overhead is amortized, and how many soft-prompt candidates are needed. We use the local manifold view only as a first-order approximation around a fixed dialogue state, where small embedding perturbations smoothly change the surrogate’s output behavior. the proposed method is effective when later turns remain tied to this warm-start state, not because they are intrinsically easy.

## 4.1 Warm-Start Reliability and Switching

At turn tt, let St=𝒟t−1⊕qtS_{t}=\mathcal{D}_{t-1}\oplus q_{t} be the shared text context and let atF,atGa_{t}^{F},a_{t}^{G} be the outputs of the original model and the LoRA-adapted surrogate. Here we define a bounded discrepancy score

where Θ\Theta denotes the current surrogate adapter. A lower value means that the surrogate better preserves the original model’s local behavior.

Let h⁡(S)∈[ref]h(S)\in[ref] be any bounded local statistic, such as 𝖦𝖺𝗉Θ​(S)\mathsf{Gap}_{\Theta}(S) or a query-centroid similarity score. Suppose the warm-start stream has effective sample size WeffW_{\mathrm{eff}}, accounting for temporal dependence. Then with probability at least 1−δ1-\delta,

The effective size WeffW_{\mathrm{eff}} decreases when the warm-start window is noisy, heterogeneous, or topic-mixed. Thus the bound predicts the desired behavior: the proposed method should require a longer warm start or a more conservative gate when early turns do not define a coherent local state.

Let Θold\Theta_{\mathrm{old}} and Θnew\Theta_{\mathrm{new}} denote the surrogate before and after localized adaptation. On an acceptance batch BB, we define Xj=𝖦𝖺𝗉Θold​(Sj)−𝖦𝖺𝗉Θnew​(Sj)X_{j}=\mathsf{Gap}_{\Theta_{\mathrm{old}}}(S_{j})-\mathsf{Gap}_{\Theta_{\mathrm{new}}}(S_{j}), then Δ^B=1|B|​∑Sj∈BXj\widehat{\Delta}_{B}=\frac{1}{|B|}\sum_{S_{j}\in B}X_{j}, where positive Δ^B\widehat{\Delta}_{B} means that adaptation reduces the teacher-surrogate gap.

Assume Xj∈[−1,1]X_{j}\in[ref] and the acceptance batch has effective size |B|eff|B|_{\mathrm{eff}}. Let γB​(δ)=2​log⁡(1/δ)|B|eff\gamma_{B}(\delta)=\sqrt{\frac{2\log(1/\delta)}{|B|_{\mathrm{eff}}}}. Then, with probability at least 1−δ1-\delta, 𝔼⁡[X]≥Δ^B−γB​(δ)\mathbb{E}[X]\geq\widehat{\Delta}_{B}-\gamma_{B}(\delta). Consequently, if Δ^B≥ε+γB​(δ)\widehat{\Delta}_{B}\geq\varepsilon+\gamma_{B}(\delta), then the true expected improvement is at least ε\varepsilon with confidence 1−δ1-\delta.

Choose WW so that the warm-start uncertainty in Lemma 4.1 is at most η\eta, and choose |B|eff|B|_{\mathrm{eff}} so that γB​(δ)≤γ\gamma_{B}(\delta)\leq\gamma. Switching is justified when the adapted surrogate passes both the output-fidelity gate and the locality gate with margins larger than η+γ\eta+\gamma. The combined decision error is controlled at confidence at least 1−2​δ1-2\delta by a union bound.

This result formalizes the intended operating regime. If later turns are short but highly context-dependent, the locality gate can still pass because the turns remain close to the established dialogue state. If the user abruptly changes topic, the locality statistic shifts, the gate fails, and the proposed method rolls back to the original model.

## 4.2 When Does SOMA Give Net Efficiency Gains?

the proposed method introduces one-time warm-start overhead, so its efficiency should be evaluated at the session level rather than per turn. Let TT be the total number of turns and WW the switch point. If all turns are served by the original model, the total cost is CF​(T)=∑t=1TcF​(𝒟t−1⊕qt)C_{F}(T)=\sum_{t=1}^{T}c_{F}(\mathcal{D}_{t-1}\oplus q_{t}), where cF​(⋅)c_{F}(\cdot) can denote latency, tokens, or monetary cost. Under the proposed method,

where CprobeC_{\mathrm{probe}} is the cost of soft-prompt mining, CLoRAC_{\mathrm{LoRA}} is the localized adaptation cost, S~t\widetilde{S}_{t} is the compressed post-switch input, and CrbC_{\mathrm{rb}} covers drift checks and occasional rollback.

The net gain is

Therefore the proposed method is beneficial only when the accumulated post-switch savings exceed the one-time warm-start and adaptation overhead. This explains why very short sessions may not benefit, while medium-to-long locally coherent sessions can amortize the initialization cost.

## 4.3 How Many Soft-Prompt Candidates per Iteration?

Assume that, near a reference prompt 𝐏0\mathbf{P}_{0}, the prompt-mining objective admits a local quadratic approximation with positive semidefinite curvature 𝐇T\mathbf{H}_{T}. Let most of its energy lie in an ractr_{\mathrm{act}}-dimensional active subspace, and let 𝐮1\mathbf{u}_{1} be the dominant unit direction in that subspace. the proposed method samples MM prompt candidates and keeps the one with largest mining loss.

For ract≥2r_{\mathrm{act}}\geq 2, draw MM i.i.d. unit vectors {𝐮m(c)}m=1M\{\mathbf{u}_{m}^{(c)}\}_{m=1}^{M} uniformly on 𝕊ract−1\mathbb{S}^{r_{\mathrm{act}}-1}. Let pract​(θ)=12​Isin2⁡θ​(ract−12,12)p_{r_{\mathrm{act}}}(\theta)=\frac{1}{2}I_{\sin^{2}\theta}\!\left(\frac{r_{\mathrm{act}}-1}{2},\frac{1}{2}\right) be the spherical-cap probability of falling within angle θ∈(0,π/2]\theta\in(0,\pi/2] of a fixed direction, where Ix​(⋅,⋅)I_{x}(\cdot,\cdot) is the regularized incomplete beta function. Then Pr⁡(min1≤m≤M⁡∠⁡(𝐮m(c),𝐮1)≤θ)=1−(1−pract​(θ))M\Pr\!\left(\min_{1\leq m\leq M}\angle(\mathbf{u}_{m}^{(c)},\mathbf{u}_{1})\leq\theta\right)=1-\left(1-p_{r_{\mathrm{act}}}(\theta)\right)^{M}. Therefore, for ract=1r_{\mathrm{act}}=1, one candidate suffices.

Let 𝐇T⪰0\mathbf{H}_{T}\succeq 0 have largest eigenvalue λ1\lambda_{1} and top eigenvector 𝐮1\mathbf{u}_{1}. For any unit 𝐮^\widehat{\mathbf{u}} with ∠⁡(𝐮^,𝐮1)≤θ\angle(\widehat{\mathbf{u}},\mathbf{u}_{1})\leq\theta,

For ract≥2r_{\mathrm{act}}\geq 2, to obtain coverage probability at least 1−δ1-\delta within angle θ\theta, it suffices to choose M≥⌈log⁡δlog⁡(1−pract​(θ))⌉M\geq\left\lceil\frac{\log\delta}{\log\left(1-p_{r_{\mathrm{act}}}(\theta)\right)}\right\rceil. Together with Lemma 4.5, this gives an explicit tradeoff between candidate count and local directional quality.

## C. LEAKAGE LOG
- To detect this case, we compare the expected embedding of the surrogate’s next-token distribution with the embedding of the teacher token. -> [deleted evaluation sentence] | L4/L5 | Method

## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:1 L5:1 L6:0 L7:0 L8:0 TOTAL:2
SHA256: 1fe15e8cbdac40cb07057de6066dc471b08ef5d0cf16bd0ddd8802c7a6808eea
