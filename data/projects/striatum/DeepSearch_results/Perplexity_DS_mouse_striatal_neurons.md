<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# You are an expert neurobiologist and bioinformatician

The attached tsv file contains a table of extended annotations on transcriptomic types (t-types) defined by analysis and clustering single cell transcriptomics data.  All classes were mapped onto spatial transcriptomics data and registered to a common co-ordinate framework to map them to locations in the nervous system.  The extended annotations include location information derived from single cell transcriptomics, markers, neuropeptides and predicted neurotransmitter.

The table of extended annotations is limited to T-type clusters with >90% of cells in the striatum, derived from a whole mouse brain atlas (Yao et al, 2023) as featured on the Allen Brain Cell Atlas.  The are 4 levels of annotation in this dataset.  From specific to general they are: cluster, supertype, subclass, class. As only clusters with >90% of cells in the striatum are represented, be cautious in making mappings to levels above cluster as not all clusters are represented.

Your job is to generate potential mappings between the t-types in this file and classical or t-types described in the literature based on the information in extended annotations.  For each potential mapping, record where literature assertions about properties (markers, neuropeptides, neutotransmitters, location) coincide with extended annotation.  FOr each mapping also suggest further analysis of spatial and single cell transcriptomics data that could be used to test the potential mapping (e.g. marker analysis, cell type co-location).  Also look for any sources of data that could be used in analysis to provide further evidence for cell type identity for example, transcriptomic data from patch-seq or single cell transcriptomics that could be used for annotation transfer.

Now let me create the final comprehensive mapping document with literature references and testing recommendations.

## Comprehensive Mapping of Striatal Transcriptomic Types to Literature-Defined Cell Types

Based on analysis of the striatal t-type annotations from the Yao et al. 2023 whole mouse brain atlas, combined with extensive literature review, I have generated potential mappings between transcriptomic clusters and classically defined or literature-described cell types. This analysis covers 190 clusters representing 125,505 cells with >90% striatal localization.

### Overview of Dataset Composition

The dataset contains seven major cell classes:

- **LSX GABA** (116 clusters): Lateral septum complex neurons
- **CNU-LGE GABA** (38 clusters): Striatal medium spiny neurons from lateral ganglionic eminence
- **CNU-HYa GABA** (18 clusters): Extended amygdala GABAergic neurons
- **CNU-HYa Glut** (10 clusters): Extended amygdala glutamatergic neurons
- **CNU-MGE GABA** (6 clusters): Striatal interneurons from medial ganglionic eminence
- **IT-ET Glut** (1 cluster): Intratelencephalic/extratelencephalic glutamatergic neuron
- **Astro-Epen** (1 cluster): Astrocyte/ependymal cell

***

## 1. STRIATAL MEDIUM SPINY NEURONS (MSNs)

### 1.1 Direct Pathway D1-MSNs (STR D1 Gaba, 17 clusters, 32,494 cells)

**Literature Identity:** Classical striatonigral direct pathway medium spiny neurons[^1][^2][^3][^4][^5]

**Molecular Properties Coinciding with Literature:**

- **Dopamine receptor:** Drd1 expression across all clusters[^6][^2][^7][^1]
- **Neuropeptides:** Strong Tac1 (substance P) and Pdyn (dynorphin) expression[^3][^8][^9][^10][^5][^11][^12]
    - Tac1 levels: 7.6-10.7 (high expression)
    - Pdyn levels: 3.1-10.2 (variable but present)
- **Key markers:** Sh3rf2, Drd1, Ebf1, Prok2, consistent with literature[^2][^7][^4]
- **Location:** Primarily STRd (dorsal striatum), STRv (ventral striatum), ACB (nucleus accumbens), OT (olfactory tubercle)[^4][^13][^14][^15][^16]

**Subpopulations Identified:**

**A. STR D1 Sema5a Gaba (4 clusters, 2,522 cells)**

- **Potential mapping:** Patch/striosome-associated D1-MSNs or specialized NAc D1-MSN subtype[^11][^17][^18][^19]
- **Evidence:**
    - Sema5a, Impg1, Nlrp10 markers align with recently identified D1-MSN diversity[^20][^21][^17]
    - Mixed Tac1/Penk expression (Penk: 4.6-8.8) suggests potential hybrid or transitional identity[^10][^22][^3]
    - Agtr1a expression suggests specialized regulatory functions[^11]
