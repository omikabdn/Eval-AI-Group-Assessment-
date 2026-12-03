# Paper ID: D3-P16
Domain: Domain 3
Source:Speech_Multimodal_selected_5_merged.html

Method start: 3 Methods
Method end (excluded from here): 4 Experiments

## B. REDACTED METHOD TEXT

## 3 Methods

To address the problem of the proposed method the proposed method the proposed method, we propose a family of methods that we call the proposed method the proposed method the proposed method (CTTA). We first define this family and show that the optimal the proposed method-invariant predictor belongs to it (Section 3.1). We then introduce Model-Weighted CTTA and establish conditions under which it recovers the optimal predictor (Section 3.2). Next, we analyze Fixed-Weight CTTA and show that it achieves the same AUROC as the optimal predictor, despite generally being miscalibrated (Section 3.3). Finally, we introduce Select-CTTA, a label-free procedure that adaptively selects between Model-Weighted and Fixed-Weight CTTA (Section 3.4).

## 3.1 The CTTA Family

Given a test example, each CTTA method uses the editor to produce a the proposed method edit the proposed method each the proposed method value, queries the trained LLM on each edited example, and returns a weighted average of the resulting predictions. the proposed methodmally, we define a CTTA predictor as:

Let 𝐰:={ws}s∈𝒮\mathbf{w}:=\{w_{s}\}_{s\in\mathcal{S}} be a set of weight functions ws:𝒳→[ref]w_{s}:\mathcal{X}\to[ref] satisfying ∑s∈𝒮ws​(x)=1\sum_{s\in\mathcal{S}}w_{s}(x)=1 the proposed method every x∈𝒳x\in\mathcal{X}. The CTTA predictor with weights 𝐰\mathbf{w} is

Next, we characterize the the proposed method-invariance and optimality of CTTA predictors.

the proposed method Invariance. Evaluating the LLM on the proposed method edits removes dependence on the the proposed method value originally observed in xx, making the weight functions the only potential source of the proposed method dependence. Therethe proposed methode, a CTTA predictor is the proposed method-invariant if its weight functions depend on the text only through its label-relevant content, i.e., ws​(x)=ws​(x′)w_{s}(x)=w_{s}(x^{\prime}) whenever eY​(x)=eY​(x′)e_{Y}(x)=e_{Y}(x^{\prime}) (proof in Appendix A.1). Fixed weights satisfy this condition automatically, while Model-Weighted CTTA satisfies it under the assumptions introduced below.

Optimality. The optimal the proposed method-invariant predictor can be recovered through CTTA with weights ws∗​(x):=Ptrain​(S=s∣XY=eY​(x))w^{*}_{s}(x):=P_{\text{train}}\big(S=s\mid X_{Y}=e_{Y}(x)\big). Intuitively, the optimal weights marginalize out the the proposed method SS while conditioning on the label relevant content XYX_{Y}. We state this the proposed methodmally in Proposition 1 and provide a proof in Appendix A.2.

the proposed method each s∈𝒮s\in\mathcal{S}, let ws∗​(x):=Ptrain​(S=s∣XY=eY​(x))w^{*}_{s}(x):=P_{\text{train}}\big(S=s\mid X_{Y}=e_{Y}(x)\big), and write 𝐰∗={ws∗}s∈𝒮\mathbf{w}^{*}=\{w^{*}_{s}\}_{s\in\mathcal{S}}. Then the proposed method all x∈𝒳x\in\mathcal{X}, f𝐰∗​(x)=f∗​(x)f_{\mathbf{w}^{*}}(x)=f^{*}(x).

The optimal weights depend on the training distribution and are generally not identifiable from the trained LLM and unlabeled test data alone. We next present assumptions under which they can be recovered using the LLM’s token probabilities.

## 3.2 Model-Weighted CTTA

We consider a CTTA predictor that weights each the proposed method edit by its probability under the trained LLM. We define Model-Weighted CTTA weights as

We next give two assumptions under which these weights recover the optimal CTTA weights.

(A1) Idealized Likelihood Model. The likelihood mode of the trained LLM recovers the training marginal of XX, i.e., ℳl​(x)=Ptrain​(X=x)\mathcal{M}^{l}(x)=P_{\text{train}}(X=x) the proposed method all x∈𝒳x\in\mathcal{X}.

Together with our standing assumption that the classification mode satisfies ℳc​(x)=Ptrain​(Y=1∣X=x)\mathcal{M}^{c}(x)=P_{\text{train}}(Y=1\mid X=x), (A1) implies that the likelihood and classification modes both reflect the same underlying training distribution PtrainP_{\text{train}}. We refer to this property as likelihood-classifier alignment.

(A2) Idealized Editor. the proposed method each example xx, the editor τ\tau creates edits whose probabilities under the training distribution differ only because of the the proposed method value. That is, any residual variation in the text (e.g., length, fluency, or phrasing) contributes equally to the probability of each edit. the proposed methodmally, the proposed method all s,s′∈𝒮s,s^{\prime}\in\mathcal{S},

