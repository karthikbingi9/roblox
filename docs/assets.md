# Components and rights review

The project generates geometry, poses, music and effects in code. It uses no downloaded game characters, gameplay footage, cloned voices or commercial music. No external model weights are committed. Keep provenance, consent records and applicable licenses for any later replacements.

| Option | Evidence and decision |
|---|---|
| Kokoro | [Base model card](https://huggingface.co/hexgrad/Kokoro-82M) indicates Apache 2.0. The [ONNX project](https://github.com/thewh1teagle/kokoro-onnx) provides a [duration-enabled export](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1). Verified sizes and SHA-256 are in studio/models.py. CPU synthesis with ten selected voices ran on the benchmark host. Verify the specific voice data and phonemizer dependencies before commercial deployment or redistribution. |
| Flite | [CMU license](https://github.com/festvox/flite/blob/master/COPYING) and individual voice terms apply. Tested through the FFmpeg filter on CPU. Lightweight, less expressive and no phonemes in this path. |
| Piper | [Engine and voice licensing](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md) distinguishes GPL engine and individual voice provenance. A CPU option for future evaluation. No voice selected or installed. |
| Chatterbox | [Model card](https://huggingface.co/ResembleAI/chatterbox) lists MIT and examples using GPU inference. Different runtime and consent considerations for reference audio. No deployment or hardware claim for this host. |
| Fish Speech | Review the [project license](https://github.com/fishaudio/fish-speech/blob/main/LICENSE) and exact checkpoint terms, including commercial restrictions. No rights clearance, GPU test or integration. |
| Runtime | Check the deployed [FFmpeg build](https://ffmpeg.org/legal.html), x264, [SDL](https://www.libsdl.org/license.php), DejaVu and the local [Ollama model](https://docs.ollama.com/api/generate) separately. Distributing an installer and redistributing binaries raise different obligations. |

The model downloader verifies files before use. A checksum establishes identity only. No blanket clearance for monetization is asserted. See [historical upstream attribution](upstream-license.txt) and the project [license](../LICENSE).
