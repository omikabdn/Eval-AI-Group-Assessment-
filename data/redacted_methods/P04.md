# Paper ID: D1-P04
Domain: Domain 1
Source: Vision_selected_5_merged.html

Method start: 3 Proposed Method
Method end (excluded from here): 4 Experiments

## B. REDACTED METHOD TEXT

## 3 Proposed Method

As discussed in the previous section, our main objective is to develop a high-performing visible-to-thermal face recognition model. To achieve this, we require paired visible–thermal data for training the cross-spectral face recognition (CFR) model. Our approach consists of three tightly coupled stages. First, we train a diffusion-based visible-to-thermal translation model using a small paired visible–thermal dataset. Second, we apply the trained translation model to large-scale real or synthetic visible face datasets, generating a synthetic thermal counterpart for each visible image and thereby constructing paired visible–synthetic thermal training data. Finally, we fine-tune a face recognition model on this synthetic paired data so that visible and thermal samples of the same identity are aligned in the feature space. The resulting model is then benchmarked for cross-spectral recognition against baseline models and models trained using real paired data, and its generalization is further assessed on an unseen thermal database. The overall framework is shown in Fig. 1. The details of each stage are elaborated in this section.

## 3.1 Diffusion Model

The first stage trains a visible-to-thermal generator using a limited set of real paired visible–thermal images. The trained generator is then applied to large-scale visible face datasets to synthesize thermal counterparts in the second stage, constructing paired visible–synthetic thermal data for CFR adaptation.

Our objective in the first stage is to learn a visible-to-thermal translation model that can generate a thermal-like counterpart for an arbitrary visible face image while retaining the source image’s facial geometry, pose, and identity-relevant information. We formulate this as an image-editing problem and build on Qwen-Image-Edit [Prior work [ref]Wu, Li, Zhou, Lin, Gao, Yan, ming Yin, Bai, Xu, Chen, Chen, Tang, Zhang, Wang, Yang, Yu, Cheng, Liu, Li, Zhang, Meng, Wei, Ni, Chen, Cao, Peng, Qu, Wu, Wang, Yu, Wen, Feng, Xu, Wang, Zhang, Zhu, Wu, Cai, and Liu], a large-scale editing model based on a Multimodal Diffusion Transformer (MMDiT). The model couples a Qwen2.5-VL multimodal encoder that extracts high-level semantic conditioning with a variational autoencoder (VAE) that provides low-level appearance features, and is trained with a flow-matching objective in the VAE latent space.

Let x0=ℰ⁡(IT)x_{0}=\mathcal{E}(I_{T}) denote the latent of the target thermal image obtained from the VAE encoder, and let x1∼𝒩⁡(0,I)x_{1}\sim\mathcal{N}(0,I) be a sampled noise vector. Following the rectified-flow formulation of Qwen-Image [Prior work [ref]Wu, Li, Zhou, Lin, Gao, Yan, ming Yin, Bai, Xu, Chen, Chen, Tang, Zhang, Wang, Yang, Yu, Cheng, Liu, Li, Zhang, Meng, Wei, Ni, Chen, Cao, Peng, Qu, Wu, Wang, Yu, Wen, Feng, Xu, Wang, Zhang, Zhu, Wu, Cai, and Liu], for each training sample a timestep t∈[ref]t\in[ref] is sampled from a logit-normal distribution, and the intermediate latent and its target velocity are defined as

respectively. Given the user input SS, which comprises a text prompt combined with an image, the multimodal encoder ϕ\phi (Qwen2.5-VL) is used to obtain the guidance latent h=ϕ⁡(S)h=\phi(S). Then, the transformer vθv_{\theta} is trained to predict the target velocity, and over a mini-batch of size BB, the flow-matching loss is given by

where, for each sample ii in the batch, xtix_{t}^{i} is the noised latent obtained by interpolating between the target latent x0ix_{0}^{i} and the sampled noise x1ix_{1}^{i} at timestep tit_{i}, and hi=ϕ⁡(Si)h_{i}=\phi(S_{i}) is the conditioning embedding extracted by the multimodal encoder.

For editing, the source image is encoded through both pathways and jointly fed into the transformer as conditioning signals. This conditioning allows for the structure and layout of the original image to be preserved while appearance can be modified, which is well suited to our task of visible-to-thermal translation where the facial geometry and pose of the input must be retained and only the imaging modality should change.

