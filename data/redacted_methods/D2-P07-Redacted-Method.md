# Paper ID: D2-P07
Domain: Domain 2
Source: LLM_Selected_5_merged.html

Method start: III Methods
Method end (excluded from here): III-F2 Data Recording and Processing

## B. REDACTED METHOD TEXT

## III Methods

## III-A Overall Architecture

The proposed the proposed method framework improves robustness in real-world audio-visual speech recognition through modality-aware multi-view self-supervised learning. As illustrated in Fig. 2, the the proposed method framework adopts audio and visual front-ends to extract high-dimensional representations from the input speech waveform and lip video frames, respectively. Inspired by prior work on integrating visual features into Whisper [ref], we adopt a pretrained Whisper encoder as the audio front-end and initialize the visual front-end with AV-HuBERT to capture the lip motion representations. Unlike previous AVSR approaches that often lack robustness to viewpoint variations and perform audio-visual fusion in a uniform manner, the proposed framework introduces dedicated mechanisms to model both multi-view variability and fine-grained modality-aware factors for audio-visual speech recognition. Specifically, the MVL encoder is designed to learn robust visual speech representations across different views through multi-view self-supervised representation learning. Meanwhile, the Modality-Aware Module adaptively regulates the integration of visual information based on modality reliability and cross-modal consistency, enabling more robust audio-visual fusion under realistic conditions.

## III-B Multi-View Representation Learning Encoder

Our model adopts a pretrained Whisper encoder as the audio front-end and a multi-view representation learning encoder as the visual front-end. Specifically, given an input speech waveform, the Whisper encoder extracts audio representations 𝐗a∈ℝTa×Da\mathbf{X}_{a}\in\mathbb{R}^{T_{a}\times D_{a}}, where TaT_{a} is the number of audio time steps and DaD_{a} is the audio feature dimension. Meanwhile, lip image sequences are processed by the visual front-end to produce visual representations 𝐗v∈ℝTv×Dv\mathbf{X}_{v}\in\mathbb{R}^{T_{v}\times D_{v}}, where TvT_{v} and DvD_{v} denote the temporal length and feature dimension of the visual representations, respectively.

Instead of directly using a pretrained AV-HuBERT as the visual encoder, we adopt a Multi-View representation Learning (MVL) encoder. It is initialized from an AV-HuBERT large model and further optimized for robustness to viewpoint variations. Following [ref], multi-view simulated visual data are generated and combined with real data to train the MVL encoder. A self-supervised strategy based on AV-HuBERT [ref] is employed to learn viewpoint-invariant and domain-aligned visual representations from these real-simulated pairs.

## III-B1 Multi-View Consistency (MVC) Loss

Inspired by self-supervised training for visual speech representation learning, we impose a consistency constraint between real samples and their synthesized multi-view counterparts to encourage viewpoint-invariant representations. Let {𝐱r,i}i=1N\{\mathbf{x}_{r,i}\}_{i=1}^{N} denote real visual samples, and let {𝐱s,i}i=1N\{\mathbf{x}_{s,i}\}_{i=1}^{N} denote the corresponding synthesized samples generated from the same utterances using the multi-view simulation strategy in [ref]. Let f⁡(⋅)f(\cdot) be the embedding function that maps these inputs into a latent space invariant to viewpoint changes. The corresponding visual embeddings are denoted as 𝐗r,i=f⁡(𝐱r,i)\mathbf{X}_{r,i}=f(\mathbf{x}_{r,i}) and 𝐗s,i=f⁡(𝐱s,i)\mathbf{X}_{s,i}=f(\mathbf{x}_{s,i}), respectively, where 𝐗r,i,𝐗s,i∈ℝTv×Dv\mathbf{X}_{r,i},\mathbf{X}_{s,i}\in\mathbb{R}^{T_{v}\times D_{v}}.

We first introduce an element-wise alignment term to reduce direct feature discrepancy between the real and synthesized views:

However, feature-level similarity is insufficient to ensure consistent structural relationships within the learned representations. Therefore, we further introduce a correlation alignment term. Let 𝐙r,i,𝐙s,i∈ℝTv×Dv\mathbf{Z}_{r,i},\mathbf{Z}_{s,i}\in\mathbb{R}^{T_{v}\times D_{v}} denote the normalized versions of 𝐗r,i\mathbf{X}_{r,i} and 𝐗s,i\mathbf{X}_{s,i}. Their correlation discrepancy is defined as

where Corr⁡(⋅)\mathrm{Corr}(\cdot) computes the correlation matrix and ∥⋅∥F\|\cdot\|_{F} denotes the Frobenius norm. This term enforces the real and synthesized views to share similar structural dependencies among latent dimensions, thereby improving semantic consistency under viewpoint changes.

The final multi-view consistency objective is defined as