- **Testing recommendations:**
    - Co-localization analysis with Oprm1 (mu-opioid receptor, striosome marker)[^23][^17][^24][^18]
    - Spatial mapping to patch vs. matrix compartments using Sema5b/Id4 markers[^17][^18][^19][^25]
    - Projection mapping to SNc vs. SNr to confirm striosome vs. matrix identity[^26][^27][^28]

**B. Matrix D1-MSNs (13 clusters, 29,972 cells)**

- **Potential mapping:** Classical matrix compartment direct pathway MSNs[^29][^27][^26][^17]
- **Evidence:**
    - Predominant Sh3rf2 expression (marker in multiple clusters)[^4][^17]
    - Strong Tac1 and Pdyn co-expression without Penk (classic D1 signature)[^8][^5][^3][^10]
    - Distribution across dorsal striatum (STRd, STRv) and nucleus accumbens[^13][^15][^4]
    - Markers like Crym, Cnr1, Gpr26 suggest spatial/functional organization[^30][^17]
- **Testing recommendations:**
    - Validate with Id4 ISH (matrix marker)[^19][^25][^17]
    - Assess CB1R (Cnr1) distribution pattern[^30]
    - Compare projection targets: matrix→SNr vs. patch→SNc[^27][^31][^26]

**C. NAc-specific D1-MSN subtypes**

- **Clusters localized to ACB (nucleus accumbens):** 0961, 0962, 0963, 0964
- **Potential mapping:** Nucleus accumbens shell and core D1-MSNs with distinct functional roles[^15][^32][^33][^13][^11]
- **Evidence:**
    - Shell vs. core anatomical distinction (ACB an = NAc anterior)[^32][^13]
    - Cartpt, Nts co-expression patterns differ from dorsal striatum[^13][^11]
    - Markers like Ebf1, Trhr, Npy2r suggest specialized reward/motivation circuitry[^15][^32]
- **Testing recommendations:**
    - Patch-seq to correlate transcriptomic identity with electrophysiology[^34][^35][^36]
    - Map shell vs. core localization with spatial transcriptomics[^33][^32][^13]
    - Assess dopamine receptor subtype co-expression (D1/D2 hybrids in shell)[^22][^13]

**D. Olfactory Tubercle D1-MSNs**

- **Clusters:** 0958, 0959 (10,574 cells total)
- **Potential mapping:** Olfactory tubercle medium spiny neurons with sensory-reward integration functions[^37][^14][^16][^38][^39]
- **Evidence:**
    - Anatomical location: OT (olfactory tubercle)
    - High Nts (neurotensin) expression (8.3) alongside Tac1/Pdyn[^16][^37]
    - Htr2a expression suggests serotonergic modulation[^38]
    - Impg1, Nr4a1 markers[^24][^23]
- **Testing recommendations:**
    - Validate odor-evoked responses and reward association[^39]
    - Map spatial distribution relative to Islands of Calleja[^14][^16]
    - Compare with patch-seq data from ventral striatum/OT[^16][^38]


### 1.2 Indirect Pathway D2-MSNs (STR D2 Gaba, 15 clusters, 34,087 cells)

**Literature Identity:** Classical striatopallidal indirect pathway medium spiny neurons[^40][^9][^1][^6][^2][^3][^4]

**Molecular Properties Coinciding with Literature:**

- **Dopamine receptor:** Adora2a (A2A adenosine receptor, D2-MSN marker)[^7][^9][^6][^2][^40][^8][^4]
    - Adora2a expression in 12 of 15 clusters
- **Neuropeptides:** Dominant Penk (enkephalin) expression[^9][^12][^3][^8][^10]
    - Penk levels: 5.1-11.5 (consistently high)
    - Minimal Tac1/Pdyn (classic D2 signature)[^5][^3][^10]
- **Key markers:** Drd2, Adora2a, Drd3, Gpr88, Arpp21[^2][^40][^8][^7][^9][^4]
- **Location:** STRv, STRd, ACB, with some clusters showing uncertain localization ("CP po ve or CEA?")[^4][^13]

**Notable Features:**

**A. Core D2-MSNs (majority of clusters)**

