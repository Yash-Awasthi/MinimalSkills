# models

Load for Hugging Face assets, fine-tuning, embeddings, retrieval evaluation and computer vision.

## the hub is a supply chain

```python
from datasets import load_dataset
from transformers import AutoTokenizer, AutoModelForSequenceClassification

REV = "<commit sha from the model page>"
tok = AutoTokenizer.from_pretrained("org/model", revision=REV)
model = AutoModelForSequenceClassification.from_pretrained("org/model", revision=REV, trust_remote_code=False)
ds = load_dataset("org/dataset", split="train", revision="<commit sha>")
```

- Pin to a commit sha, not `main` (branches move and break reproduced results, and a compromised repo can change under you).
- Downloaded weights and code are untrusted. Prefer `safetensors` over pickle-based formats (unpickling can execute code); if you must load a pickle, use `torch.load(..., weights_only=True)` explicitly in an isolated environment. That became the default in PyTorch 2.6 (January 2025), which makes unpickling arbitrary objects, including whole serialized `nn.Module`s, fail by default; setting it to `False` re-enables arbitrary code execution and is acceptable only for files from a source you trust. Do not rely on the default on older versions, and do not flip it to `False` just to silence an error. Keep `trust_remote_code=False` unless you have read that code, and then pin the revision.
- Read the model or dataset card: license (including commercial use and gating), intended use, training data, known limits, evaluation. Unclear license means stop and ask.
- Tokens come from the environment or a secret store, never a notebook cell or repo. Gated models need accepted terms under your account.
- Large corpora: `streaming=True` avoids loading everything (no global shuffle); cache directories can be big, so set them deliberately.
- Tokenizer max length truncates silently. Log the fraction of truncated examples; if it is more than a few percent, the length or the chunking is wrong.
- Instruction-tuned models need their chat template (`tok.apply_chat_template`); formatting prompts by hand with the wrong special tokens quietly degrades quality.

## choosing prompting, retrieval or fine-tuning

| need | start with | move on when |
| --- | --- | --- |
| a task a strong general model can do from instructions | prompting with examples and a schema | evals show a consistent miss that more context cannot fix |
| answers must use private or changing knowledge | retrieval (ai-agents-orchestration/references/context-memory.md) | retrieval recall is fine but format or behavior is wrong |
| consistent style, format or narrow skill at low latency or cost | fine-tune a smaller model on good examples | you have an eval set and enough clean data |
| new knowledge that changes weekly | retrieval, not fine-tuning | never fine-tune facts that rot |

Fine-tuning notes: data quality beats quantity (hundreds to thousands of clean, diverse, correct examples often outperform tens of thousands of noisy ones). Build the eval set and measure the base model first; hold out evaluation data and check it does not overlap the training set (contamination). Parameter-efficient methods (LoRA and variants) are the default for adapting large models; full fine-tuning when you must and can afford it. Evaluate the tuned model on general capability as well as the target task (forgetting), compare against the best prompted baseline, and keep the training data, config and seed with the model. Quantization and merging change behavior: re-run the evals after each.

## embeddings

| decision | rule |
| --- | --- |
| model | one model per index, revision pinned; follow its card for query and document prefixes or instructions |
| distance | cosine on normalized vectors (equivalent to dot); use what the model was trained for |
| dimension | fixed per index; a change or a different model means a full reindex (vectors from different models are not comparable) |
| normalization | normalize once at write time if the model needs it |
| chunking | by document structure; tune size against recall@k rather than assuming |
| metadata | source id, section, as-of date and tenant with every vector |
| search | hybrid (keyword plus vector) and optionally a reranker; pure vector search misses ids, names and codes |
| index type | exact search is fine up to modest sizes; approximate indexes trade recall for speed, so measure recall against exact results |

Mixing query and document prefix conventions, or embedding with one model and querying with another, returns plausible garbage with no error.

## retrieval evaluation

```python
def recall_at_k(pairs, k=10):
    return sum(p.gold_id in search(p.query, k) for p in pairs) / len(pairs)
```

- Build query and gold-document pairs from real usage (50-200 to start; more to separate close systems), including queries that should return nothing.
- Report recall@k and MRR (or nDCG) with n and an interval. One anecdote is not a retrieval metric.
- Evaluate retrieval separately from generation, and the reranker separately from the retriever.
- Apply tenant and permission filters before scoring, or cross-tenant hits inflate it.
- Re-run the set after any change to the embedding model, chunking, index or filters.

## evaluating models

| task | metric | trap |
| --- | --- | --- |
| classification | per-class precision, recall, F1; confusion matrix | accuracy hides a rare class |
| extraction | field-level exact or normalized match | normalizing away real errors |
| ranking, retrieval | recall@k, MRR, nDCG | scoring on the training corpus |
| generation | rubric with calibrated judges, human sample | judge agrees with everything; leakage into judge prompts |
| vision | mAP at stated IoU, per-class recall | one dominant class |

Report n, split, date and interval. Check for contamination: public benchmarks may be in the pretraining data of the model you test, so prefer private, fresh evaluation sets for decisions.

## leakage checklist

- duplicate or near-duplicate rows across splits (hash the entity key and intersect; fuzzy-dedupe text)
- random split of time-ordered or grouped data (split by time or group)
- label encoded in a feature, filename or metadata
- preprocessing fitted on the full dataset before splitting
- hyperparameters tuned on the test set
- an LLM labeler or judge that saw the answers

## computer vision

- Match the preprocessing the weights were trained with. For torchvision ImageNet weights: resize and center crop to the expected size and normalize with mean `[0.485, 0.456, 0.406]` and std `[0.229, 0.224, 0.225]`. Wrong normalization runs without error and loses accuracy; use the model's own preprocessing config where provided.
- OpenCV reads BGR; PIL reads RGB. A channel-order mismatch silently hurts.
- Augment the training split only, and only label-preserving transforms (a horizontal flip is wrong for text, and for anything where left and right carry meaning).
- Split by image group, scene, patient or video, not by frame; near-duplicates leak across random splits and inflate scores.
- Metrics: detection with mAP at stated IoU thresholds and per-class recall; segmentation with IoU or Dice per class; report on rare classes.
- Inference: `model.eval()` and `torch.no_grad()` (or inference mode); batch norm and dropout in training mode make outputs vary run to run. Fix input resolution and report latency on the target hardware.
- Annotation quality is a ceiling: audit a sample of labels, measure inter-annotator agreement, and fix systematic errors before tuning models.

## sources

- PyTorch 2.6 release notes and the torch.load serialization notes (weights_only default changed to True; unpickling can execute arbitrary code).