Low Rank Adaptation: Fully fine-tuning a 20B-parameter editing model on a small paired dataset is prone to overfitting, so we adapt it with Low-Rank Adaptation (LoRA) [Prior work [ref]Hu, Shen, Wallis, Allen-Zhu, Li, Wang, and Chen]. We insert trainable low-rank updates into the attention projections and the MLP and modulation layers of both the image and text streams of the MMDiT, while keeping the VAE and Qwen2.5-VL encoder frozen. This restricts adaptation to a small fraction of the backbone, preserving the generative capabilities of the pretrained model while making fine-tuning feasible on our limited data.

Identity Preservation: In addition to the standard losses used in Qwen-Edit, we introduce an identity-preservation loss that encourages generated images to retain the subject identity. Since our model performs RGB-to-thermal translation, enforcing identity preservation ideally requires a face recognition model that is robust across the visible-thermal domain gap. However, such a model is not available in our current setup; developing such a robust cross-spectral FR model is itself the goal of this work.

Instead, we use a proxy identity loss computed within the thermal modality. Specifically, during training, we reconstruct the predicted clean thermal image from the noisy latent and velocity prediction at low-noise timesteps, decode it through the VAE, and compare it with the corresponding ground-truth thermal image of the same subject. The comparison is performed in the feature space of a frozen lightweight EdgeFace-Base model [Prior work [ref]George, Ecabert, Shahreza, Kotwal, and Marcel], using a cosine-distance loss between the two identity embeddings. This loss is applied only when the noise level is sufficiently low, so that the reconstructed image is meaningful, and is added to the standard flow-matching loss as a weighted auxiliary objective. This design is motivated by the observation that thermal images of the same identity form well-separated clusters within the thermal modality [Prior work [ref]George, Mohammadi, and Marcel, Prior work [ref]George, Ecabert, Shahreza, Kotwal, and Marcel]. Although EdgeFace was originally trained on visible images, we use it only as a weak identity regularizer within paired thermal supervision.

where I^T\hat{I}_{T} denotes the generated thermal image, ITI_{T} is the corresponding ground-truth thermal image, and f⁡(⋅)f(\cdot) represents the feature embedding extracted by the frozen EdgeFace-Base network.

The final training loss combines both terms:

where ℒflow\mathcal{L}_{\mathrm{flow}} denotes the standard flow-matching loss used by Qwen-Edit, and λid\lambda_{\mathrm{id}} controls the contribution of the identity-preservation term. λid\lambda_{\mathrm{id}} is set to 0.10.1 in our experiments.

## 3.2 PACT: Preservation-Aware Cross-Spectral Tuning

In the third stage, we fine-tune face recognition models using paired visible–thermal data. This paired data can be either real or synthetically generated. However, directly training with paired data may not be optimal for maximizing cross-modal performance, since the model must reduce the visible–thermal modality gap without destroying the identity-discriminative structure learned from large-scale visible-spectrum pretraining. Instead of training a cross-spectral face recognition model from scratch, we start from a lightweight EdgeFace [Prior work [ref]George, Ecabert, Shahreza, Kotwal, and Marcel] backbone pretrained on a large-scale RGB face dataset.

We propose PACT (Preservation-Aware Cross-Spectral Tuning), a cross-modal adaptation strategy that aligns visible and thermal embeddings while regularizing them with the pretrained visible-domain representation. PACT combines a symmetric thermal–visible contrastive loss with a visible-domain preservation loss computed against a frozen copy of the original pretrained model.

PACT shares the use of cross-modal alignment and frozen-teacher preservation with prior lightweight adaptation methods such as xEdgeFace [George and Marcel(2025b), George and Marcel(2026)]. Whereas pairwise objectives optimize each anchor primarily against one paired counterpart, PACT assigns positive probability mass to every opposite-modality sample of the same identity in the mini-batch and jointly optimizes thermal-to-visible and visible-to-thermal retrieval. The preservation term separately limits drift from the pretrained visible-domain representation.

Let fθ​(⋅)f_{\theta}(\cdot) denote the pretrained EdgeFace encoder (it can be any FR model). Given a paired thermal and visible sample (xit,xiv,yi)(x_{i}^{t},x_{i}^{v},y_{i}), where yiy_{i} denotes its subject identity, we extract ℓ2\ell_{2}-normalized feature embeddings as

To adapt the pretrained RGB representation to the cross-modal setting, we optimize a combination of complementary objectives. First, a symmetric, identity-aware, multi-positive cross-modal InfoNCE loss [Prior work [ref]Oord, Li, and Vinyals, Prior work [ref]Miech, Alayrac, Smaira, Laptev, Sivic, and Zisserman] encourages the model to assign high similarity to visible and thermal samples belonging to the same subject while assigning lower similarity to samples from different subjects.