- **Potential mapping:** Standard matrix compartment indirect pathway MSNs[^29][^27][^17]
- **Evidence:**
    - Strong Adora2a, Penk expression[^6][^8][^9][^2]
    - Drd2, Drd3 dopamine receptors[^40][^8][^7]
    - Cartpt, Nts co-expression in subset (ventral/limbic function)[^11][^13][^16]
- **Testing recommendations:**
    - Electrophysiological characterization (D2-MSNs show distinct I-V properties)[^41][^42][^35]
    - Projection mapping to ventral pallidum (indirect pathway)[^43][^44][^27][^32]
    - Gene regulatory network analysis focusing on Sp9 (D2-MSN fate determinant)[^12][^45][^5]

**B. D2-MSNs with atypical features**

- **Clusters 0986, 0988:** Co-expression of Tac1 (substance P) with Penk
    - **Potential mapping:** D1/D2 hybrid MSNs or transitional cell states[^3][^22][^20][^13]
    - Tac1:9.0-9.5, Penk:5.1-5.9
    - **Evidence from literature:** 40% of striatal MSNs express both Drd1 and Drd2 mRNA, enriched in NAc shell[^46][^22][^13]
- **Testing recommendations:**
    - FISH validation of D1R/D2R co-expression[^22][^20][^13]
    - Assess projection targets (hybrid cells project to both direct/indirect targets)[^27][^22]
    - Functional characterization of dopamine responses[^22][^13]

**C. Uncertain localization clusters**

- **Clusters 0967, 0968:** "CP po ve or CEA?" annotation
- **Potential mapping:**
    - Border regions between striatum and central amygdala[^47][^48][^27]
    - Striosome-like MSNs with extended amygdala characteristics[^49][^50][^27]
- **Testing recommendations:**
    - High-resolution spatial transcriptomics to resolve anatomical boundaries[^51][^52][^53]
    - Assess connectivity with CEA and BST[^48][^47][^27]


### 1.3 Striatal Interneurons from MGE

#### STR Lhx8 Gaba (3 clusters, 279 cells)

**Literature Identity:** Striatal cholinergic interneurons (ChINs)[^54][^55][^56][^57][^58][^59][^60][^61][^62][^63][^64]

**Molecular Properties Coinciding with Literature:**

- **Transcription factors:** Lhx8 (L3/Lhx7) - master regulator of cholinergic fate[^55][^56][^57][^59][^60][^61][^62][^63][^64]
    - Lhx8 expression is essential and sufficient for ChIN differentiation[^59][^60][^62]
- **Markers:** Crabp1, Hmcn2, Adgrf5[^61][^59]
- **Neuropeptides:** Trh (thyrotropin-releasing hormone), Pdyn, Penk[^59]
- **Location:** STRd, STRv (distributed throughout striatum)[^58][^64][^61]
- **Neurotransmitter:** GABA (likely GABAergic markers, though ChINs are primarily cholinergic)[^65][^66]
    - Note: These may be immature ChINs or ChINs with GABAergic co-transmission properties[^66][^65]

**Evidence for Cholinergic Identity:**

- Lhx8 is THE defining transcription factor for striatal cholinergic neurons[^56][^57][^60][^62][^63][^64][^55][^59]
- Lhx8 mutants lack striatal ChINs completely[^60][^63]
- Nkx2-1 (expressed in precursor) → Lhx8 → cholinergic fate[^57][^63][^64][^58][^61]
- Lhx8 forms complex with Isl1 to activate cholinergic gene programs[^67][^61][^59]

**Testing Recommendations:**

1. **Marker validation:**
    - ChAT (choline acetyltransferase) immunostaining[^62][^64][^55][^60][^59]
    - VAChT (vesicular acetylcholine transporter) expression[^64][^55]
    - Co-staining with Lhx8, Chat, and Th[^54][^59]
2. **Developmental analysis:**
    - Birth-dating studies (ChINs born E12-E14 from MGE)[^58][^61][^64]
    - Lineage tracing from Nkx2-1+ progenitors[^63][^57][^61][^64][^58]
3. **Functional validation:**
    - Patch-seq to characterize electrophysiology[^35][^68][^69][^34]
    - Expected: large soma, low input resistance, tonic firing[^66][^59]
    - Acetylcholine release assays[^55][^56][^59]
