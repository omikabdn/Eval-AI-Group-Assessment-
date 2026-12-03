# Paper ID: D2-P10
Domain: Domain 2
Source: LLM_selected_5_merged.html

Method start: II-B Overview of the Proposed Method
Method end (excluded from here): IV Experimental Settings

## B. REDACTED METHOD TEXT

## II-B Overview of the Proposed Method

As illustrated in Fig. 2, the proposed method predicts global and harmonic gains and their fusion weights from ERB features. After expansion to the original frequency grid, the global gain modulates the noisy magnitude, while the harmonic gain contributes only at selected locations. Their weighted sum yields the compensated magnitude. A compact network then estimates the synthesis phase from this magnitude, noisy phase, and a deterministic magnitude-derived cue. The estimated phase and compensated magnitude form the enhanced complex spectrum in (3).

Temporal processing is designed around masked attention and convolutional context from past frames, while frequency processing operates within each frame. End-to-end causality also depends on normalization, temporal aggregation, and STFT/ISTFT buffering. The present evaluation establishes objective enhancement scores and reported computational costs; streaming behavior and latency remain to be validated at the implementation level.

## III HC-AINet Framework

The framework first compresses the frequency representation for gain prediction, then applies harmonic compensation and reconstructs the waveform on the original frequency grid. The following subsections describe these stages and the joint training objective.

## III-A Auditory-Inspired Subband Representation

A fixed triangular ERB filterbank reduces the input to the gain predictor from FF linear-frequency bins to KERBK_{\mathrm{ERB}} subbands. The compact model uses KERB=32K_{\mathrm{ERB}}=32, and a 64-band configuration evaluates the effect of finer subband resolution. Let WERB∈ℝ≥0KERB×FW_{\mathrm{ERB}}\in\mathbb{R}_{\geq 0}^{K_{\mathrm{ERB}}\times F} denote the filterbank matrix. The feature at band kk and frame tt is

Filter centers are uniformly spaced on the ERB scale and mapped to the linear-frequency grid. The resulting nonuniform bands allocate finer frequency resolution to lower frequencies while reducing the dimension presented to the gain network.

The network outputs are expanded to the original frequency grid before application to the noisy spectrum. For a predicted subband gain or fusion weight QQ, the expansion is

This operation expands predicted gains and weights; it is not an inverse of the dimension-reducing analysis. Applying the expanded controls to the retained noisy magnitude preserves access to individual frequency bins, where the harmonic-location map supplies finer selectivity.

## III-B Auditory-Inspired Gain Network

AINet is the ERB-domain gain predictor within the complete the proposed method system. It comprises an encoder, stacked TFP modules, and a four-head decoder (Fig. 3). The encoder extracts subband features, the TFP modules model temporal and frequency dependencies, and the decoder predicts the gains and fusion weights used for magnitude reconstruction.

## III-B1 Encoder

The encoder extracts compact subband features through pointwise and depthwise operations. Given E∈ℝB×1×T×KERBE\in\mathbb{R}^{B\times 1\times T\times K_{\mathrm{ERB}}}, where BB is the batch size, the initial projection applies a pointwise convolution, batch normalization, and PReLU:

Here, BN denotes batch normalization and σ\sigma denotes PReLU. Inverted-residual units then refine the features [ref]. Each unit uses pointwise expansion, depthwise convolution, and pointwise projection:

Here, ρ\rho is ReLU6, DW denotes depthwise convolution, and PW↑\operatorname{PW}^{\uparrow} and PW↓\operatorname{PW}^{\downarrow} denote pointwise expansion and projection. When dimensions agree, residual addition gives Fl=Fl−1+F~lF_{l}=F_{l-1}+\widetilde{F}_{l}. Four units are followed by frequency downsampling:

The stride (1,2)(1,2) reduces the frequency dimension while preserving temporal resolution. The output is Fe∈ℝB×C×T×F′F_{e}\in\mathbb{R}^{B\times C\times T\times F^{\prime}}, where CC is the channel count and F′F^{\prime} is the reduced subband dimension.

