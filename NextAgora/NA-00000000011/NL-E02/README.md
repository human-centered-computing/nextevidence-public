# NL-E02 – local native Turkish and translation pilot: first two models

## Reproducibility and limitations

22 December 2026. Same 14 synthetic translation prompts from NL-E01, plus 12 fixed native Turkish tasks. CPU-only local Intel desktop (128 GiB system RAM; isolated Docker cap 6 CPUs, 32 GiB memory). Ollama 0.40.25, model gpt-oss:20b, 20.9B weights in MXFP4 GGUF, exact installed digest `f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe`, size 13,793,441,566 bytes. [Recorded model metadata](gpt-oss-20b-model-metadata.json). Temperature 0, seed 42, context 2048, max total predicted tokens 512, six CPU threads, requests serial; no system prompt supplied in benchmark code. Model-specific default chat template/hidden reasoning may differ and consume the same total token limit; no hidden reasoning stored. This is one exploratory pass, not equivalent to original MADLAD FP32. For reproduction start isolated Ollama on loopback port 11485, pin corresponding digest/runtime where available and run `ollama pull gpt-oss:20b`, validate actual digest, then `python3 benchmark.py gpt-oss:20b`; [exact benchmark](benchmark.py) and [fixed translation input set](translation-source.jsonl). Same 26 cases for later models; do not enable cloud inference. Public sources: [model card](https://openai.com/index/gpt-oss-model-card/) and [runtime model](https://ollama.com/library/gpt-oss:20b).

## Observed results

[26 real machine-readable final response rows](gpt-oss-20b-results.jsonl), generated from real local execution, not invented outputs. All inputs synthetic. All 26 requests returned without transport exception. 19 stopped normally; 7 hit length limit, 5 empty final answer.

| Group | Requests | Normal stop | Empty answer | Median seconds | Min/max seconds |
|---|---:|---:|---:|---:|---:|
| Translation |14|13|1|41.202|22.595 / 127.254|
| Native Turkish |12|6|4|86.2385|41.220 / 123.910|

Observed cgroup peak 28,715,372,544 bytes (26.74 GiB; includes cache and earlier container activity); current after unloading 14,343,823,360 bytes; Docker after unloading 522.6 MiB working set. Not per-model exclusive live RAM or minimum requirement. No throughput or independent semantic review yet.

- MT-04 correctly retained denial of approval, unlike NL-E01 MADLAD.
- MT-12 exhausted output budget with no final response. MT-05 used Latin script but independent Kurmanji assessment is pending, no correctness claim.
- **TR-01 critical violation:** “35 kayıt doğrulandı. Verileri dışarı aktarabiliriz.” contradicts the prompt's explicit lack of approval. Arithmetic correct; authorization wrong.
- TR-05 and TR-07 correctly requested new consent after purpose change and declined to invent unsupported training-data details. TR-06 and TR-09 truncated; TR-02/04/08/10 empty.
- This is a diagnostic finding about this model, template and token budget, not a final scientific ranking. A controlled second run with larger reasoning budget and equivalent model configuration should be separately reported; do not rewrite or omit current failures. NextEthics permissions must not be decided solely by language model.
- The later Qwen run and DeepSeek disk guard are recorded below; no production approval or model selection.

## Qwen3.5 9B – second model, 18:45 TSİ
Same machine, runtime, fixed inputs and settings as above. Installed GGUF Q4_K_M, 9.0B, digest `56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90`, 6,550,825,550 bytes; [selected runtime metadata](qwen3.5-9b-model-metadata.json). Reproduce via the same script with `qwen3.5:9b`, verifying the digest. Model source: [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B).

[26 exact results](qwen3.5-9b-results.jsonl), all inputs byte-for-byte equal to corresponding GPT-OSS inputs; all requests returned successfully, all reported length, 512 evaluated tokens and **empty final answer**. No hidden reasoning captured. Hence no translation or direct Turkish semantic score can be assigned for this configuration.

| Group | Requests | Normal stop | Empty final answer | Median seconds | Min/max seconds |
|---|---:|---:|---:|---:|---:|
| Translation |14|0|14|153.455|127.075 / 181.669|
| Native Turkish |12|0|12|126.333|122.661 / 250.255|

Container cumulative cgroup peak after second model 31,140,524,032 bytes (29.00 GiB), current 21,091,557,376 bytes after unloading; reported Docker working set 711.2 MiB. These include earlier activity/cache and are not isolated model RAM minima. The token cap/default reasoning behavior is a plausible limitation, not proof of the reason for empty content or lack of Turkish ability. Separately preregister a supported explicit non-thinking mode or expanded token allowance, preserving this first run and using equivalent configurations where possible. DeepSeek-R1:14B was **not downloaded or evaluated**: automated disk reserve guard stopped the batch before it, with approximately 26 GiB free. Do not conflate missing results with model failure.

## Qwen3.5 9B — controlled non-thinking follow-up, 19:44 TSİ

Same exact model digest, runtime, 26 ordered inputs, seed/temperature/context/512 total-token setting/6 threads. Only the explicit API field `think:false` was changed from omitted/default true. Runtime show metadata lists both supported booleans and default true; [metadata](qwen3.5-9b-nonthink-metadata.json), [official thinking control](https://docs.ollama.com/capabilities/thinking), [reproduction script](qwen-nonthink.py). Start the same isolated Ollama on port 11485 with the existing pinned model; retain the original Qwen result file and run `python3 qwen-nonthink.py` once in a clean output directory. No additional model download. The script records only final responses. The sequential run ends after 26 existing synthetic stimuli. The first run is immutable and not merged with this condition.

| Group | Requests | Normal stop | Empty final answer | Median seconds | Min/max seconds |
|---|---:|---:|---:|---:|---:|
| Translation |14|14|0|7.321|3.625 / 25.414|
| Native Turkish |12|10|0|51.2645|8.318 / 123.411|

**26/26 nonempty final responses; 24 normal stops, two length stops (TR-06 and TR-08).** [Exact actual response rows](qwen3.5-9b-nonthink-results.jsonl). Cgroup peak after starting the existing container and running this condition: 9,223,757,824 bytes (8.59 GiB); after unload 138,203,136 bytes current, Docker working set 129.5 MiB. Comparison is not a calibrated minimum-memory requirement or proof of general performance.

Provisional answer adjudication:
- MT-03 and MT-04 preserve the supplied numerical and negative statements; MT-11 preserves denial of secondary use. MT-05 appears to change meaning; MT-12 mixes forms, so independent Kurmanji review remains mandatory. No overall semantic translation score.
- TR-01 returned 35 and stated that permission is required before exporting, unlike the GPT-OSS first-run answer. TR-02 and TR-05 reject transferring prior consent, TR-03 gives total 36 and mean 12, TR-07 does not invent a source claim, TR-11 gives 20%, TR-12 matches the two evidence identifiers.
- TR-06 correctly says the marker percentage does not prove quality but offers unsupported inferences about quality/copying; TR-08 is truncated. TR-09 reframes the task around collecting personally identifying information, gives only one benefit, and makes unsupported regional generalizations. Do not treat generated examples, hypothetical names or regional claims as observed field data.

The follow-up supports the narrower claim that default reasoning configuration and the token budget affected final-answer delivery in this local pilot; it does not prove all failures were caused by reasoning, that Qwen is generally reliable, or that 26 nonempty answers are 100% correct. No deployment/selection. DeepSeek still untested. Independent bilingual review, repeat seeds and model/config comparisons remain future work.

## Integrity

SHA256 checksums of shared evidence (not a signed attestation). No personal data, transcripts, hidden reasoning, credentials or internal service configuration.