4. **Diversity assessment:**
    - Test for Lhx6+ vs. Lhx6- ChIN populations (53% vs 47%)[^61][^64]
    - Assess Zic4 expression (subset from septal origin)[^70][^64][^61]
    - Compare with Otx2+ ChINs (MGE/POA derived)[^64][^61]
5. **Spatial organization:**
    - Distribution relative to patch/matrix[^71][^59]
    - Relationship with striosome-matrix compartments[^71][^66]

**Important Note:** Classification as "GABA" may reflect:

- GABAergic co-transmission capability[^65][^66]
- Developmental/immature state before full cholinergic maturation
- Technical detection of GABA markers alongside cholinergic machinery[^65][^66]


#### STR Prox1 Lhx6 Gaba (2 clusters, 539 cells)

**Literature Identity:** Parvalbumin-positive (Pvalb+) striatal GABAergic interneurons, specifically the Pvalb-Pthlh subtype[^69][^72][^54]

**Molecular Properties Coinciding with Literature:**

- **Transcription factors:** Prox1, Lhx6[^72][^69][^54]
    - Lhx6 is essential for GABAergic interneuron development from MGE[^73][^74][^67][^59]
    - Prox1 expression defines specific interneuron subtype
- **Neuropeptide marker:** Pthlh (parathyroid hormone-like hormone, 7.5-8.5)[^69][^72]
    - Pthlh is highly specific marker for this interneuron population[^72][^69]
- **Other markers:** Crhbp, Gdnf, Wnt10a, Pdlim3, Gna14[^69]
- **Location:** STRv, STRd[^72][^69]

**Evidence for Pvalb-Pthlh Interneuron Identity:**

- Recent enhancer AAV and single-cell studies identified striatal Pvalb-Pthlh subclass[^69][^72]
- Pthlh is consensus marker for this population[^72][^69]
- MGE origin (Lhx6+ lineage)[^67][^73][^59][^72]
- Forms distinct transcriptomic cluster separate from Pvalb-Chodl interneurons[^75][^72]
- Continuum of Pvalb expression (not all cells express Pvalb)[^72]

**Testing Recommendations:**

1. **Immunohistochemical validation:**
    - Pthlh antibody staining[^69][^72]
    - Pvalb co-staining (expected in subset)[^69][^72]
    - Lhx6 lineage tracing[^73][^59][^67]
2. **Patch-seq analysis:**
    - Electrophysiological properties[^34][^35][^69]
    - Expected: fast-spiking characteristics in Pvalb+ subset[^72][^69]
    - Morphological reconstruction[^69][^72]
    - Small round or rectangular somata, compact multipolar aspiny dendrites[^72]
3. **Spatial analysis:**
    - Distribution pattern throughout striatum[^69][^72]
    - Relationship to MSN compartments and other interneurons
4. **Functional assessment:**
    - Synaptic connectivity with MSNs[^69]
    - Role in striatal network oscillations
    - Response to dopamine modulation
5. **Comparison with other interneuron types:**
    - Distinguish from Sst-Chodl interneurons (different subclass)[^76][^77][^75][^72]
    - Compare with cortical Pvalb interneurons[^74][^72]
6. **Developmental studies:**
    - Birth-dating (MGE-derived, born E12-E16)[^58][^67][^73]
    - Transcription factor dependencies (Nkx2-1, Lhx6, Prox1)[^57][^67][^73][^58]

***

## 2. LATERAL SEPTUM COMPLEX (LSX) POPULATIONS

The LSX populations represent 116 clusters (61% of all clusters) but are challenging to map to classical cell types due to limited literature on septal neuron diversity. Recent single-cell studies are beginning to reveal this complexity.[^78][^79][^80][^65]

### 2.1 LSX Nkx2-1 Gaba (37 clusters)

**Potential Literature Mapping:** Multiple septal neuron populations derived from Nkx2-1+ progenitors, including GABAergic projection neurons and potential cholinergic neurons[^80][^63][^57][^61][^64][^58]

**Molecular Evidence:**

- **Transcription factor:** Nkx2-1 (Nkx2.1) - key determinant of subpallial fate[^81][^63][^57][^61][^64][^58]
- **Markers include:** Lhx8, Chat, Scnn1a, Sp8, Pth2r, Fgf3, Isl1, Aldh3b2[^82][^63][^55][^57][^59]
- **Neuropeptides:** Nts, Pnoc[^82]
- **Locations:** LSv (lateral septum ventral), LSr (lateral septum rostral), LSc (lateral septum caudal)[^79][^78]