where α∈[ref]\alpha\in[ref] controls the trade-off between structural consistency and feature-level alignment.

## III-B2 Representation Domain Alignment (RDA) Loss

To reduce the gap between real and simulated visual representations, we employ a contrastive objective to learn domain-invariant visual speech representations. Specifically, for each real sample 𝐱r,i\mathbf{x}_{r,i}, we select the corresponding synthesized sample 𝐱s,i\mathbf{x}_{s,i} generated from the same utterance with minimal viewpoint deviation as a positive pair. Negative samples are constructed from other utterances within the same mini-batch. This objective encourages the encoder to focus on speech-related motion patterns while suppressing domain-specific artifacts introduced by synthesized samples.

Formally, let f⁡(⋅)f(\cdot) be the embedding function, the visual embeddings are defined as 𝐗r,i=f⁡(𝐱r,i)\mathbf{X}_{r,i}=f(\mathbf{x}_{r,i}) and 𝐗s,i=f⁡(𝐱s,i)\mathbf{X}_{s,i}=f(\mathbf{x}_{s,i}), where 𝐗r,i,𝐗s,i∈ℝTv×Dv\mathbf{X}_{r,i},\mathbf{X}_{s,i}\in\mathbb{R}^{T_{v}\times D_{v}}. The similarity between two samples is defined using cosine similarity:

The representation domain alignment loss is formulated as:

where NN is the number of real–synthetic positive pairs, MM is the number of negative samples, τ\tau is a temperature parameter, and 𝐗n,j\mathbf{X}_{n,j} denotes the embedding of the jj-th negative sample.

Finally, the MVL encoder is trained by jointly optimizing the multi-view consistency loss LMVCL_{\mathrm{MVC}}, the representation domain alignment loss LRDAL_{\mathrm{RDA}}, and the masked prediction objective LMMPL_{\mathrm{MMP}}, which corresponds to the masked multimodal cluster prediction loss used in AV-HuBERT pretraining [ref]. The MVL objective is defined as:

where LMVLL_{\mathrm{MVL}} denotes the overall loss for training the MVL encoder, λMVC\lambda_{\mathrm{MVC}}, λRDA\lambda_{\mathrm{RDA}}, and λMMP\lambda_{\mathrm{MMP}} are weighting factors. The learned representations are denoted as 𝐗^v\hat{\mathbf{X}}_{v} and are used as the visual input of the Modality-Aware Module.

## III-C Modality-Aware Modeling

Based on the learned multi-view visual representation 𝐗^v\hat{\mathbf{X}}_{v}, we further consider how visual information should be integrated with the audio stream under realistic conditions. Since audio and visual modalities may be degraded by noise, occlusion, motion blur, and temporal misalignment, directly performing uniform multimodal fusion may introduce unreliable visual cues into the decoder. To alleviate this issue, we retain the Whisper-based audio representation as a stable acoustic foundation and introduce a modality-aware mechanism to regulate visual information injection according to modality quality and cross-modal synchrony.

As shown in Fig. 3, let 𝐗^a∈ℝB×Ta×Da\hat{\mathbf{X}}_{a}\in\mathbb{R}^{B\times T_{a}\times D_{a}} and 𝐗^v∈ℝB×Tv×Dv\hat{\mathbf{X}}_{v}\in\mathbb{R}^{B\times T_{v}\times D_{v}} denote the audio and visual representations extracted by the Whisper encoder and the MVL encoder, respectively.

## III-C1 Modality Quality-Aware

Visual modality reliability may vary significantly under realistic conditions due to occlusion, motion blur, and viewpoint changes. As a result, uniformly injecting visual features into the decoder may introduce unreliable visual cues and degrade recognition performance. To address this issue, we estimate a frame-level quality-aware gate from the visual representation to characterize its time-varying reliability during decoding.

We first apply a temporal convolution to 𝐗^v\hat{\mathbf{X}}_{v} to capture local contextual patterns:

Then, following a lightweight gating design, an intermediate representation is computed as

The modality quality gate gq​(t)∈[ref]g_{q}(t)\in[ref] is then obtained from the intermediate representation through a linear transformation followed by a sigmoid activation:

where σ⁡(⋅)\sigma(\cdot) denotes the sigmoid function.

## III-C2 Cross-Modal Synchrony-Aware

High-quality visual representations do not necessarily imply reliable cross-modal fusion, particularly under noisy conditions where audio and visual streams may become locally inconsistent. In such cases, excessive reliance on visual cues may introduce unreliable modality bias, especially for acoustically ambiguous or visually similar speech units. To alleviate this issue, we further model audio–visual synchrony to dynamically regulate the contribution of visual information according to the consistency between the two modalities.

