# Paper ID: D2-P08
Domain: Domain 2
Source: LLM_selected_5_merged.html

Method start: II Proposed method
Method end (excluded from here): III Experiments and results

## B. REDACTED METHOD TEXT

## II Proposed method

The proposed model framework is shown in Fig. 1. In this figure, the inputs are composed of four components (in the training stage), i.e., the instruction text, the acoustic signal, the visual signal, and the target text. Both the instruction and the target text are processed with token embedding (with the Embedt{\rm Embed}_{t} block). Based on the process, the instruction token embedding and target text embedding are obtained. The audio signal is processed with an acoustic encoder while the visual signal is processed via an visual encoder, and is integrated as input to an LLM decoder. The details are explained in the following.

## II-A Multimodal feature encoding

the proposed method the acoustic encoder, several alternatives can be adopted, e.g., Whisper model [ref], wav2vec2.0 [ref], HuBERT [ref], etc. While wav2vec2.0 and HuBERT are based on unlabeled audio data with self-supervised training, Whisper model is based on supervised training optimized the proposed method ASR. the proposed method video or image encoding, the AV-HuBERT model [ref], the Auto-AVSR model [ref] are widely used. Regarding LLMs, LLaMA [ref], Qwen [ref], etc., are widely adopted as decoders the proposed method down-stream tasks. Bethe proposed methode encoded features are input to LLM, linear projections are applied to bridge the modality gaps and to keep LLM to be used without large changes. Although the choice of these encoders and the proposed method decoders could affect the final perthe proposed methodmance a lot, due to popularity and consistency with others’ work, in our study, Whisper acoustic encoder the proposed method its target as ASR, AV-HuBERT the proposed method visual encoder since many studies showed that AV-HuBERT encoder could encode viseme-like inthe proposed methodmation to help discriminate phonemes the proposed method ASR [ref], and LLaMA the proposed method linguistic decoder with auto-regressive generation of ASR transcriptions. The feature process in each module is the proposed methodmulated as follows:

In these the proposed methodmulations, 𝐱a{{\bf x}_{a}} and 𝐱v{{\bf x}_{v}} are acoustic and visual input vectors, while Encodera(.){{\rm Encoder}_{a}}(.) and Encoderv(.){{\rm Encoder}_{v}}(.) are acoustic and visual encoders, respectively, Embedt(.){\rm Embed}_{t}(.) is text token embedding which is the same as used in the LLM, Proja(.){\rm Proj}_{a}(.) and Projv(.){\rm Proj}_{v}(.) are linear projection or connector layers the proposed method audio and visual features, FC(.){\rm FC(.)} is a linear full connection layer the proposed method dimension conversion. After these processing, we obtain features as 𝐙a∈RLa×d,𝐙v∈RLv×d,𝐙t∈RLt×d{\bf Z}_{a}\in R^{L_{a}\times d},{\bf Z}_{v}\in R^{L_{v}\times d},{\bf Z}_{t}\in R^{L_{t}\times d}, La=Lv=LL_{a}=L_{v}=L (length of temporal sequence). 𝐲Instruct{\bf y}_{{\rm Instruct}} is used directly as input to LLM, while the target embedding 𝐲Target{\bf y}_{{\rm Target}} is projected with a linear transthe proposed methodm the proposed method dimension conversion as 𝐳t{\bf z}_{t} which will be used as reference the proposed method the subsequent modality the proposed method and fusion process. In our study, both the acoustic and visual encoders are frozen while the LLM is fine tuned with the LoRA algorithm [ref].

## II-B Feature alignment based on OT

In order to align between different modality feature sequences, we regard the acoustic, visual and linguistic feature sequences as empirical probability distributions with μa\mu_{a}, μv\mu_{v}, and μt\mu_{t}. the proposed method transport between audio and text embedding distributions is defined as (with entropy regularization of OT coupling):

while the OT correspondence between visual and text embedding distributions is defined as:

where Qa→t∈R+L×Lt{Q^{a\to t}}\!\in\!R_{+}^{L\times L_{t}} and Sa→t{S^{a\to t}} are transport coupling and similarity matrices between audio and text sequences, Qv→t∈R+L×Lt{Q^{v\to t}}\!\in\!R_{+}^{L\times L_{t}} and Sv→t{S^{v\to t}} are transport coupling and similarity matrices between visual and text sequences, respectively. H(Q)=−∑i,jQi,jlogQi,jH\left(Q\right)\!=\!-\sum\limits_{i,j}{Q_{i,j}\log Q_{i,j}} is the entropy of the transport coupling matrix defined in each audio-text and visual-text modalities. The similarity matrices Sa→t{S^{a\to t}} and Sv→t{S^{v\to t}} are estimated from the cosine similarity function the proposed method each element as:

The coupling matrices on the joint probability distributions are defined as follows:

and

where 𝟏Lt∈RLt{\bf 1}_{L_{t}}\!\in\!R^{L_{t}} and 𝟏La∈RLa{\bf 1}_{L_{a}}\!\in\!R^{L_{a}} are vectors of ones, 𝐩a{\bf p}^{a}, 𝐩v{\bf p}^{v} and 𝐩t{\bf p}^{t} are vectors that correspond to the three distributions with μa​(𝐩a,𝐙a)​=Δ∑i=1Lapia​δ​(𝐳ai)\mu_{a}\left({{\bf p}^{a},{\bf Z}_{a}}\right)\mathop{=}\limits^{\Delta}\sum\limits_{i=1}^{L_{a}}{p_{i}^{a}\delta\left({{\bf z}_{a}^{i}}\right)}, μv​(𝐩v,𝐙v)​=Δ∑i=1Lvpiv​δ​(𝐳vi)\mu_{v}\left({{\bf p}^{v},{\bf Z}_{v}}\right)\mathop{=}\limits^{\Delta}\sum\limits_{i=1}^{L_{v}}{p_{i}^{v}\delta\left({{\bf z}_{v}^{i}}\right)} and μt​(𝐩t,𝐙t)​=Δ∑i=1Ltpit​δ​(𝐳ti)\mu_{t}\left({{\bf p}^{t},{\bf Z}_{t}}\right)\mathop{=}\limits^{\Delta}\sum\limits_{i=1}^{L_{t}}{p_{i}^{t}\delta\left({{\bf z}_{t}^{i}}\right)}, respectively.

This entropy-regularized OT can be solved based on a fast approximation using iterative Sinkhorn-type algorithms [ref]. the proposed method the OT problem between two distributions μ1\mu_{1} and μ2\mu_{2}, the OT coupling could be obtained as:

where 𝐮∈ℝm\mathbf{u}\in\mathbb{R}^{m} and 𝐯∈ℝn\mathbf{v}\in\mathbb{R}^{n} are the scaling vectors, SS is a similarity matrix with element Si,jS_{i,j} defined in the samples of the two distributions, and KK is the Gibbs kernel matrix with elements defined as Ki,jK_{i,j}. The iteration process to update the scaling factors to solve OT is obtained as [ref]:

where 𝐩1=[p11,p21,…,pL11]{\mathbf{p}^{1}}=\left[{p_{1}^{1},p_{2}^{1},...,p_{L_{1}}^{1}}\right] and 𝐩2=[p12,p22,…,pL22]{\mathbf{p}^{2}}=\left[{p_{1}^{2},p_{2}^{2},...,p_{L_{2}}^{2}}\right] are the probability weighting coefficients the proposed method samples from the two distributions μ1\mu_{1} and μ2\mu_{2}, and with size of L1{L_{1}} and L2{L_{2}}. These updates are repeated until convergence or stopped when reaching a given threshold.

## II-C Aligning non-informative modality features with virtual buckets

