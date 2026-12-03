"use strict";
// AI Advisor settings: "Save" button handler.

window.AIA = window.AIA || {};

window.AIA.saveAISettingsFromGui = async function () {
  const btn = document.getElementById("aiSaveBtn");
  const enabled = document.getElementById("aiEnabledToggle")?.checked || false;
  const permissionTier = document.getElementById("aiPermissionTierSelect")?.value || "read";
  const multiAgentEnabled = document.getElementById("aiMultiAgentToggle")?.checked || false;
  const provider = document.getElementById("aiProviderSelect")?.value || "ollama";
  const model = (document.getElementById("aiModelInput")?.value || "").trim();
  const temperature = parseFloat(document.getElementById("aiTemperatureInput")?.value || "0.2");
  const contextSize = parseInt(document.getElementById("aiContextSizeInput")?.value || "4096", 10);
  const timeout = parseInt(document.getElementById("aiTimeoutInput")?.value || "60", 10);

  const systemPrompt = (document.getElementById("aiSystemPromptInput")?.value || "").trim();
  const maxTokens = parseInt(document.getElementById("aiMaxTokensInput")?.value || "2048", 10);
  const topP = parseFloat(document.getElementById("aiTopPInput")?.value || "0.9");
  const topK = parseInt(document.getElementById("aiTopKInput")?.value || "40", 10);
  const repeatPenalty = parseFloat(document.getElementById("aiRepeatPenaltyInput")?.value || "1.1");
  const seed = (document.getElementById("aiSeedInput")?.value || "").trim();
  const keepAlive = (document.getElementById("aiKeepAliveInput")?.value || "5m").trim();

  const payload = {
    ai_enabled: enabled,
    ai_permission_tier: permissionTier,
    ai_multi_agent_enabled: multiAgentEnabled,
    ai_validate_mode: document.getElementById("aiValidateModeSelect")?.value || "flag",
    ai_pipeline_debug: document.getElementById("aiPipelineDebugToggle")?.checked || false,
    ai_direct_answers: document.getElementById("aiDirectAnswersToggle")?.checked !== false,
    ai_domain_business: document.getElementById("aiDomainBusinessToggle")?.checked !== false,
    ai_domain_app: document.getElementById("aiDomainAppToggle")?.checked !== false,
    ai_investigator_mode: document.getElementById("aiInvestigatorModeSelect")?.value || "auto",
    ai_code_access: document.getElementById("aiCodeAccessToggle")?.checked !== false,
    ai_think: document.getElementById("aiThinkSelect")?.value || "auto",
    ai_guide_screenshots: document.getElementById("aiGuideScreenshotsToggle")?.checked !== false,
    ai_guide_blur: document.getElementById("aiGuideBlurToggle")?.checked !== false,
    ai_trace_recording: document.getElementById("aiTraceRecordingToggle")?.checked === true,
    ai_agent_enabled: document.getElementById("aiAgentEnabledToggle")?.checked !== false,
    ai_agent_instructions: window.AIA.agentInstructionsForSave(),
    ai_agent_max_steps: parseInt(
      document.getElementById("aiAgentMaxStepsInput")?.value || "15",
      10
    ),
    ai_agent_budget_s: parseInt(document.getElementById("aiAgentBudgetInput")?.value || "600", 10),
    ai_document_instructions: window.AIA.documentInstructionsForSave(),
    ai_document_budget_s: parseInt(
      document.getElementById("aiDocumentBudgetInput")?.value || "1200",
      10
    ),
    ai_document_max_tokens: parseInt(
      document.getElementById("aiDocumentMaxTokensInput")?.value || "6000",
      10
    ),
    ai_agent_max_reads: parseInt(
      document.getElementById("aiAgentMaxReadsInput")?.value || "12",
      10
    ),
    ai_file_generation: document.getElementById("aiFileGenerationToggle")?.checked !== false,
    ai_file_max_mb: parseInt(document.getElementById("aiFileMaxMbInput")?.value || "10", 10),
    ai_file_max_rows: parseInt(document.getElementById("aiFileMaxRowsInput")?.value || "50000", 10),
    ai_provider: provider,
    ai_model: model,
    ai_temperature: temperature,
    ai_context_size: contextSize,
    ai_timeout: timeout,
    ai_system_prompt: systemPrompt,
    ai_max_tokens: maxTokens,
    ai_top_p: topP,
    ai_top_k: topK,
    ai_repeat_penalty: repeatPenalty,
    ai_seed: seed,
    ai_keep_alive: keepAlive,
  };

  window.AIA.addSpeechSettingsPayload(payload);
  window.AIA.addImageSettingsPayload(payload);

  // Save provider specific models
  if (provider === "ollama") payload.ai_model = model;
  if (provider === "openai") payload.ai_openai_model = model;
  if (provider === "claude") payload.ai_claude_model = model;
  if (provider === "gemini") payload.ai_gemini_model = model;
  if (provider === "azure") payload.ai_azure_deployment = model;
  if (provider === "bedrock") payload.ai_bedrock_model = model;

  // Collect all provider specific inputs
  window.AIA.state.currentProviderSchemas.forEach((schema) => {
    if (Array.isArray(schema.fields)) {
      schema.fields.forEach((f) => {
        const el = document.getElementById(f.name);
        if (el) {
          payload[f.name] = f.type === "checkbox" ? el.checked : el.value.trim();
        }
      });
    }
  });

  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<span class="spinner-border spinner-border-sm me-1" role="status"></span> ${t("saving", "Saving...")}`;
  }

  try {
    const res = await fetch("/api/settings/ai/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json();
    if (!res.ok || !data.ok) {
      throw new Error(data.error || t("settings_save_failed", "Save failed"));
    }

    if (!enabled) {
      showToast(t("settings_saved", "Settings saved ✓"));
    } else if (data.connection_ok) {
      showToast(t("ai_saved_success", "Configuration saved successfully ✓"));
    } else {
      showToast(
        t("ai_saved_conn_failed", "Configuration saved, but connection test failed ⚠️"),
        "warning"
      );
    }
    await window.AIA.renderAIAdvisorSettings();
  } catch (err) {
    if (typeof showToast === "function") {
      showToast(err.message || t("settings_save_failed", "Save failed"), "error");
    }
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="bi bi-check-lg me-1"></i> <span>${t("ai_save_settings", "Save Settings")}</span>`;
    }
  }
};