**Subpopulations:**

**A. Clusters with cholinergic signatures (e.g., 1107: Chat, Fgf3, Isl1)**

- **Potential mapping:** Septal cholinergic projection neurons[^83][^56][^63][^55][^57][^64]
- **Evidence:**
    - Chat expression[^56][^55]
    - Lhx8 + Isl1 complex drives cholinergic fate[^59][^61][^67]
    - Nkx2-1 required for septal cholinergic neuron development[^63][^57][^61][^64][^58]
    - Project to hippocampus (septohippocampal pathway)[^83][^57][^63]
- **Testing recommendations:**
    - ChAT immunostaining[^55][^56][^63]
    - Retrograde tracing from hippocampus[^83][^63]
    - Theta rhythm modulation analysis[^57][^63]
    - Patch-seq characterization[^68][^35][^34]

**B. GABAergic septal neurons**

- **Potential mapping:** GABAergic septohippocampal and local projection neurons[^78][^79][^65][^83]
- **Evidence:**
    - Nkx2-1+ progenitors generate both GABAergic and cholinergic neurons[^61][^63][^57][^58]
    - Markers like Sp8, Pth2r suggest specific subpopulations[^79][^80][^78]
- **Testing recommendations:**
    - GABA/GAD immunostaining
    - Projection mapping (hippocampus, hypothalamus)[^78][^79]
    - Co-transmission assessment (GABA + acetylcholine possible)[^65][^83]

**C. Neuropeptidergic populations**

- **Nts+ clusters:** Neurotensinergic modulation
- **Pnoc+ clusters:** Nociceptin/orphanin FQ signaling
- **Testing:** Validate neuropeptide expression by ISH, assess functional roles[^79][^78]


### 2.2 LSX Prdm12 Slit2 Gaba (28 clusters)

**Potential Literature Mapping:** GABAergic interneuron populations with developmental similarity to V1 spinal interneurons[^84][^85][^86][^87]

**Molecular Evidence:**

- **Transcription factor:** Prdm12 - known for:
    - Promoting inhibitory neuron fate[^86][^87]
    - Cross-repression with Dbx1 and Nkx6[^87][^84][^86]
    - Upregulation of GABAergic markers (Gad1, Slc32a1)[^86]
- **Guidance molecule:** Slit2 - involved in:
    - Neuronal migration and axon guidance[^85][^80]
    - Interneuron positioning[^85]
- **Markers:** Chodl, Rab38, Zeb2, Pik3c2g, Rfx4, Rilp[^77][^6]
- **Neuropeptides:** Sst (somatostatin), Nts[^6]
- **Locations:** LSc, LSr (anterior-most)[^78][^79]

**Subpopulations:**

**A. Sst+ Chodl+ populations (e.g., cluster 1145)**

- **Potential mapping:** Somatostatin-expressing GABAergic neurons with potential similarity to Sst-Chodl cortical/striatal interneurons[^75][^76][^77][^72]
- **Evidence:**
    - Sst (8.7), Nts (7.8) co-expression
    - Chodl marker[^76][^75][^72]
    - Prdm12-driven GABAergic fate[^87][^86]
- **Testing recommendations:**
    - Compare with striatal Sst-Chodl interneurons[^77][^75][^76][^72]
    - Morphological reconstruction via patch-seq[^35][^68][^34]
    - Assess long-range projections[^75][^76][^77]

**B. Other Prdm12+ populations**

- **Markers:** Rilp, Foxp2, Rfx4, Thsd7b, Sv2c
- **Potential mapping:** Diverse GABAergic interneuron types[^79][^78]
- **Testing:** Single-cell electrophysiology, spatial mapping, developmental lineage tracing


### 2.3 LSX Otx2 Gaba (22 clusters)

**Potential Literature Mapping:** GABAergic neurons from Otx2+ progenitor domain[^64][^61]

**Molecular Evidence:**

- **Transcription factor:** Otx2 - regulates development of:
    - Cholinergic neurons from MGE/POA[^61][^64]
    - Subsets of GABAergic neurons[^64][^61]
- **Markers:** Avpr1a (arginine vasopressin receptor), Gm10714, Gm32815[^1]
- **Neuropeptide:** Pnoc[^1]
- **Locations:** LSv, LSr[^1][^78]

