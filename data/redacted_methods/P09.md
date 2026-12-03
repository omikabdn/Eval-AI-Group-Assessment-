# Paper ID: D2-P09
Domain: Domain 2
Source: LLM_selected_5_merged.html

Method start: 3 Method
Method end (excluded from here): 4 Experimental Results

## B. REDACTED METHOD TEXT

## 3 Method

Our objective is to learn a neural network that remains robust under changing environmental conditions. To achieve this, we propose the proposed method, a physics-guided SELD approach that leverages the free-field model to learn room-robust representations for SELD. Our approach is composed of two main components: (i) a Physics-Guided Knowledge Distillation (PGKD) method described in Section 3.1 and illustrated in Fig. 2; and (ii) a training strategy that exploits the free-field model as a training objective, detailed in Section 3.2.

## 3.1 Physics-Guided Knowledge Distillation (PGKD)

In order to provide room-independent features, we propose Physics-Guided Knowledge Distillation (PGKD) by utilizing the free-field array response from (2). This concept builds on the physics-guided approach [ref], in which physical knowledge is infused into the model through the generation of training data. In our work, we extend this idea by using it to regulate the model’s intermediate representations via knowledge distillation (KD) [ref] and by embedding this information directly into the model.

Specifically, we are given an acoustic scene dataset 𝒟R​I​R={𝐇n,𝒔n,𝒴n}n=1N\mathcal{D}_{RIR}=\{\mathbf{H}_{n},\bm{s}_{n},\mathcal{Y}_{n}\}_{n=1}^{N}, where each sample contains room impulse responses (RIR) 𝐇n\mathbf{H}_{n}, 𝒔\bm{s} source signals, and labels 𝒴\mathcal{Y} which contain class labels, temporal activity, and DOAs. Using the dataset 𝒟R​I​R\mathcal{D}_{RIR} with the free-field signal modeling in (2), we construct a pair of inputs, 𝒙r​e​v\bm{x}_{rev} and 𝒙f​f\bm{x}_{ff}, which represent the array responses of the same sources in a reverberant environment and in free field, respectively. Since each pair (𝒙r​e​v\bm{x}_{rev}, 𝒙f​f\bm{x}_{ff}) shares the same source signals, event activity, and spatial configuration, but differs in acoustic propagation conditions, the free-field representation provides a room-independent target for the corresponding reverberant input.

After constructing these sample pairs, we define the teacher and student models. Let 𝒇l\bm{f}_{l} denote the ll-th feature representation of the network to be trained for robust SELD (student), parameterized by Ω\Omega. Similarly, let 𝒈l\bm{g}_{l} denote the corresponding representation extracted from a teacher model, parameterized by Ωg\Omega_{g}, which shares the same architecture as the student and is pretrained on 𝒟G\mathcal{D}_{G}, a large-scale free-field dataset. 𝒟G\mathcal{D}_{G} is synthesized from (2) using sources 𝒔\bm{s} across all directions. The teacher provides reference representations that guide the learning of the student. Specifically, we encourage the student to align these representations from reverberant inputs by introducing a feature-level distillation objective based on cosine similarity:

where 𝐖\mathbf{W} is a projection matrix. 𝐖\mathbf{W} corrects feature misalignment between teacher and student [ref], whose latent coordinate systems may differ due to being optimized independently under different acoustic conditions, and is discarded at inference. Feature alignment is performed on the backbone output, immediately before the prediction head. At this level, the representations encode higher-level semantic and spatial information and are less dominated by low-level acoustic variations. The teacher parameters Ωg\Omega_{g} remain frozen during this phase, and 𝒛f​f\bm{z}_{ff} is kept detached. Minimizing ℒPGKD\mathcal{L}_{\mathrm{PGKD}} encourages the student to produce representations that are consistent with those obtained under free-field conditions, thus reducing the sensitivity to room-dependent reverberation while retaining information relevant to SELD. In Fig. 1, we present a t-SNE [ref] visualization of the feature representations under the PGKD loss, showing that the baseline model learns distinctly different features, whereas PGKD encourages the features to be closer to those of the free-field conditions.

## 3.2 Training Strategy

Free-Field Acoustic Model PreprocessingBackboneHead𝒙f​f\bm{x}_{ff}𝒛f​f\bm{z}_{ff}𝒟R​I​R\mathcal{D}_{RIR}PreprocessingBackboneHeadSources andDOA labels𝒙r​e​v\bm{x}_{rev}𝒛r​e​v\bm{z}_{rev}ℒSELD\mathcal{L}_{\mathrm{SELD}}ℒPGKD\mathcal{L}_{\mathrm{PGKD}}Free-Field TeacherReverberant Student

To further enhance the model’s capabilities, we also employ physics-guided training using the free-field model. We adopt the multi-activity Cartesian coordinate direction-of-arrival (multi-ACCDOA) [ref] with 3 tracks, utilizing the auxiliary duplicating permutation invariant training (PIT) [ref] framework with the mean squared loss as the task loss function. Then, the student is trained on 𝒟R​I​R\mathcal{D}_{{RIR}} using PGKD. Each training sample contains a paired reverberant input 𝒙r​e​v\bm{x}_{{rev}} and free-field input 𝒙f​f\bm{x}_{{ff}}; the frozen teacher processes 𝒙f​f\bm{x}_{{ff}}, while the student input is selected probabilistically following a curriculum learning strategy. This strategy gradually shifts the student’s inputs from exclusively 𝒙f​f\bm{x}_{{ff}} to exclusively 𝒙r​e​v\bm{x}_{{rev}}, enabling the model to first learn under controlled acoustic conditions and then progressively adapt to realistic reverberant recordings. Note that the student never directly observes 𝒟G\mathcal{D}_{G}; knowledge from the teacher is transferred solely through the feature-level regularization term. The general objective for training the student is given by

where ℒSELD\mathcal{L}_{\mathrm{SELD}} is the standard SELD loss and λ\lambda is the distillation weight, and both losses are computed frame-wise and averaged over time.

## C. LEAKAGE LOG


## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:0
SHA256: b162d177569e63ca0231b611f83610e87bb6c8bd296e5a2f9b59e44938b1afb2