For a mini-batch of size BB, we define the scaled similarity between a thermal anchor and a visible candidate as

where τ\tau is a temperature hyperparameter.

For each anchor ii, let

denote the set of visible or thermal samples in the mini-batch that share the anchor’s identity. The paired sample is always included because i∈𝒫⁡(i)i\in\mathcal{P}(i). When multiple samples of the same subject occur in a mini-batch, they are all treated as positives.

The directional contrastive terms are then given by

The symmetric contrastive loss is defined as their average:

The two terms correspond to thermal-to-visible and visible-to-thermal matching, respectively.

This objective maximizes the total cross-modal similarity mass assigned to same-identity candidates in the mini-batch while reducing the mass assigned to candidates belonging to different identities.

To mitigate catastrophic forgetting, PACT retains a frozen copy of the pretrained model fθ0f_{\theta_{0}} and encourages consistency between the adapted and original visible-image embeddings through a visible-domain preservation loss:

where 𝐳i,teacherv\mathbf{z}_{i,\mathrm{teacher}}^{v} denotes the embedding produced by the frozen teacher network. This regularization is designed to discourage catastrophic forgetting relative to the frozen teacher, helping retain the discriminative structure obtained during large-scale RGB pretraining while making it possible to adapt to the thermal domain. The overall PACT objective is the weighted sum:

where λNCE\lambda_{\mathrm{NCE}} and λpreserve\lambda_{\mathrm{preserve}} balance cross-modal alignment against visible-domain preservation.

## 3.3 Implementation Details

The visible-to-thermal generator model is adapted from Qwen-Image-Edit-2511 using LoRA fine-tuning. Each training sample is a spatially aligned (visible, thermal) pair from the training set of the MCXFace VIS–THERMAL protocol. The visible image is provided as the editing condition and the thermal image as the generation target. Images are cropped and resized to 112×112112\times 112. We fine-tune only the DiT component with LoRA rank 32, while using the pretrained Qwen2.5-VL text encoder and VAE. LoRA adapters are inserted into the attention projections, output projections, and selected image/text MLP and modulation layers. The model is trained for 20 epochs with a learning rate of 1×10−41\times 10^{-4}. Training is performed on an NVIDIA H100 GPU. During synthetic data generation, we use 20 denoising steps per image; generating one 112×112112\times 112 thermal image takes approximately 10 seconds on the H100 GPU. Some sample images are shown in Fig. 2.

After training the visible-to-thermal translation model, we use CASIA-WebFace as the source of visible face images for large-scale synthetic data generation. Specifically, we sample up to 1000 identities with 20 images per identity and transform each visible image using the trained diffusion model. This produces paired visible–synthetic thermal datasets, referred to as CASIA-Synthetic-Thermal (Fig. 3) in the following sections, for cross-modal face recognition training. In addition, we use synthetic visible face images from Digi2Real as RGB inputs to generate corresponding thermal images, resulting in a fully synthetic paired dataset of 1000 identities referred to as Digi2Real-Synthetic-Thermal (Fig. 4).

For the CFR adaptation stage, we fine-tune the pretrained EdgeFace-Base model using paired visible-synthetic thermal images generated by the proposed diffusion pipeline. Training is implemented in PyTorch using AdamW with a learning rate of 1×10−51\times 10^{-5}, batch size 128, and 20 epochs. Mini-batches are constructed by randomly shuffling paired samples. When multiple samples from the same identity occur in a batch, all corresponding cross-modal entries are treated as positives; otherwise, the objective reduces to the single-positive case. We optimize the weighted objective in Eq. 11. We fix λNCE=λpreserve=1\lambda_{\mathrm{NCE}}=\lambda_{\mathrm{preserve}}=1 a priori (equal weighting, as both losses act on normalized cosine similarities); Table 3 presents a post-hoc sensitivity analysis. The temperature τ=0.07\tau=0.07 and the identity-loss weight λid=0.1\lambda_{\mathrm{id}}=0.1 follow common practice and were fixed a priori. The 1,0001{,}000-identity setting follows the available generation budget; Table 3 retrospectively examines sensitivity to overall training scale. All CFR adaptation experiments are trained on an NVIDIA RTX 3090 GPU. At inference time, only the adapted EdgeFace model is used, requiring a single forward pass without any image-translation module.

## C. LEAKAGE LOG


## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:0
SHA256: 64719d41d72b922c58eabf406370eaa91579c29d5cb30e3cdd2c905e9488c9f7