**Testing Recommendations:**

- Otx2 lineage tracing[^61][^64]
- Assess relationship to cholinergic vs. GABAergic lineages[^64][^61]
- Functional characterization in septal circuits[^78][^79]


### 2.4 LSX Prdm12 Zeb2 Gaba (18 clusters)

**Potential Mapping:** Zeb2-expressing GABAergic neurons, potentially related to migrating interneuron populations[^6]

**Molecular Evidence:**

- **Transcription factors:** Prdm12, Zeb2
- **Markers:** Pik3c2g, Col6a3, Adamtsl3[^88]
- **Neuropeptides:** Pnoc, Sst[^88]
- **Location:** LSc la (lateral septum caudal, lateral)[^88]

**Testing:** Compare with cortical interneuron migration patterns, assess Zeb2 functional role

### 2.5 LSX Sall3 Lmo1 Gaba (9 clusters)

**Potential Mapping:** Sall3+ GABAergic populations[^2]

**Molecular Evidence:**

- **Transcription factors:** Sall3, Lmo1
- **Markers:** Prdm12, Scnn1a, Fzd10os[^2]
- **Location:** LSr an me (lateral septum rostral, anteromedial)[^2]


### 2.6 LSX Sall3 Pax6 Gaba (2 clusters)

**Potential Mapping:** Pax6-expressing GABAergic neurons[^3]

**Molecular Evidence:**

- **Transcription factors:** Sall3, Pax6
- **Markers:** Gpr39, Pth2r, Prdm12, St8sia6[^3]
- **Neuropeptide:** Pnoc[^3]

***

## 3. EXTENDED AMYGDALA POPULATIONS

### 3.1 Central Extended Amygdala (CEA-BST)

#### CEA-BST Six3 Cyp26b1 Gaba (7 clusters, 992 cells)

**Literature Identity:** GABAergic neurons of the central nucleus of the amygdala (CEA) and bed nucleus of stria terminalis (BST), forming the central division of the extended amygdala[^89][^90][^91][^92][^50][^47][^48]

**Molecular Properties Coinciding with Literature:**

- **Transcription factor:** Six3 - involved in hypothalamic/extended amygdala development[^1]
- **Markers:** Cyp26b1, Upk1b, Chodl, Maf, Gpr88[^93][^42][^41][^82][^6][^1]
- **Neuropeptides:** Penk, Pdyn, P
<span style="display:none">[^100][^101][^102][^103][^104][^105][^106][^107][^108][^109][^110][^111][^112][^113][^114][^115][^116][^117][^118][^119][^120][^121][^122][^123][^124][^125][^126][^127][^128][^129][^130][^131][^132][^94][^95][^96][^97][^98][^99]</span>

<div align="center">⁂</div>

[^1]: http://biorxiv.org/lookup/doi/10.1101/2024.11.18.622571

[^2]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6018757/

[^3]: https://www.frontiersin.org/articles/10.3389/fnana.2011.00031/pdf

[^4]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5004635/

[^5]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9247084/

[^6]: https://www.mdpi.com/2227-7382/8/4/27

[^7]: https://www.frontiersin.org/journals/cellular-neuroscience/articles/10.3389/fncel.2018.00159/full

[^8]: https://escholarship.org/content/qt63b1d82z/qt63b1d82z.pdf

[^9]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9620395/

[^10]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5269744/

[^11]: https://www.nature.com/articles/s41422-021-00588-5

[^12]: https://www.nature.com/articles/s41420-022-01088-0

[^13]: https://en.wikipedia.org/wiki/Nucleus_accumbens

[^14]: https://en.wikipedia.org/wiki/Olfactory_tubercle

[^15]: https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0207694

[^16]: https://www.frontiersin.org/journals/neural-circuits/articles/10.3389/fncir.2022.908964/full

[^17]: https://www.sciencedirect.com/science/article/pii/S2211124719315967

[^18]: http://biorxiv.org/lookup/doi/10.1101/613596

[^19]: https://www.biorxiv.org/content/10.1101/613596.full

[^20]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9359438/

[^21]: https://www.sciencedirect.com/science/article/pii/S221112472301447X

[^22]: https://www.frontiersin.org/journals/neuroanatomy/articles/10.3389/fnana.2011.00031/full