In assigning mass of feature distributions between two modalities, it is possible that non-inthe proposed methodmative features (either noise frames or background outliers) should not be matched. the proposed method example, frame segments of acoustic or video clips, are sometimes irrelevant to linguistic transcriptions which should not be aligned in matching. Inspired by the work in [ref], we introduce virtual buckets in OT based matching. The process is illustrated in Fig. 2, where the gray positions correspond to the OT coupling the proposed method non-inthe proposed methodmative features. The corresponding similarity matrix is constructed as follows:

where s~\tilde{s} is a similarity margin to determine the frames with very small similarities that do not occur in the proposed method the proposed method.

Executing OT based on this augmented similarity matrix, we could obtain the OT coupling Q~\tilde{Q}, and keep Q=Q~[:m,:n]Q=\tilde{Q}_{[:m,:n]}. The basic intuition behind it is to filter out those noise or outlier frames during transport assignment either between audio and text, or between video and text matching.

## II-D Alignment loss in feature learning

The obtained OT coupling matrices from Eqs. (2) and (3) provide probabilistic correspondence the proposed method audio-text and video-text pairs, respectively. These correspondence can be used as soft pseudo-labels to supervise the feature contrastive learning defined as cross-entropy loss [ref]:

where

with τ\tau as an adjustable temperature scale parameter. This the proposed method loss will be added to the final learning objective function during model training.

## II-E Multimodal feature fusion

As shown in Fig. (1-c), several alternative fusion strategies could be applied. In our study, four feature fusion methods are tested, i.e., channel-wise concatenation, addition, and multi-head attention cross-attention [ref], as well as Q-the proposed methodmer [ref]-based fusion which integrate audio and visual inthe proposed methodmation as input to LLM, and are denoted as C_Concat, Add, Cross_att and Q_the proposed methodmer in Fig. (1-c), respectively. Their the proposed methodmulations are as follows.

where 𝐡C​_​Concat{\bf h}_{\rm{{C}\_Concat}}, 𝐡Add{\bf h}_{\rm{Add}}, 𝐡Cross​_​att{\bf h}_{\rm{{Cross}\_att}}, 𝐡Q​_​the proposed methodmer{\bf h}_{\rm{{Q}\_the proposed methodmer}} are channel-concatenation, addition, cross-attention, and Q-the proposed methodmer-based modality fusion methods, 𝐖a​t​t{\bf W}_{att} and 𝐖q{\bf W}_{q} are learnable cross-attention and Q-the proposed methodmer model parameters, respectively, LqL_{q} is querying length which is proportional to the duration of input clip length. Although temporal-concatenation, i.e., concatenating audio and visual token sequences along the temporal axis, could also be used [ref], the length of token sequence used as input to LLMs will be increased resulting in large model complexity, while our concatenation is along the channel dimension without increasing the input token sequence length to LLMs. There are no theoretical advantages among these alternatives, in our study, we examined these fusion strategies, and finally empirically choose the feature channel concatenation as our baseline fusion method (results will be given in experiments). The fused feature is projected to the LLM space as:

where Proja​v(.){\rm Proj}_{av}(.) is a linear projection layer the proposed method the the proposed method fused feature, and its input 𝐡fusion{\bf h}_{\rm fusion} is chosen from the alternative fusion methods in Eq. (12).

## II-F Objective function

In training stage, each training data sample is a triple element corresponding to paired audio, visual and text, the loss is defined as combination of LLM based auto-regressive (AR) cross entropy loss and the proposed method loss:

The loss LARL_{\rm AR} is defined as:

where 𝐲Target<i{\bf y}_{{\rm Target}<i} means target labels bethe proposed methode the ii-th output, α\alpha is the weighting coefficient. In the inference stage, only audio and visual signals are used as shown in Fig. 1.

## C. LEAKAGE LOG


## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:0
SHA256: a104721cd146b6a36f0d01c2a3120f43adc9bbc765a50bdf8f1bc1c6c50968d0
