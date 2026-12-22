# NL-E01 · Reproducible CPU translation pilot / Tekrarlanabilir çeviri ön deneyi

**Scope.** Actual execution on 22 December 2026, 12:42:19–12:44:42 UTC. Public evidence is limited to synthetic task prompts, their real model-generated responses, measured timings, configuration and a procedural reconstruction. This is not a human-subject dataset, production deployment, model superiority claim or independent scientific review.

## 1. Reproducibility / Deneyin tekrarlanabilirliği

- Hardware: x86-64 Intel iMac, 128 GiB system memory, 20 logical CPU threads; Docker Linux CPU container, 6 CPU and 32 GiB memory limit, no GPU. Single serial request per case.
- Model: [google/madlad400-3b-mt](https://huggingface.co/google/madlad400-3b-mt), original FP32, immutable revision `fa184c675da0b5c9e1c8694fccd4e12e2d422094`, weights SHA256 `66ff5f8fcaf92291da486fdfbd4d5233cec90e1359348a56e3172c978b3a76d4` verified locally. Weight file ~11.8 GB. Model not redistributed. Python 3.11; Torch CPU 2.8.0, Transformers 4.57.3, SentencePiece 0.2.1, Safetensors 0.6.2, protobuf 5.29.5. Recorded local image SHA256 `00390c0ee893772cf2e5542bb87804519f37791989154a32086f9aea6799bf6b`; base image/transitive dependency versions are not all pinned, so exact bit-identical reproduction is not guaranteed.
- Decode: fixed target-language tag; deterministic beam search 4, sampling disabled, early stopping, max input/output 512 tokens, EOS required. No truncation; no persistent request logging. API accepts source, target, text; source is validated but not supplied to the model as a source-language tag. Generic ku alias is not dialect-specific.
- [Exact synthetic test script](benchmark.py), [inference implementation](server.py), [Dockerfile](Dockerfile), [model retrieval](download-model.sh), [compose](compose.yaml), [mock contract tests](test_server.py). Compose copy substitutes a generic example subnet to avoid recording local network details. [Measurement wrapper](measure.sh) reconstructs the commands; it does not claim to be the original log.
- Procedure: On a disposable local Docker installation, choose an unused isolated subnet, run `sh download-model.sh` and verify checksum, `docker compose build`, `docker compose up -d`, wait for healthy status, then `sh measure.sh`. Confirm no live users and no public port exposure; when finished run `docker compose stop api`. Measuring scripts are provided for reproducibility, not a request to incur costs.
- Initial failures: Docker address pool exhausted (explicit isolated subnet resolved); tokenizer lacked protobuf (pinned dependency resolved); host loopback port unavailable (use HTTP inside container only). Model health ready before measurement. No cold-start or concurrent throughput experiment was performed.
- Metrics: per request wall-clock monotonic API latency (includes serialization and inference); Docker stats at beginning/end; Linux cgroup peak/current bytes. Peak includes cache; not dedicated model allocation. Markers test simple substrings, not translation adequacy. Human semantic review not completed. Inputs are artificial test stimuli, not observed human data; the returned translations are actual runtime observations.

## 2. Results / Sonuçlar

[Machine-readable raw result rows](results.jsonl) extracted unchanged from the actual benchmark output; run metadata and summary below transcribed from its measured output.

| Observation | Value |
|---|---:|
| HTTP 200 | 14/14 |
| Simple marker pass | 13/14 |
| Latency min / median / max | 4.460 / 9.765 / 12.602 s |
| Docker memory before / after | 538.6 MiB / 10.57 GiB |
| Cgroup peak / current | 11371495424 / 11356176384 bytes |
| Independent bilingual evaluation | Pending |

Critical case 4: EN→TR omitted the entire sentence about denial of approval; marker nevertheless passed. Cases 5 and 12 used Sorani rather than intended Latin-script Kurmanji; the latter used Arabic-Indic digit ٣, explaining the ASCII marker failure. Some terminology differed (explicit permission, QR code). No efficacy percentage can be inferred from 14 cases. The service was stopped after the experiment. The measured artifacts establish technical feasibility and concrete failure cases, not human benefit or legal compliance.

**Decision / Karar:** Do not choose this translation candidate for production. The next research phase is direct Turkish and multilingual reasoning without a translation dependency. Additional translation spending is suspended. Future gpt-oss tests are not yet run; do not confuse them with these measured results.

## 3. Integrity

[SHA256 manifest](SHA256SUMS) verifies the shared files, not independent provenance or a signed machine attestation. No private transcripts, personal data, tokens or full host logs are published. The upstream paper is [MADLAD-400](https://arxiv.org/abs/2309.04662).