## III-B2 Temporal–Frequency Perception

Each TFP module models temporal context and spectral relationships in the compressed representation. Following the separate treatment of time and frequency in [ref], it applies a temporal Conformer followed by two sequential frequency-axis PFG modules. Gated convolutions provide frequency modeling without joint attention over all time–frequency locations.

Temporal processing treats the features at each reduced frequency location as a sequence. An outer residual connection adds the Conformer output to the input:

The Conformer combines self-attention, convolution, and feed-forward operations [ref]. A temporal mask is intended to prevent attention to future frames. The outer residual connection above supplements the residual paths within the Conformer.

The output is rearranged for frequency processing within each frame:

Each PFG module uses three parallel depthwise convolutions to capture spectral patterns at different frequency scales:

Frequency-axis average pooling produces a frame-level descriptor. A pointwise projection and softmax then determine the convolution-branch weights:

Here, GAPf\operatorname{GAP}_{f} denotes frequency-axis pooling and PW denotes pointwise projection. The weights are broadcast along frequency to combine the branch outputs. Pointwise projection and residual addition give

Two PFG modules are applied consecutively, and the output is returned to the original feature layout:

The branches within a PFG module operate in parallel, and the two PFG modules operate sequentially. For a fixed channel count and fixed kernel widths, the frequency-convolution cost grows linearly with F′F^{\prime}. The total workload also includes temporal attention.

## III-B3 Decoder and Output Heads

The decoder maps the contextualized features to subband gains and fusion weights. Inverted-residual units refine the TFP output, and a transposed convolution restores the subband resolution:

Here, IN denotes instance normalization. The output is divided into four heads, each followed by an independent learnable sigmoid:

The outputs GgG_{g} and GhG_{h} are the global and harmonic gains, respectively, and AgA_{g} and AhA_{h} weight their contributions. The four heads use independent activations, so the fusion weights are not constrained to sum to one.

All four outputs are expanded using (5):

The global estimate is obtained by multiplying the expanded global gain with the noisy magnitude:

where ⊙\odot denotes element-wise multiplication.

## III-C Harmonic Compensation and Reconstruction

Harmonic compensation increases spectral selectivity by adding a location-dependent contribution to the global magnitude estimate (Fig. 4). A fixed prior identifies candidate harmonic bins, and learned gains and fusion weights determine their contribution. The fused magnitude then conditions waveform reconstruction.

## III-C1 Harmonic-Location Estimation

Following the harmonic-integral principle in [ref], we project the noisy log magnitude onto fixed harmonic templates to identify candidate locations. Let JJ denote the number of templates and 𝐈hc∈ℝJ×F\mathbf{I}_{\rm hc}\in\mathbb{R}^{J\times F} the harmonic integral matrix. The template scores are

Here, ϵ>0\epsilon>0 provides numerical stability. For each frame, the KhK_{h} highest-scoring template indices are selected:

The current and preceding candidates are then combined using a temporal aggregation operator:

A fixed lookup table maps the aggregated template indices to a binary harmonic-location map Hloc∈{0,1}F×TH_{\rm loc}\in\{0,1\}^{F\times T}. The compact model uses Kh=1K_{h}=1. This procedure supplies pitch-related location information without a separate pYIN estimator or speech/voicing gate.

## III-C2 Harmonic Magnitude Compensation

The expanded harmonic gain is applied to the noisy magnitude at locations selected by HlocH_{\rm loc}. Its contribution is combined with the global estimate using the predicted fusion weights:

Substituting (23) into (28) gives an equivalent expression in terms of an effective gain:

The first term of GeffG_{\rm eff} controls the broader spectral envelope, while the second adds a contribution at candidate harmonic locations. At unselected bins, only the global branch contributes. The location map thus introduces within-band selectivity even though the gains are predicted in the compact ERB domain. Because the effective gain multiplies the input magnitude, compensation redistributes attenuation or amplification of existing spectral energy rather than generating missing harmonics independently.