[^23]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3030604/

[^24]: https://www.eneuro.org/lookup/doi/10.1523/ENEURO.0305-19.2019

[^25]: https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2021.697284/full

[^26]: https://linkinghub.elsevier.com/retrieve/pii/S0896627316304627

[^27]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5017922/

[^28]: https://pmc.ncbi.nlm.nih.gov/articles/PMC8492065/

[^29]: https://pmc.ncbi.nlm.nih.gov/articles/PMC4819794/

[^30]: https://dx.plos.org/10.1371/journal.pone.0191436

[^31]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11230471/

[^32]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6528838/

[^33]: https://www.frontiersin.org/journals/neuroanatomy/articles/10.3389/fnana.2018.00084/full

[^34]: https://www.pnas.org/doi/10.1073/pnas.2020293118

[^35]: https://www.nature.com/articles/s41586-020-2907-3

[^36]: https://elifesciences.org/articles/65482

[^37]: http://datta.hms.harvard.edu/wp-content/uploads/2018/01/pub_21.pdf

[^38]: https://storage.prod.researchhub.com/uploads/papers/2023/10/13/pdf_yFTQHVL.pdf

[^39]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6605114/

[^40]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7099774/

[^41]: https://journals.physiology.org/doi/10.1152/ajpcell.00397.2021

[^42]: https://physoc.onlinelibrary.wiley.com/doi/10.1113/JP274475

[^43]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5101145/

[^44]: https://pdfs.semanticscholar.org/df24/d82d7962bf42aaa1d75b6528d85d1fc9a77a.pdf

[^45]: https://www.sciencedirect.com/science/article/pii/S2211124716308130

[^46]: https://en.wikipedia.org/wiki/Medium_spiny_neuron

[^47]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3662982/

[^48]: https://www.biorxiv.org/content/10.1101/238493v1.full

[^49]: https://en.wikipedia.org/wiki/Striosome

[^50]: https://www.nature.com/articles/s41593-023-01469-3

[^51]: https://www.nature.com/articles/s41586-023-06812-z

[^52]: https://www.nature.com/articles/s41586-023-06808-9

[^53]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10028822/

[^54]: https://pmc.ncbi.nlm.nih.gov/articles/PMC8918808/

[^55]: http://www.jbc.org/content/289/2/1000.full.pdf

[^56]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3887170/

[^57]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5565637/

[^58]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6772576/

[^59]: https://pmc.ncbi.nlm.nih.gov/articles/PMC8071147/

[^60]: https://pmc.ncbi.nlm.nih.gov/articles/PMC166428/

[^61]: https://www.frontiersin.org/journals/molecular-neuroscience/articles/10.3389/fnmol.2019.00204/full

[^62]: https://www.nature.com/articles/4402106

[^63]: https://pubmed.ncbi.nlm.nih.gov/28813670/

[^64]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6736589/

[^65]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9121281/

[^66]: https://www.nature.com/articles/s42003-023-05068-7

[^67]: https://ijdb.ehu.eus/article/210185md

[^68]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11397821/

[^69]: https://www.sciencedirect.com/science/article/pii/S2211124718311562

[^70]: https://www.pnas.org/doi/10.1073/pnas.2108760119

[^71]: http://biorxiv.org/lookup/doi/10.1101/2024.05.23.595498

[^72]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11463465/

[^73]: https://devneuro.org.uk/marinlab/uploads/publications/1154-J Neurosci 20, 6063 (2000) copy.pdf

[^74]: https://elifesciences.org/articles/37382

[^75]: https://pmc.ncbi.nlm.nih.gov/articles/PMC8329243/

[^76]: https://www.biorxiv.org/content/10.1101/2024.06.18.599583v1.full.pdf

[^77]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11212977/

[^78]: https://pmc.ncbi.nlm.nih.gov/articles/PMC2846456/

[^79]: https://www.eneuro.org/content/eneuro/8/6/ENEURO.0315-21.2021.full.pdf

[^80]: https://www.biorxiv.org/content/10.1101/2024.02.15.580381v1.full

[^81]: https://www.sciencedirect.com/science/article/pii/S0896627316305128

[^82]: https://www.jneurosci.org/lookup/doi/10.1523/JNEUROSCI.3377-16.2017

[^83]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5856533/

