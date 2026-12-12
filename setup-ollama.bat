@echo off
echo Removing conflicting Ollama variables...

for %%V in (
    OLLAMA_VULKAN
    OLLAMA_IGPU_ENABLE
    GGML_VK_VISIBLE_DEVICES
    OLLAMA_SCHED_SPREAD
    OLLAMA_LLM_LIBRARY
) do (
    reg delete "HKCU\Environment" /v "%%V" /f >nul 2>&1
    reg delete "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v "%%V" /f >nul 2>&1
)

echo Setting recommended Qwen4 single-GPU CUDA variables...

setx OLLAMA_FLASH_ATTENTION "1" >nul
setx OLLAMA_FLASH_ATTENTION "1" /M >nul

setx OLLAMA_KV_CACHE_TYPE "q8_0" >nul
setx OLLAMA_KV_CACHE_TYPE "q8_0" /M >nul

setx OLLAMA_KEEP_ALIVE "30m" >nul
setx OLLAMA_KEEP_ALIVE "30m" /M >nul

setx OLLAMA_MODELS "D:\Ollama\Models" >nul
setx OLLAMA_MODELS "D:\Ollama\Models" /M >nul

setx OLLAMA_NUM_PARALLEL "1" >nul
setx OLLAMA_NUM_PARALLEL "1" /M >nul

setx OLLAMA_MAX_LOADED_MODELS "1" >nul
setx OLLAMA_MAX_LOADED_MODELS "1" /M >nul

setx HF_HUB_DISABLE_TELEMETRY "1" >nul
setx HF_HUB_DISABLE_TELEMETRY "1" /M >nul

setx OFFLINE_MODE "true" >nul
setx OFFLINE_MODE "true" /M >nul

setx OLLAMA_LOAD_TIMEOUT "60m" >nul
setx OLLAMA_LOAD_TIMEOUT "60m" /M >nul

setx OLLAMA_MAX_TRANSFER_STREAMS "1" >nul
setx OLLAMA_MAX_TRANSFER_STREAMS "1" /M >nul

echo Done! Conflicting variables removed and recommended Qwen4 variables applied.
pause