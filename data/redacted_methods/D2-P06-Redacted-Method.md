# Paper ID: D2-P06
Domain: Domain 2
Source:LLM_selected_5_merged.html

Method start: 3 Methodology
Method end (excluded from here): 3.3 Stage II: Metadata-conditioned TTS synthesis

## B. REDACTED METHOD TEXT

## 3 Methodology

We propose a three-stage pipeline for creating synthetic multi-speaker conversational audio for the proposed method augmentation: (i) LLM-based scenario and dialogue generation, (ii) metadata-conditioned TTS synthesis, and (iii) speaker-aware conversation simulation. Although we instantiate the pipeline for Hungarian, the stages can be transferred to other settings when comparable language resources are available.

## 3.1 Problem setup and notation

Let 𝒟real={(xi,yi)}i=1N\mathcal{D}_{\mathrm{real}}=\{(x_{i},y_{i})\}_{i=1}^{N} denote the original the proposed method the proposed method set, where xix_{i} is an audio segment and yiy_{i} is its transcript. Our goal is to construct a synthetic conversational set 𝒟syn={(x~k,y~k)}k=1K\mathcal{D}_{\mathrm{syn}}=\{(\tilde{x}_{k},\tilde{y}_{k})\}_{k=1}^{K} and train on the union

We optimize the average loss over the combined real and synthetic data.

## 3.2 Stage I: LLM-based scenario and dialogue generation

Following the strong text generation capabilities of modern LLMs [ref], we use a two-step prompting protocol.

For each intended synthetic conversation k∈{1,…,K}k\in\{1,\ldots,K\}, we generate a scenario

where tkt_{k} is the topic and mk,jm_{k,j} is metadata for speaker jj. In our setting, each metadata tuple is

the proposed method age aa, gender gg, occupation oo, and conversational role rr.

To improve diversity and realism, the prompts encourage topic diversity across samples, a preference for autobiographical or experiential discussion, avoidance of overly broad or overly niche topics, and realistic variation in ages and occupations.

Conditioned on ckc_{k}, we generate a turn-level dialogue

where uk,tu_{k,t} is the text at turn tt and zk,t∈{1,…,Sk}z_{k,t}\in\{1,\ldots,S_{k}\} is the active speaker index. We use a fixed exemplar dialogue in the prompt to stabilize style and expected turn structure. Generated outputs are filtered by basic quality checks (valid speaker tags, non-empty turns, correct formatting).

## C. LEAKAGE LOG


## E. LEAKAGE COUNTS
L1:0 L2:0 L3:0 L4:0 L5:0 L6:0 L7:0 L8:0 TOTAL:0
SHA256: 9030ed786cf4c14fa05de8ca4ba8bd50470528d6220d625718b43d2b7db2c7cb