[^84]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10663820/

[^85]: https://core.ac.uk/download/pdf/82657549.pdf

[^86]: https://pmc.ncbi.nlm.nih.gov/articles/PMC4631751/

[^87]: https://en.wikipedia.org/wiki/PRDM12

[^88]: https://www.jneurosci.org/lookup/doi/10.1523/JNEUROSCI.0622-17.2017

[^89]: https://pmc.ncbi.nlm.nih.gov/articles/PMC3637669/

[^90]: https://pubmed.ncbi.nlm.nih.gov/39551417/

[^91]: https://www.frontiersin.org/journals/behavioral-neuroscience/articles/10.3389/fnbeh.2022.968593/full

[^92]: https://www.frontiersin.org/journals/behavioral-neuroscience/articles/10.3389/fnbeh.2021.613025/full

[^93]: http://biorxiv.org/lookup/doi/10.1101/2021.03.23.436576

[^94]: https://onlinelibrary.wiley.com/doi/10.1111/ejn.14021

[^95]: https://www.frontiersin.org/articles/10.3389/fncel.2022.1010121/full

[^96]: https://cdnsciencepub.com/doi/10.1139/cjpp-2024-0240

[^97]: https://www.frontiersin.org/articles/10.3389/fncel.2018.00159/pdf

[^98]: https://www.eneuro.org/content/eneuro/8/1/ENEURO.0348-20.2020.full.pdf

[^99]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10009708/

[^100]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7877463/

[^101]: https://www.nature.com/articles/s41467-022-35752-x

[^102]: https://pmc.ncbi.nlm.nih.gov/articles/PMC5398928/

[^103]: https://www.frontiersin.org/journals/neural-circuits/articles/10.3389/fncir.2017.00057/pdf

[^104]: https://www.frontiersin.org/journals/neural-circuits/articles/10.3389/fncir.2017.00057/full

[^105]: https://www.nature.com/articles/s41598-024-69255-0

[^106]: https://www.frontiersin.org/journals/cell-and-developmental-biology/articles/10.3389/fcell.2022.948331/full

[^107]: https://www.sciencedirect.com/science/article/pii/S0021925820415698

[^108]: https://onlinelibrary.wiley.com/doi/10.1002/cne.21099

[^109]: https://journals.sagepub.com/doi/10.1177/26331055241268079

[^110]: http://biorxiv.org/lookup/doi/10.1101/2024.04.07.588409

[^111]: http://biorxiv.org/lookup/doi/10.1101/2024.12.13.628392

[^112]: https://www.frontiersin.org/articles/10.3389/fnins.2023.1178473/full

[^113]: https://www.frontiersin.org/articles/10.3389/fncir.2025.1514937/full

[^114]: https://www.nature.com/articles/s41467-022-28983-5

[^115]: https://www.science.org/doi/10.1126/science.2799392

[^116]: https://pmc.ncbi.nlm.nih.gov/articles/PMC2571956/

[^117]: https://pmc.ncbi.nlm.nih.gov/articles/PMC11702670/

[^118]: https://pmc.ncbi.nlm.nih.gov/articles/PMC7769890/

[^119]: https://pmc.ncbi.nlm.nih.gov/articles/PMC10392785/

[^120]: https://www.pnas.org/doi/pdf/10.1073/pnas.1221742110

[^121]: https://www.frontiersin.org/journals/neural-circuits/articles/10.3389/fncir.2025.1514937/full

[^122]: https://elifesciences.org/articles/65979

[^123]: https://pubs.acs.org/doi/10.1021/acschemneuro.6b00333

[^124]: https://elifesciences.org/articles/25423.pdf

[^125]: https://pmc.ncbi.nlm.nih.gov/articles/PMC6801090/

[^126]: https://pubmed.ncbi.nlm.nih.gov/27977131/

[^127]: https://elifesciences.org/reviewed-preprints/100292v2

[^128]: http://biorxiv.org/lookup/doi/10.1101/2023.03.06.531121

[^129]: http://biorxiv.org/lookup/doi/10.1101/2023.03.06.531348

[^130]: https://link.springer.com/10.1007/s12021-023-09623-9

[^131]: https://www.nature.com/articles/s41586-023-06805-y

[^132]: http://biorxiv.org/lookup/doi/10.1101/2023.04.16.536509