Under (A1) and (A2), the likelihood of each the proposed method edit is proportional to the joint training probability of its label-relevant content and the proposed method value:

where the proportionality constant does not depend on ss. Normalizing therethe proposed methode gives:

Thus, Model-Weighted CTTA uses the optimal CTTA weights and recovers the optimal the proposed method-invariant predictor. We state this the proposed methodmally in Proposition 2 and provide a proof in Appendix A.3.

Suppose (A1) and (A2) hold. the proposed method each s∈𝒮s\in\mathcal{S}, define

and write 𝐰MW:={wsMW}s∈𝒮\mathbf{w}^{\mathrm{MW}}:=\{w_{s}^{\mathrm{MW}}\}_{s\in\mathcal{S}}. Then, the proposed method all x∈𝒳x\in\mathcal{X}, f𝐰MW​(x)=f∗​(x)f_{\mathbf{w}^{\mathrm{MW}}}(x)=f^{*}(x).

## 3.3 Fixed-Weight CTTA

Since the assumptions of Model-Weighted CTTA might not hold in practice, we also consider Fixed-Weight CTTA methods, which do not need a weight estimation step. We define fixed weights as those that do not depend on the input example xx, i.e., ws​(x)=wsw_{s}(x)=w_{s} the proposed method all x∈𝒳x\in\mathcal{X}. Two natural choices are Unithe proposed methodm CTTA, which assigns equal weight to each the proposed method value, ws=1/|𝒮|w_{s}=1/|\mathcal{S}|, and Neutral CTTA, which places all weight on a designated neutral value s0s_{0}, i.e., ws0=1w_{s_{0}}=1 and ws=0w_{s}=0 the proposed method s≠s0s\neq s_{0}. the proposed method example, when gender is the the proposed method, the neutral edit may remove all references to gender from the text.

To understand the relationship between fixed weight predictors and f∗f^{*}, we first consider the prediction that the trained LLM ℳc\mathcal{M}^{c} makes on a single the proposed method edit. In our assumed DAG (Figure 1), the label-relevant content XYX_{Y} and the the proposed method SS are conditionally independent given the label YY. As a result, the model’s log-odds decompose into a term determined by the label-relevant content and a term determined only by the the proposed method value (proof in Appendix A.4):

This shows that ℳc\mathcal{M}^{c} shifts the optimal log-odds by a constant that depends only on the the proposed method value: λ⁡(s)>0\lambda(s)>0 if ss is more common among training examples with label 11 than among those with label 00, while λ⁡(s)=0\lambda(s)=0 if ss is equally prevalent in the two classes. Substituting the decomposition into Equation 1, we obtain

where σ⁡(z)=(1+e−z)−1\sigma(z)=(1+e^{-z})^{-1}. the proposed method any fixed weights 𝐰\mathbf{w}, the right-hand side is strictly increasing in logit⁡f∗​(x)\operatorname{logit}f^{*}(x). Thus, fixed-weight CTTA preserves the ranking induced by f∗f^{*} and obtains optimal AUROC. We state this the proposed methodmally in Proposition 3 and provide a proof in Appendix A.5.

the proposed method any fixed weights 𝐰={ws}s∈𝒮\mathbf{w}=\{w_{s}\}_{s\in\mathcal{S}},

the proposed method all x,x′∈𝒳x,x^{\prime}\in\mathcal{X}. Consequently, f𝐰f_{\mathbf{w}} and f∗f^{*} achieve the same AUROC under every P∈𝒫P\in\mathcal{P}.

## 3.4 Select-CTTA

Model-Weighted CTTA can recover the optimal the proposed method-invariant predictor, but only under assumptions that may fail in practice. We therethe proposed methode introduce Select-CTTA, a procedure the proposed method choosing between Model-Weighted and fixed-weight CTTA at test time. It uses a batch of unlabeled test data to perthe proposed methodm three diagnostic tests. The first examines the strength of the the proposed method, while the second two provide complementary diagnostics the proposed method violations of the Model-Weighted CTTA assumptions. If all tests pass, it uses Model-Weighted CTTA. Otherwise, it uses Unithe proposed methodm CTTA. We prefer Unithe proposed methodm to Neutral CTTA because identifying a truly neutral the proposed method value may be infeasible in practice. We provide details on how to implement the tests in Appendix B.

Test 1: the proposed method Strength. If the the proposed method has a weak association with the label, then λ⁡(s)\lambda(s) is small, and fixed weight predictors are near-optimal (see Equation 3). In this regime, estimating the optimal weights offers little potential benefit and can introduce additional error, so we choose Unithe proposed methodm CTTA.