Specifically, the audio and visual representations are projected into a shared synchrony embedding space [ref] through modality-specific projection networks, yielding 𝐄a=Proja​(𝐗^a)\mathbf{E}_{a}=\mathrm{Proj}_{a}(\hat{\mathbf{X}}_{a}) and 𝐄v=Projv​(𝐗^v)\mathbf{E}_{v}=\mathrm{Proj}_{v}(\hat{\mathbf{X}}_{v}), where Proja​(⋅)\mathrm{Proj}_{a}(\cdot) and Projv​(⋅)\mathrm{Proj}_{v}(\cdot) denote the audio and visual synchrony projection networks, respectively. The visual representations are temporally aligned with the audio representations within the visual projector. The two projectors then process the visual and audio features using lightweight temporal convolution followed by point-wise projection, mapping the two modalities into a comparable embedding space.

The learned embeddings capture cross-modal temporal consistency, where synchronized audio–visual representations yield smaller distances than inconsistent ones. Based on these embeddings, we estimate the synchrony between modalities using a local-window average ℓ2\ell_{2} distance:

where 𝐄a​(k),𝐄v​(k)∈ℝDs\mathbf{E}_{a}(k),\mathbf{E}_{v}(k)\in\mathbb{R}^{D_{s}} denote the audio and visual synchrony embeddings at time step kk, respectively. Here, TwT_{w} defines a small temporal window that provides local tolerance to slight audio–visual misalignment. The distance is converted into a synchrony-aware gate:

where γ>0\gamma>0 is a scaling constant. The gate gs​(t)g_{s}(t) is used for subsequent audio–visual feature fusion. In our experiments, we set γ=1\gamma=1, which normalizes gs​(t)g_{s}(t) to the range (0,1](0,1].

## III-C3 Modality-Aware Fusion

The quality-aware gate gq​(t)g_{q}(t) and the synchrony-aware gate gs​(t)g_{s}(t) are further integrated into a unified modality-aware gate gma​(t)g_{\mathrm{ma}}(t) to jointly model visual reliability and cross-modal consistency during decoding. This formulation enables adaptive visual information injection according to both visual reliability and cross-modal consistency. To place the two gates on a shared score scale, the logit function logit⁡(p)=log⁡p1−p\logit(p)=\log\frac{p}{1-p} is adopted [ref]. This transformation ensures that positive values increase the fused gating score, while negative values decrease it. The modality-aware gate is defined as [ref]:

where wqw_{q} and wsw_{s} are learnable scalars. They are initialized with small magnitudes and refined during training.

## III-D Gated Audio-Visual Fusion Decoder

Directly introducing visual features into a pretrained Whisper decoder may disturb the originally learned acoustic and linguistic representations, particularly when the visual modality becomes unreliable under varying conditions. To achieve more stable audio–visual fusion, we integrate the proposed modality-aware gating mechanism into a Whisper-based decoder [ref], where a gated visual cross-attention layer is inserted at the beginning of each decoder block to adaptively regulate visual information injection.

Specifically, the decoder hidden state is used as the query, and the visual representation from the MVL encoder is used as the key and value. The gated cross-attention layer is defined as follows, where 𝐡\mathbf{h} is the input to the decoder block, 𝐗^v\hat{\mathbf{X}}_{v} are the visual features, Attnv\mathrm{Attn}_{v} is multi-head cross-attention, and LN⁡(⋅)\mathrm{LN}(\cdot) denotes LayerNorm:

For the subsequent feed-forward branch, we keep a per-block learnable gate and apply 𝐡out=𝐡attn+gff⋅FFW⁡(LN⁡(𝐡attn))\mathbf{h}_{\mathrm{out}}=\mathbf{h}_{\mathrm{attn}}+g_{\mathrm{ff}}\cdot\mathrm{FFW}\!\big(\mathrm{LN}(\mathbf{h}_{\mathrm{attn}})\big), where FFW⁡(⋅)\mathrm{FFW}(\cdot) is an MLP and gffg_{\mathrm{ff}} is a learnable scalar gate bounded by tanh⁡(⋅)\tanh(\cdot) for stable scaling. All gating parameters are initialized to yield near-zero gated updates from the beginning.

## III-E Training Strategy

The proposed framework is trained in three stages. First, the MVL encoder is initialized from AV-HuBERT [ref] and pre-trained on multi-view visual data, as described in Section III-B2. Second, following [ref], all layers of the Whisper encoder are fine-tuned on audio-only data for domain adaptation. Third, with both the Whisper encoder and the MVL encoder frozen, the modality-aware module is optimized using a contrastive objective [ref]. Temporally aligned audio–visual segments are treated as positive pairs, while temporally shifted audio segments paired with the same visual input are treated as negative pairs. This objective encourages synchronized embeddings to be close and misaligned ones to be separated. The synchrony loss is defined as:

where TsT_{s} denotes the number of aligned time steps, yt∈{0,1}y_{t}\in\{0,1\} is a binary similarity indicator between the audio and visual inputs, and mm is a margin that controls the separation between aligned and misaligned pairs.

Given an input audio–visual pair, the decoder generates the target token sequence in an autoregressive manner conditioned on both audio and visual features. Let patt​(𝐬|𝐗^a,𝐗^v)p_{\mathrm{att}}(\mathbf{s}|\hat{\mathbf{X}}_{a},\hat{\mathbf{X}}_{v}) denote the attention-based posterior probability. The attention-based objective is defined as [ref]:

where 𝐬={s1,…,sL}\mathbf{s}=\{s_{1},\ldots,s_{L}\} denotes the target token sequence, and 𝐗^a\hat{\mathbf{X}}_{a} and 𝐗^v\hat{\mathbf{X}}_{v} represent the audio and visual representations extracted by the frozen encoders, respectively.

The training objective for audio-visual fusion is defined as

where LattL_{\mathrm{att}} is the primary attention-based recognition objective, and LsyncL_{\mathrm{sync}} is an auxiliary synchrony regularization term. λsync\lambda_{\mathrm{sync}} is a weighting factor, which is set to 0.1 in our experiments.

## III-F AISHELL8-RealScene Dataset

## III-F1 Dataset Description

Regarding prior audio-visual datasets [ref], open-source real-world corpora are still scarce, especially those with outdoor scenes. This makes it difficult to train and evaluate models under diverse real-world conditions. To address this issue, we collect and release AISHELL8-RealScene, a public multi-scenario, multi-view audio-visual speech corpus recorded in real-world scenes. It is designed to support research on speech and related tasks under realistic conditions and was collected by the database company [dataset]. The dataset contains 102.19 hours of synchronized audio and video from 171 speakers (foreground speakers).

As illustrated in Fig. 4(a) and (b), AISHELL8-RealScene is collected with a synchronized multi-device setup in natural environments with real-world background noise. In each session, mm foreground speakers (m=1​–​5m=1\text{--}5) either interact with an intelligent device or converse with other F-speakers, while nn background speakers (n=1​–​5n=1\text{--}5) stay behind them and introduce interference such as background speech, phone calls, walking, and queuing. This design creates realistic acoustic and visual disturbances while addressing privacy concerns. Near-field audio is recorded only for the F-speakers, while multi-channel far-field audio is also provided. To reduce cross-device asynchrony, all recording devices are synchronized before recording, and a prompt alignment sound is used for manual alignment during post-processing.

As illustrated in Fig. 4(c), AISHELL8-RealScene contains recordings from five locations: outside the office building, residential hall, hotel, park, and street. The dialogue topics are location-specific and reflect natural daily interactions. To cover diverse conversational settings and realistic interference, we define five permutation configurations (P1–P5) by varying the numbers of foreground and background speakers. Here, “interacts with an intelligent device” means that the main F-speaker faces the recording devices and speaks as if conversing with an intelligent device.

• Permutation 1 (P1): One F-speaker interacts with an intelligent device, while 1–2 B-speakers queue behind and generate interference.

Permutation 1 (P1): One F-speaker interacts with an intelligent device, while 1–2 B-speakers queue behind and generate interference.

• Permutation 2 (P2): Same as P1, but with 3–5 B-speakers.

Permutation 2 (P2): Same as P1, but with 3–5 B-speakers.

• Permutation 3 (P3): One F-speaker interacts with an intelligent device, with 3–5 B-speakers. One or two B-speakers queue behind the F-speaker, while the remaining B-speakers only introduce interference.

Permutation 3 (P3): One F-speaker interacts with an intelligent device, with 3–5 B-speakers. One or two B-speakers queue behind the F-speaker, while the remaining B-speakers only introduce interference.

• Permutation 4 (P4): Two F-speakers with 3–5 B-speakers, where the main F-speaker either interacts with the device or dialogues with the other F-speaker, while B-speakers follow the same protocol as in P3.

Permutation 4 (P4): Two F-speakers with 3–5 B-speakers, where the main F-speaker either interacts with the device or dialogues with the other F-speaker, while B-speakers follow the same protocol as in P3.

• Permutation 5 (P5): 3–5 F-speakers with 1–5 B-speakers, maintaining the same setting as in P4.

Permutation 5 (P5): 3–5 F-speakers with 1–5 B-speakers, maintaining the same setting as in P4.

As shown in Table I, we recorded multiple conversation groups at each location, and the speakers in each group are configured according to the permutation settings (P1–P5).

## C. LEAKAGE LOG
- ...AISHELL... -> [dataset] | L1 | Method

## E. LEAKAGE COUNTS
L1:1 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:1
SHA256: e62de136fd5e2f448963eace0667ce550c10ec37ceda4bbeb7f616a0866fa788