## III-C3 Reconstruction from the Compensated Magnitude

The reconstruction stage estimates synthesis phase from the compensated magnitude. A deterministic minimum-phase cue, ϕmin\phi_{\min}, provides a magnitude-derived reference through spectral factorization, without linear-prediction coefficients. The network uses this cue as auxiliary information; the cue itself is not assumed to equal clean-speech phase.

For an even FFT length NN and F=N/2+1F=N/2+1, define the compensated log magnitude as

We first extend the one-sided log magnitude to an even full spectrum:

The inverse Fourier transform yields the real cepstrum. A minimum-phase lifter retains the terms at q=0q=0 and q=N/2q=N/2, doubles those at 1≤q<N/21\leq q<N/2, and sets the remaining terms to zero:

Using the forward-DFT convention exp(−j2πfq/N)\exp(-j2\pi fq/N), the imaginary part of the transformed liftered cepstrum gives the phase cue:

The first FF bins correspond to the one-sided STFT. This calculation is performed independently for each frame, so the cue does not enforce phase continuity across frames or STFT consistency.

The cue, noisy phase, and compensated log magnitude form the input to the reconstruction network:

A compact convolutional network predicts two coordinates that determine the synthesis phase:

The estimated phase is obtained from the two coordinates using

The coordinates RR and II specify phase direction. The synthesis magnitude is supplied by the fused global and harmonic branches, without a separate magnitude prediction in the reconstruction stage. Equation (3) combines this magnitude with the estimated phase before inverse STFT.

## III-D Training Objective

Training jointly supervises the global estimate, harmonic contribution, compensated magnitude, and reconstructed signal. The magnitude losses are

The harmonic target uses the same noisy-input location map as the forward pass. It therefore supervises the magnitude at selected bins without supplying oracle harmonic locations from clean speech. Because the fixed prior is computed directly from the noisy input, no gradient through hard template selection is required.

For the reconstruction stage, phase errors are measured with a wrapped angular distance:

Let Δf\Delta_{f} and Δt\Delta_{t} denote differences between adjacent frequency bins and adjacent frames, respectively, and let ⟨⋅⟩\langle\cdot\rangle denote the mean over valid entries. The instantaneous-phase (IP), group-delay (GD), and instantaneous-angular-frequency (IAF) losses are defined as

Here, ϕ=∠​S\phi=\angle S is the clean phase and Lpha=LIP+LGD+LIAFL_{\rm pha}=L_{\rm IP}+L_{\rm GD}+L_{\rm IAF}. The wrapped distance treats phases separated by integer multiples of 2​π2\pi as equivalent. These terms supervise reconstruction across the evaluated spectrum; they are not restricted to the harmonic bins selected by HlocH_{\rm loc}.

Complex-spectrum and waveform losses supervise the reconstructed signal:

A MetricGAN-style discriminator adds a quality-oriented training signal [ref]:

The discriminator is trained using a unit target for clean–clean magnitude pairs and a PESQ-derived target for clean–enhanced pairs. It is used only during training and adds no inference-time computation.

The final objective is obtained by weighting and summing the individual losses:

## C. LEAKAGE LOG
- mAP -> [metric] (kept only if loss definition; otherwise redacted) | L3 | Method
- mAP -> [metric] (kept only if loss definition; otherwise redacted) | L3 | Method
- mAP -> [metric] (kept only if loss definition; otherwise redacted) | L3 | Method
- mAP -> [metric] (kept only if loss definition; otherwise redacted) | L3 | Method

## E. LEAKAGE COUNTS
L1:0 L2:0 L3:4 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:4
SHA256: 4a09c9259bfdedd7a422c3bea1c5a42b04c8cdea42186ce11f06c1208924c127