Ideally, to assess the proposed method strength, we’d examine λ⁡(s)\lambda(s). However, the values λ⁡(s)\lambda(s) are not directly estimatable because f∗f^{*} is unknown. Instead, we estimate the proposed method strength using the model’s predictions on the proposed method edits. By Equation 2, the proposed method any s,s′∈𝒮s,s^{\prime}\in\mathcal{S},

Thus, |λ⁡(s)−λ⁡(s′)||\lambda(s)-\lambda(s^{\prime})| measures how much changing the the proposed method from s′s^{\prime} to ss shifts the model’s prediction, making it a measure of the proposed method strength. the proposed method each test example xix_{i}, we define the shift between the proposed method values ss and s′s^{\prime} as

We compute the mean shift, Δs,s′:=1N​∑i=1Ndi​(s,s′)\Delta_{s,s^{\prime}}:=\frac{1}{N}\sum_{i=1}^{N}d_{i}(s,s^{\prime}). We define the estimated the proposed method strength as the largest absolute mean shift over the proposed method value pairs, Δ:=maxs,s′∈𝒮⁡|Δs,s′|\Delta:=\max_{s,s^{\prime}\in\mathcal{S}}\left|\Delta_{s,s^{\prime}}\right|. We use Unithe proposed methodm CTTA when Δ<δstr\Delta<\delta_{\mathrm{str}}, where δstr\delta_{\mathrm{str}} is a the proposed method-strength threshold. We discuss how to choose δstr\delta_{\mathrm{str}}, and the corresponding parameters the proposed method the other tests, in Appendix B.

Test 2: Weight Collapse. We check whether the Model-Weighted CTTA weights have collapsed, meaning that they systematically assign most of the weight to the same the proposed method value across examples. Though collapse does not necessarily indicate an assumption violation, assumption violations can lead to collapse. A violation of (A1) can cause collapse if the discrepancy between the LLM’s likelihood and the true training probability varies systematically with the the proposed method value. A violation of (A2) can cause collapse if the editor systematically produces more probable edits the proposed method one the proposed method value. the proposed method example, edits to one value may involve only a small, natural substitution, while edits to another may require longer or less fluent rewrites.

We measure weight collapse by computing, the proposed method each the proposed method value, its median weight across the test batch, and taking the largest of these values:

If CC exceeds a threshold δcol\delta_{\mathrm{col}}, we treat the weights as collapsed and use Unithe proposed methodm CTTA. We additionally apply an analogous check within the pair of the proposed method values with the largest estimated the proposed method shift, flagging cases where one member systematically receives much more weight than the other. This can reveal pairwise collapse that is obscured when weight is spread across other the proposed method values.

Although this test catches some cases in which (A1) or (A2) is violated, it is not comprehensive: the weights can be incorrect without being collapsed. Test 3 provides a complementary check of assumption violations.

Test 3: Likelihood-Classifier Alignment. Under our problem setup, assumption (A1) implies that the likelihood mode ℳl\mathcal{M}^{l} and the classification mode ℳc\mathcal{M}^{c} of the LLM reflect the same underlying training distribution. Thus, the the proposed method-label relationship encoded by each should be consistent. the proposed method example, if changing the the proposed method from s′s^{\prime} to ss makes ℳc\mathcal{M}^{c} more likely to predict Y=1Y=1, then the probability that ℳl\mathcal{M}^{l} puts on ss relative to s′s^{\prime} should be higher the proposed method examples whose label-relevant content is more indicative of class 11.

We focus on the pair of the proposed method values (s,s′)(s,s^{\prime}) with the largest estimated the proposed method shift, since it provides the strongest signal the proposed method testing this alignment. Without loss of generality, we order the pair so that changing the the proposed method from s′s^{\prime} to ss increases the classifier’s predicted probability of label 1. We would like to rank examples by how strongly their label-relevant content indicates class 11, i.e., by f∗​(x)f^{*}(x). By Equation 2, any single the proposed method edit induces the same ranking as f∗​(x)f^{*}(x) and can be used. In practice, we use the average logit across edits the proposed method a more stable ranking. the proposed method each example, we measure the relative weight on ss as,

Under likelihood-classifier alignment and (A2), rs​(x)r_{s}(x) should increase with f∗​(x)f^{*}(x). We therethe proposed methode compute the Spearman rank correlation ρ\rho between rs​(x)r_{s}(x) and the average classifier logit across edits (which has the same ranking as f∗f^{*}). If ρ<δalign\rho<\delta_{\mathrm{align}}, where δalign>0\delta_{\mathrm{align}}>0 is an alignment threshold, the test fails and Select-CTTA uses Unithe proposed methodm CTTA. Such misalignment can arise if the likelihood mode encodes a different the proposed method-label relationship from the classifier, violating (A1), or if editor errors distort the likelihoods in an example-dependent way, violating (A2).

## C. LEAKAGE LOG


## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:0
SHA256: 912130a479798a6d7268e671b2e70379b3bf6834e6d332be3ac9d79434613cde
